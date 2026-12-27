#!/usr/bin/env python3
"""Regression fixtures for the drafting workflow and tools."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOLS = ROOT / "_tools"
FIXTURES = Path(__file__).resolve().parent / "fixtures"
GATE_TREE = FIXTURES / "gates" / "valid"

GATE_ORDER = [
    "stages/01_brief/output/brief.md",
    "stages/02_hooks/output/hooks.md",
    "stages/02_hooks/output/check.md",
    "stages/03_draft/output/script.md",
    "stages/03_draft/output/on-screen.md",
    "stages/03_draft/output/caption.md",
    "stages/04_checks/output/script-final.md",
    "stages/04_checks/output/on-screen-final.md",
    "stages/04_checks/output/caption-final.md",
    "stages/04_checks/output/check-beats.md",
    "stages/04_checks/output/check-caption.md",
    "stages/04_checks/output/check-humanize.md",
    "stages/04_checks/output/check-humanize-caption.md",
]
RECEIPTS = [
    "stages/04_checks/output/check-beats.md",
    "stages/04_checks/output/check-caption.md",
    "stages/04_checks/output/check-humanize.md",
    "stages/04_checks/output/check-humanize-caption.md",
]


def run_tool(script, *args, cwd=None):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(TOOLS / script), *[str(a) for a in args]],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        cwd=cwd,
    )


class GateTests(unittest.TestCase):
    def make_workspace(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name) / "workspace"
        shutil.copytree(GATE_TREE, root)
        base = 1_700_000_000
        for offset, rel in enumerate(GATE_ORDER):
            path = root / rel
            if path.exists():
                os.utime(path, (base + offset, base + offset))
        return root

    def run_gate(self, root, name):
        check = root / "gate-check.md"
        proc = run_tool("gates.py", name, "--root", root, "--check", check)
        return proc, check.read_text(encoding="utf-8")

    def test_valid_workspace_passes_all_gates(self):
        root = self.make_workspace()
        for name in ("brief", "hooks", "draft", "checks"):
            with self.subTest(gate=name):
                proc, text = self.run_gate(root, name)
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                self.assertTrue(text.startswith("pass\n"), text)

    def test_hooks_gate_refuses_failing_check_and_names_file(self):
        root = self.make_workspace()
        check = root / "stages/02_hooks/output/check.md"
        check.write_text("fail: dealbreaker in hook\n", encoding="utf-8")
        proc, text = self.run_gate(root, "hooks")
        self.assertNotEqual(proc.returncode, 0)
        self.assertTrue(text.startswith("fail:"), text)
        self.assertIn("stages/02_hooks/output/check.md", text.splitlines()[0])

    def test_hooks_gate_refuses_stale_check_and_names_file(self):
        root = self.make_workspace()
        hooks = root / "stages/02_hooks/output/hooks.md"
        check = root / "stages/02_hooks/output/check.md"
        os.utime(check, (hooks.stat().st_mtime - 10, hooks.stat().st_mtime - 10))
        proc, text = self.run_gate(root, "hooks")
        self.assertNotEqual(proc.returncode, 0)
        self.assertTrue(text.startswith("fail:"), text)
        self.assertIn("stages/02_hooks/output/check.md", text.splitlines()[0])
        self.assertIn("older than stages/02_hooks/output/hooks.md", text.splitlines()[0])

    def test_hooks_gate_refuses_missing_pick(self):
        root = self.make_workspace()
        hooks = root / "stages/02_hooks/output/hooks.md"
        hooks.write_text("# Hooks\n\n## Hooks\n- Three costly mistakes cost you ten hours every month\n", encoding="utf-8")
        os.utime(hooks, (1_700_000_001, 1_700_000_001))
        proc, text = self.run_gate(root, "hooks")
        self.assertNotEqual(proc.returncode, 0)
        self.assertTrue(text.startswith("fail:"), text)
        self.assertIn("stages/02_hooks/output/hooks.md has nothing under ## Pick", text.splitlines()[0])

    def test_brief_without_approval_is_not_complete(self):
        root = self.make_workspace()
        brief = root / "stages/01_brief/output/brief.md"
        brief.write_text("# Brief\n\nFormat: Reel\n", encoding="utf-8")
        proc, text = self.run_gate(root, "brief")
        self.assertNotEqual(proc.returncode, 0)
        self.assertTrue(text.startswith("fail:"), text)
        self.assertIn("stages/01_brief/output/brief.md has no Approved-by record", text.splitlines()[0])

    def test_draft_without_approval_is_not_complete(self):
        root = self.make_workspace()
        script = root / "stages/03_draft/output/script.md"
        text = "\n".join(
            line for line in script.read_text(encoding="utf-8").splitlines()
            if not line.startswith("Approved-")
        ) + "\n"
        script.write_text(text, encoding="utf-8")
        proc, check = self.run_gate(root, "draft")
        self.assertNotEqual(proc.returncode, 0)
        self.assertTrue(check.startswith("fail:"), check)
        self.assertIn("stages/03_draft/output/script.md has no Approved-by record", check.splitlines()[0])

    def test_checks_gate_refuses_each_missing_receipt(self):
        for receipt in RECEIPTS:
            with self.subTest(receipt=receipt):
                root = self.make_workspace()
                (root / receipt).unlink()
                proc, text = self.run_gate(root, "checks")
                self.assertNotEqual(proc.returncode, 0)
                self.assertTrue(text.startswith("fail:"), text)
                self.assertIn(receipt, text.splitlines()[0])

    def test_checks_gate_refuses_stale_or_failing_receipt(self):
        root = self.make_workspace()
        final = root / "stages/04_checks/output/script-final.md"
        receipt = root / "stages/04_checks/output/check-beats.md"
        os.utime(receipt, (final.stat().st_mtime - 10, final.stat().st_mtime - 10))
        proc, text = self.run_gate(root, "checks")
        self.assertNotEqual(proc.returncode, 0)
        self.assertTrue(text.startswith("fail:"), text)
        self.assertIn("stages/04_checks/output/check-beats.md", text.splitlines()[0])

    def test_check_receipt_must_name_its_input(self):
        root = self.make_workspace()
        receipt = root / "stages/04_checks/output/check-caption.md"
        text = receipt.read_text(encoding="utf-8")
        receipt.write_text(text.replace("Input: stages/04_checks/output/caption-final.md",
                                        "Input: unrelated.md"), encoding="utf-8")
        proc, check = self.run_gate(root, "checks")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("must name stages/04_checks/output/caption-final.md as its input", check)

    def test_edited_brief_requires_renewed_approval(self):
        root = self.make_workspace()
        brief = root / "stages/01_brief/output/brief.md"
        orig = brief.read_text(encoding="utf-8")
        brief.write_text(orig.replace("Goal: saves", "Goal: shares"), encoding="utf-8")
        proc, check = self.run_gate(root, "brief")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("no approval for its current content", check)

    def test_rechecked_hook_change_invalidates_draft_approval(self):
        root = self.make_workspace()
        hooks = root / "stages/02_hooks/output/hooks.md"
        text = hooks.read_text(encoding="utf-8")
        hooks.write_text(text.replace("## Pick\n- I lost $18,000 because of one missing contract",
                                      "## Pick\n- Steal this template and cut proposal time to 20 minutes"),
                         encoding="utf-8")
        result = run_tool("hookscore.py", hooks.relative_to(root), "--md", "--require", "3",
                          "--check", hooks.with_name("check.md"), cwd=root)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        proc, check = self.run_gate(root, "checks")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("no approval for its current content and inputs", check)

    def test_fresh_receipts_cannot_replace_approved_caption(self):
        root = self.make_workspace()
        final = root / "stages/04_checks/output/caption-final.md"
        final.write_text("A separate project finished 3 reviews in 20 minutes in 2026.\nSave this checklist.",
                         encoding="utf-8")
        for tool, label in (("caption.py", "caption"), ("humanize.py", "humanize-caption")):
            result = run_tool(tool, final, "--check", final.with_name(f"check-{label}.md"), cwd=root)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        proc, check = self.run_gate(root, "checks")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("caption-final.md differs from approved copy", check)


class TimingPolicyTests(unittest.TestCase):
    def test_hook_just_over_three_seconds_warns_and_passes(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        out = root / "stages/04_checks/output"
        out.mkdir(parents=True)
        script = out / "script-final.md"
        shutil.copyfile(FIXTURES / "beats/hook_over_3s.txt", script)
        check = out / "check-beats.md"
        proc = run_tool("beats.py", "stages/04_checks/output/script-final.md",
                        "--target", "30", "--check", "stages/04_checks/output/check-beats.md",
                        cwd=root)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("Hook runs 3.3s", proc.stdout)
        self.assertTrue(check.read_text(encoding="utf-8").startswith("pass\n"))
        expected = (FIXTURES / "beats/hook_over_3s.expected.md").read_text(encoding="utf-8")
        self.assertEqual(check.read_text(encoding="utf-8"), expected)


class StandaloneCheckTests(unittest.TestCase):
    def test_standalone_tools_name_their_input_in_check_file(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)

        hooks = root / "stages/02_hooks/output/hooks.md"
        hooks.parent.mkdir(parents=True)
        hooks.write_text("## Hooks\n- I lost $18,000 because of one missing contract\n", encoding="utf-8")
        check = hooks.parent / "check.md"
        proc = run_tool("hookscore.py", "stages/02_hooks/output/hooks.md", "--md",
                        "--check", "stages/02_hooks/output/check.md", cwd=root)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("Input: stages/02_hooks/output/hooks.md", check.read_text(encoding="utf-8"))

        caption = root / "stages/04_checks/output/caption-final.md"
        caption.parent.mkdir(parents=True)
        caption.write_text(
            "Proposals used to take 5 hours. Now 20 minutes with one template that I rebuilt "
            "after losing $18,000 on a bad contract. Comment TEMPLATE and I will send it.\n",
            encoding="utf-8",
        )
        human = caption.parent / "check-humanize-caption.md"
        proc = run_tool("humanize.py", "stages/04_checks/output/caption-final.md", "--report",
                        "--check", "stages/04_checks/output/check-humanize-caption.md", cwd=root)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("Input: stages/04_checks/output/caption-final.md", human.read_text(encoding="utf-8"))

        cap_check = caption.parent / "check-caption.md"
        proc = run_tool("caption.py", "stages/04_checks/output/caption-final.md",
                        "--check", "stages/04_checks/output/check-caption.md", cwd=root)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("Input: stages/04_checks/output/caption-final.md", cap_check.read_text(encoding="utf-8"))


class CaptionAskTests(unittest.TestCase):
    def test_asks_after_leading_clauses_and_across_sentences(self):
        cases = [
            ("Steal it and comment TEMPLATE.", "pass"),
            ("If you want the template, comment TEMPLATE.", "pass"),
            ("Here is why: comment TEMPLATE.", "pass"),
            ("Save this template and comment TEMPLATE.", "fail: Multiple CTAs"),
            ("Comment TEMPLATE.\nDM me the word scope.", "fail: Multiple CTAs"),
            ("I follow three accounts.", "fail: No clear CTA"),
            ("Steal it and save 4 hours every week.", "fail: No clear CTA"),
            ("Comment TEMPLATE #save #proposals", "pass"),
            ("I post every Friday and share this with my team.", "fail: No clear CTA"),
            ("Save my checklist for later.", "pass"),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "caption.txt"
            receipt = Path(tmp) / "check-caption.md"
            for caption, expected in cases:
                with self.subTest(caption=caption):
                    source.write_text(caption, encoding="utf-8")
                    proc = run_tool("caption.py", source, "--check", receipt)
                    self.assertEqual(proc.returncode, int(expected != "pass"), proc.stdout + proc.stderr)
                    self.assertTrue(receipt.read_text(encoding="utf-8").startswith(expected))


class HookOptionTests(unittest.TestCase):
    def test_stage_rejects_invented_formulas_and_repeated_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            hooks = root / "hooks.md"
            options = "\n".join(f"- [{tag}] 3 mistakes cost you 10 hours every month."
                                for tag in ("Fake A", "Fake B", "Fake C"))
            hooks.write_text("## Hooks\n" + options + "\n", encoding="utf-8")
            receipt = root / "check.md"
            proc = run_tool("hookscore.py", hooks, "--md", "--require", "3", "--check", receipt)
            self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
            text = receipt.read_text(encoding="utf-8")
            self.assertIn("unknown hook formula: Fake A", text)
            self.assertIn("repeated hook copy", text)


if __name__ == "__main__":
    unittest.main()
