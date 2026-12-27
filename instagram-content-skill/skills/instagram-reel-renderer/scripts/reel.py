#!/usr/bin/env python3
"""Render a local Reel from a JSON cut list and verify the exported MP4."""

import argparse
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


WIDTH, HEIGHT, FPS = 1080, 1920, 30
TOLERANCE = 0.12
FRAME_DURATION = 1 / FPS
ASS_CONTROL = re.compile(r"[{}\\\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def run(tool, *args, cwd=None):
    try:
        result = subprocess.run(
            [tool, *map(str, args)], cwd=cwd, capture_output=True,
            encoding="utf-8", errors="replace", check=False,
        )
    except FileNotFoundError as error:
        raise ValueError(f"{tool} is required on PATH. See the skill's setup section.") from error
    if result.returncode:
        raise ValueError(f"{tool} failed: {result.stderr.strip()}")
    return result.stdout


def inspect(path):
    if not path.is_file():
        raise ValueError(f"Missing media file: {path}")
    return json.loads(run(
        "ffprobe", "-v", "error", "-protocol_whitelist", "file",
        "-show_format", "-show_streams", "-of", "json", path,
    ))


def seconds(value, label):
    if type(value) not in (int, float) or value < 0:
        raise ValueError(f"{label} must be a finite nonnegative number of seconds")
    try:
        value = float(value)
    except OverflowError:
        value = math.inf
    if not math.isfinite(value):
        raise ValueError(f"{label} must be a finite nonnegative number of seconds")
    return value


def load_cut_list(path):
    project = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(project, dict) or not isinstance(project.get("clips"), list) or not project["clips"]:
        raise ValueError("The cut list must be an object with a nonempty clips array")
    total = 0.0
    clips = []
    sources = {}
    for index, clip in enumerate(project["clips"], 1):
        label = f"Clip {index}"
        if not isinstance(clip, dict) or not isinstance(clip.get("file"), str) or not clip["file"].strip():
            raise ValueError(f"{label} needs a source file")
        source = (path.parent / clip["file"]).resolve()
        start = seconds(clip.get("start"), f"{label} start")
        end = seconds(clip.get("end"), f"{label} end")
        frame = clip.get("frame", "fit")
        mute = clip.get("mute", False)
        if end - start + 1e-9 < FRAME_DURATION or frame not in ("fit", "fill") or type(mute) is not bool:
            raise ValueError(f"{label} needs at least one frame, frame fit/fill, and a boolean mute")
        if source not in sources:
            sources[source] = inspect(source)
        info = sources[source]
        video = next((s for s in info["streams"]
                      if s["codec_type"] == "video" and not s["disposition"]["attached_pic"]), None)
        if video is None:
            raise ValueError(f"{label} has no usable video: {source}")
        duration = video.get("duration") or info["format"].get("duration")
        if duration and end > float(duration) + 1 / FPS:
            raise ValueError(f"{label} ends at {end:g}s past the source duration ({duration}s): {source}")
        audio = next((s["index"] for s in info["streams"] if s["codec_type"] == "audio"), None)
        clips.append((source, start, end - start, frame, video["index"], None if mute else audio))
        total += end - start

    events = []
    for key, style in (("captions", "Caption"), ("overlays", "Overlay")):
        cues = project.get(key, [])
        if not isinstance(cues, list):
            raise ValueError(f"{key} must be an array")
        for cue in cues:
            if not isinstance(cue, dict) or not isinstance(cue.get("text"), str) or not cue["text"].strip():
                raise ValueError(f"Each {key} cue needs nonempty text")
            start = seconds(cue.get("start"), f"{key} start")
            end = seconds(cue.get("end"), f"{key} end")
            if end - start + 1e-9 < FRAME_DURATION or end > total + 0.001:
                raise ValueError(f"A {key} cue is outside the {total:.3f}s timeline")
            text = cue["text"]
            if ASS_CONTROL.search(text):
                raise ValueError("Caption and overlay text may not contain ASS control characters")
            text = r"\N".join(line.strip() for line in text.strip().splitlines())
            events.append((start, end, style, text))
    return clips, events, total


def ass_time(seconds_value):
    minutes, centiseconds = divmod(round(seconds_value * 100), 6000)
    hours, minutes = divmod(minutes, 60)
    whole_seconds, fraction = divmod(centiseconds, 100)
    return f"{hours}:{minutes:02}:{whole_seconds:02}.{fraction:02}"


def write_overlays(path, events):
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,Arial,64,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,5,2,2,96,120,370,1
Style: Overlay,Arial,78,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,5,2,8,96,120,250,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [f"Dialogue: 0,{ass_time(start)},{ass_time(end)},{style},,0,0,0,,{text}"
             for start, end, style, text in events]
    path.write_text(header + "\n".join(lines) + "\n", encoding="utf-8")


def render_video(clips, events, directory, output):
    inputs, filters, tracks = [], [], []
    elapsed = 0.0
    emitted_frames = 0
    for i, (path, start, duration, frame, video, audio) in enumerate(clips):
        # Round half-frame ties in one direction and keep each accepted cut visible.
        elapsed += duration
        frames = max(1, math.floor(elapsed * FPS + 0.5) - emitted_frames)
        emitted_frames += frames
        segment_duration = frames / FPS
        inputs.extend(("-ss", f"{start:.6f}", "-t", f"{duration:.6f}",
                       "-protocol_whitelist", "file", "-i", path))
        if frame == "fit":
            resize = f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=decrease"
            fit = f"pad={WIDTH}:{HEIGHT}:(ow-iw)/2:(oh-ih)/2"
        else:
            resize = f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase"
            fit = f"crop={WIDTH}:{HEIGHT}"
        filters.append(
            f"[{i}:{video}]{resize}:force_divisible_by=2:reset_sar=1,{fit},"
            f"fps={FPS},tpad=stop_mode=clone:stop_duration=0.1,trim=end_frame={frames},"
            f"format=yuv420p,setpts=PTS-STARTPTS[v{i}]"
        )
        audio_filter = (f"[{i}:{audio}]aresample=48000:async=1:first_pts=0,"
                        "aformat=channel_layouts=stereo,apad" if audio is not None
                        else "anullsrc=r=48000:cl=stereo")
        filters.append(f"{audio_filter},atrim=duration={segment_duration:.6f},asetpts=PTS-STARTPTS[a{i}]")
        tracks.append(f"[v{i}][a{i}]")
    filters.append("".join(tracks) + f"concat=n={len(clips)}:v=1:a=1[video][audio]")
    video_output = "[video]"
    if events:
        write_overlays(directory / "overlay.ass", events)
        filters.append("[video]ass=overlay.ass[captioned]")
        video_output = "[captioned]"
    (directory / "timeline.txt").write_text(";\n".join(filters), encoding="utf-8")
    run(
        "ffmpeg", "-v", "error", "-xerror", "-nostdin", *inputs,
        "-/filter_complex", "timeline.txt", "-map", video_output, "-map", "[audio]",
        "-c:v", "libx264", "-crf", "20", "-preset", "fast", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", output, cwd=directory,
    )


def verify(path, expected):
    info = inspect(path)
    video = next((s for s in info["streams"] if s["codec_type"] == "video"), {})
    audio = next((s for s in info["streams"] if s["codec_type"] == "audio"), {})
    if (video.get("codec_name"), video.get("width"), video.get("height"), audio.get("codec_name")) != (
        "h264", WIDTH, HEIGHT, "aac",
    ):
        raise ValueError("Export did not contain the expected 1080x1920 H.264 video and AAC audio")
    for stream in (video, audio):
        if abs(float(stream["duration"]) - expected) > TOLERANCE:
            raise ValueError(f"Export {stream['codec_type']} duration does not match the {expected:.3f}s cut")
        if abs(float(stream["start_time"])) > TOLERANCE:
            raise ValueError(f"Export {stream['codec_type']} has an unexpected start offset")
    run("ffmpeg", "-v", "error", "-xerror", "-nostdin", "-i", path, "-f", "null", "-")
    return {"width": WIDTH, "height": HEIGHT, "duration": float(info["format"]["duration"]),
            "video_codec": "h264", "audio_codec": "aac", "decode": "pass"}


def render(cut_list, output):
    if output.suffix.lower() != ".mp4" or output.exists():
        raise ValueError("Choose a new .mp4 output path")
    clips, events, duration = load_cut_list(cut_list)
    with tempfile.TemporaryDirectory(prefix=".reel-", dir=output.parent) as folder:
        draft = Path(folder) / "draft.mp4"
        render_video(clips, events, Path(folder), draft)
        report = verify(draft, duration)
        with output.open("xb") as target:
            try:
                with draft.open("rb") as source:
                    shutil.copyfileobj(source, target)
            except OSError:
                target.close()
                output.unlink()
                raise
    return {"output": str(output), **report}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("inspect", help="Inspect source or export streams").add_argument("media", type=Path)
    cut = commands.add_parser("render", help="Render a cut list and verify the draft")
    cut.add_argument("cut_list", type=Path)
    cut.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        result = (inspect(args.media.resolve()) if args.command == "inspect"
                  else render(args.cut_list.resolve(), args.output.resolve()))
    except (ValueError, OSError, KeyError) as error:
        parser.exit(1, f"Reel: {error}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
