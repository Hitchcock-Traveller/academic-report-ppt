# -*- coding: utf-8 -*-
"""Integration + end-to-end tests for academic-report-ppt v3 (2027-01-01).

Covers:
  * skill docs / scripts wiring (SKILL.md -> references + scripts exist; v3 mentions)
  * workflow yaml v3 (version, check_layout gates present, valid via team_workflow.cli)
  * CLI smoke: check_deck.py / check_style.py / check_layout.py --help
  * E2E: deck_template --demo -> check_deck (PASS) + check_layout (PASS)
  * E2E: reference deck 绿土杯 v4 -> check_deck (PASS) + check_style (PASS) +
          check_layout FAIL (documented: pre-v3 deck fails new v3 gates)
  * E2E: v18 anti-example -> check_layout FAIL (documented)

Run:  python -X utf8 -m unittest discover -s scripts/tests -v
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent.parent                 # .../academic-report-ppt
SCRIPTS = SKILL / "scripts"
# Optional paths come from environment variables so the suite stays portable.
#   ACADEMIC_PPT_WORKFLOW  : path to academic_ppt.yaml (default ~/.agents/orchestrator/workflows/...)
#   ORCH_PY                : orchestrator venv python (for team_workflow.cli validate/show)
#   ACADEMIC_PPT_REF_DECK  : a pre-v3 reference deck (expected to FAIL check_layout)
#   ACADEMIC_PPT_REF_PREVIEW : its preview dir (for check_style --require-preview)
#   ACADEMIC_PPT_V18_DECK  : optional anti-example deck (expected to FAIL check_layout)
WF = Path(os.environ.get("ACADEMIC_PPT_WORKFLOW")
          or "~/.agents/orchestrator/workflows/academic_ppt.yaml").expanduser()
ORCH_PY = Path(os.environ.get("ORCH_PY") or "")
LVTU = Path(os.environ.get("ACADEMIC_PPT_REF_DECK") or "")
LVTU_PREVIEW = Path(os.environ.get("ACADEMIC_PPT_REF_PREVIEW") or "")
V18 = Path(os.environ.get("ACADEMIC_PPT_V18_DECK") or "")

TMP = Path(tempfile.mkdtemp(prefix="acl_e2e_"))


def run(*args, timeout=300):
    r = subprocess.run([sys.executable, "-X", "utf8", *map(str, args)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=timeout)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


class SkillWiring(unittest.TestCase):
    def test_reference_files_exist(self):
        skill_md = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        for name in ("chart-choice.md", "layout-research.md", "design-system.md",
                     "copy-style.md", "3d-charts-recipes.md", "delivery-gates.md",
                     "examples.md", "style-gallery.md", "combination-guide.md"):
            self.assertTrue((SKILL / "references" / name).is_file(), name)
            self.assertIn("references/" + name, skill_md)
        for name in ("check_deck.py", "check_style.py", "check_layout.py", "deck_template.py",
                     "combo_picker.py"):
            self.assertTrue((SCRIPTS / name).is_file(), name)
            self.assertIn("scripts/" + name, skill_md)

    def test_skill_mentions_v3_layers(self):
        skill_md = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        for kw in ("黑色系", "一页一观点", "45", "check_layout.py", "Sankey", "raincloud",
                   "零遮挡", "无注释"):
            self.assertIn(kw, skill_md, kw)

    def test_new_refs_carry_key_rules(self):
        cc = (SKILL / "references" / "chart-choice.md").read_text(encoding="utf-8")
        for kw in ("Sankey", "dumbbell", "raincloud", "bullet", "3D 柱", "饼图"):
            self.assertIn(kw, cc, kw)
        lr = (SKILL / "references" / "layout-research.md").read_text(encoding="utf-8")
        for kw in ("Naegle", "Rougier", "12 列栅格", "check_layout", "0.50"):
            self.assertIn(kw, lr, kw)

    def test_style_gallery_has_ten_styles(self):
        sg = (SKILL / "references" / "style-gallery.md").read_text(encoding="utf-8")
        for i in range(1, 11):
            self.assertIn("### S%02d" % i, sg)
        for kw in ("场景 → 风格", "S03 极简白底", "S02 左侧竖导航条", "S07 靛紫色带页眉",
                   "S01 深蓝顶栏带", "渐变满版封面", "跨风格硬约束"):
            self.assertIn(kw, sg, kw)


@unittest.skipUnless(WF.is_file(), "workflow yaml not found (set ACADEMIC_PPT_WORKFLOW)")
class WorkflowV3(unittest.TestCase):
    def test_yaml_version_and_gates(self):
        txt = WF.read_text(encoding="utf-8")
        self.assertIn("version: 3", txt)
        self.assertGreaterEqual(txt.count("check_layout.py"), 3)
        self.assertIn("chart-choice.md", txt)
        self.assertIn("layout-research.md", txt)
        for kw in ("文字色系", "--allow-text-colors", "combination-guide.md", "style-gallery.md"):
            self.assertIn(kw, txt, kw)

    @unittest.skipUnless(ORCH_PY.is_file(), "orchestrator venv missing")
    def test_workflow_validates_all_profiles(self):
        for profile in ("visual", "writing", "quick"):
            r = subprocess.run([str(ORCH_PY), "-m", "team_workflow.cli", "validate", str(WF),
                                "--profile", profile], capture_output=True, text=True,
                               encoding="utf-8", errors="replace", cwd=str(WF.parent.parent))
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("valid", (r.stdout or "").lower())

    @unittest.skipUnless(ORCH_PY.is_file(), "orchestrator venv missing")
    def test_workflow_show_runs(self):
        r = subprocess.run([str(ORCH_PY), "-m", "team_workflow.cli", "show", str(WF),
                            "--profile", "visual"], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", cwd=str(WF.parent.parent))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("academic_ppt", r.stdout)
        self.assertIn("build_deck", r.stdout)
        self.assertIn("mechanical_gate", r.stdout)

    def test_workflow_check_layout_gate_uses_explicit_flags(self):
        txt = WF.read_text(encoding="utf-8")
        self.assertIn("--ban-notes --allow-white-text --allow-text-colors", txt)
        self.assertIn("--nav-strip-cm 4.88", txt)
        self.assertNotIn("数据来源与预处理", "")  # no-op guard for readability
        self.assertIn("chart-choice", txt)
        self.assertIn("layout-research", txt)
        self.assertIn("style-gallery", txt)
        self.assertIn("图表选型, 版式几何, 风格选择", txt)


class CliSmoke(unittest.TestCase):
    def test_help_flags(self):
        for name in ("check_deck.py", "check_style.py", "check_layout.py", "deck_template.py"):
            rc, out = run(SCRIPTS / name, "--help", timeout=60)
            self.assertEqual(rc, 0, (name, out[:300]))


class EndToEnd(unittest.TestCase):
    def test_demo_deck_through_gates(self):
        demo = TMP / "demo.pptx"
        rc, out = run(SCRIPTS / "deck_template.py", "--demo", demo, timeout=120)
        self.assertEqual(rc, 0, out[-400:])
        self.assertTrue(demo.is_file())
        rc, out = run(SCRIPTS / "check_deck.py", demo, "--min-images", "0", timeout=120)
        self.assertEqual(rc, 0, out[-600:])
        self.assertIn("VERDICT: PASS", out)
        rc, out = run(SCRIPTS / "check_layout.py", demo, timeout=120)
        self.assertEqual(rc, 0, out[-800:])
        self.assertIn("VERDICT: PASS", out)

    @unittest.skipUnless(LVTU.is_file(), "绿土杯 v4 deck missing")
    def test_reference_deck_style_pass_and_v3_layout_fail(self):
        rc, out = run(SCRIPTS / "check_deck.py", LVTU, "--min-images", "7", timeout=180)
        self.assertEqual(rc, 0, out[-800:])
        if LVTU_PREVIEW.is_dir():
            rc, out = run(SCRIPTS / "check_style.py", LVTU, "--preview-dir", LVTU_PREVIEW,
                          "--require-preview", timeout=240)
            self.assertEqual(rc, 0, out[-1200:])
            self.assertIn("VERDICT: PASS", out)
        # v4 was built before v3: must be flagged by the new gates (colour/note/budget)
        rc, out = run(SCRIPTS / "check_layout.py", LVTU, timeout=180)
        self.assertEqual(rc, 1, out[-800:])
        self.assertIn("non-black", out)

    @unittest.skipUnless(V18.is_file(), "v18 deck missing")
    def test_v18_anti_example_fails_layout_gate(self):
        rc, out = run(SCRIPTS / "check_layout.py", V18, timeout=180)
        self.assertEqual(rc, 1, out[-800:])
        self.assertTrue("non-black" in out or "explanatory-note" in out or "overlap" in out)


if __name__ == "__main__":
    unittest.main(verbosity=2)
