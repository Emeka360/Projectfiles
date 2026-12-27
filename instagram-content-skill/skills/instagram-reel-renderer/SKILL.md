---
name: instagram-reel-renderer
description: Render and verify a vertical Instagram Reel MP4 from creator-supplied video clips, an editable cut list, and approved captions or overlays. Use when the user wants an actual playable draft export.
---

# Instagram Reel Renderer

Turn local source clips into a reviewable MP4. The editable JSON cut list is the source of truth for rerenders.

## Setup

Use Python 3 and a current FFmpeg distribution with `ffmpeg` and `ffprobe` on PATH. The renderer uses the `scale` filter's `reset_sar` option, the `libx264` encoder, and the `ass` filter for text. Use the [FFmpeg download page](https://ffmpeg.org/download.html) to find a build for the host OS. On Windows, the full Gyan build includes these components.

## Plan the cut

1. Accept a cut list or translate the brief into one. Inspect the supplied footage and use source-relative seconds for each trim. The repository's [Footage Rescue skill](../instagram-footage-rescue/SKILL.md) can help make that plan. Use the inspector to confirm stream availability and duration.
2. Preserve the user's clip order, selected spoken lines, and reviewed captions. Use `fit` when the whole frame matters and `fill` for centered vertical crops when the important subject fits. If a source is missing, unreadable, or too short, report the affected beat and suggest a pickup only if the cut needs one.
3. Put the cut list beside the project clips or use paths relative to its location. Clip start and end refer to source time. Caption and overlay start and end refer to the assembled timeline. Use a newline inside a cue for a deliberate line break. Captions appear in the lower part of the frame and overlays near the top. Keep each cue brief so it remains legible.

```json
{
  "clips": [
    {"file": "clips/intro.mov", "start": 2.1, "end": 6.1, "frame": "fill"},
    {"file": "clips/detail.mp4", "start": 0, "end": 3, "frame": "fit", "mute": true}
  ],
  "captions": [
    {"start": 0.2, "end": 3.8, "text": "Start with one template."}
  ],
  "overlays": [
    {"start": 4, "end": 7, "text": "Scope → price → send"}
  ]
}
```

`frame` defaults to `fit` and `mute` to `false`. Clips without audio get silence. Captions and overlays are optional arrays.

## Render and review

From the repository root, substitute the actual path to the skill's script when installed elsewhere:

```sh
python skills/instagram-reel-renderer/scripts/reel.py inspect clips/intro.mov
python skills/instagram-reel-renderer/scripts/reel.py render cut-list.json reel-review.mp4
python skills/instagram-reel-renderer/scripts/reel.py inspect reel-review.mp4
```

The renderer verifies dimensions, codecs, audio and video timing, and decodes the whole export before delivering it. Play the draft when a preview surface is available. Check the opening, transitions, crop, legibility, and spoken audio sync. Be explicit about any checks that required playback you could not perform. Return the MP4 and editable cut list, plus any issue the team needs to review. Keep the export as a draft for human sign-off.
