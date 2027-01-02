# -*- coding: utf-8 -*-
"""Unit tests for academic-report-ppt v3 scripts/check_layout.py (2027-01-01).

Run:  python -X utf8 -m unittest discover -s scripts/tests -v
      (from .../.agents/skills/academic-report-ppt)
"""
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_THEME_COLOR
from pptx.enum.shapes import MSO_CONNECTOR
from pptx.util import Cm, Pt

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent
sys.path.insert(0, str(SCRIPTS))
import check_layout as CL  # noqa: E402

TMP = Path(tempfile.mkdtemp(prefix="acl_v3_"))
IMG = TMP / "blank.png"


def _png(size=(400, 300), color=(255, 255, 255)):
    from PIL import Image
    if not IMG.exists():
        Image.new("RGB", size, color).save(IMG)
    return str(IMG)


def _new():
    prs = Presentation()
    prs.slide_width = Cm(33.87)
    prs.slide_height = Cm(19.05)
    return prs, prs.slide_layouts[6]


def _tb(slide, x, y, w, h, text, size=18, color="000000", bold=False):
    box = slide.shapes.add_textbox(Cm(x), Cm(y), Cm(w), Cm(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Cm(0)
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = RGBColor.from_string(color)
    return box


def _line(slide, x1, y1, x2, y2):
    return slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Cm(x1), Cm(y1), Cm(x2), Cm(y2))


def _base_deck():
    """A minimal v3-compliant slide: black title + 1 support line + page number."""
    prs, blank = _new()
    s = prs.slides.add_slide(blank)
    _tb(s, 3.39, 1.91, 20.0, 1.3, "窗点认得出，整窗对不上", size=30, bold=True)
    _tb(s, 3.39, 4.0, 16.0, 1.0, "窗 Recall 0.8121，AP50 0.0075", size=18)
    return prs, s


def _run(prs, extra=()):
    path = TMP / "case.pptx"
    prs.save(str(path))
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = CL.main([str(path), "--json", *extra])
    out = buf.getvalue()
    try:
        data = json.loads(out)
    except Exception:
        data = {}
    return rc, data, out


class CheckLayoutUnit(unittest.TestCase):
    def test_clean_deck_passes(self):
        prs, s = _base_deck()
        _tb(s, 3.39, 17.5, 4.0, 0.55, "1 / 1", size=10, color="666666")
        rc, d, _ = _run(prs)
        self.assertEqual(rc, 0)
        self.assertTrue(d.get("pass"))
        self.assertEqual(d["per_slide"][0]["overlaps"], [])

    def test_black_system_colors_allowed(self):
        prs, s = _base_deck()
        _tb(s, 3.39, 6.0, 10.0, 0.8, "黑色标题", size=18, color="000000", bold=True)
        _tb(s, 3.39, 7.0, 10.0, 0.8, "深灰正文", size=16, color="333333")
        _tb(s, 3.39, 8.0, 10.0, 0.8, "中性灰辅助", size=12, color="666666")
        rc, d, _ = _run(prs)
        self.assertEqual(rc, 0, d.get("problems"))

    def test_colored_text_fails(self):
        prs, s = _base_deck()
        _tb(s, 3.39, 6.0, 16.0, 0.9, "蓝色标题不允许", size=22, color="1F4E96", bold=True)
        rc, d, _ = _run(prs)
        self.assertEqual(rc, 1)
        self.assertTrue(any("non-black" in p for p in d["problems"]), d["problems"])

    def test_white_text_fails(self):
        prs, s = _base_deck()
        _tb(s, 3.39, 6.0, 16.0, 0.9, "白字也不行", size=18, color="FFFFFF")
        rc, d, _ = _run(prs)
        self.assertEqual(rc, 1)

    def test_text_text_overlap_fails(self):
        prs, s = _base_deck()
        _tb(s, 3.39, 10.0, 12.0, 1.0, "第一块文字", size=18)
        _tb(s, 6.0, 10.3, 12.0, 1.0, "第二块文字", size=18)
        rc, d, _ = _run(prs)
        self.assertEqual(rc, 1)
        kinds = [h["kind"] for h in d["per_slide"][0]["overlaps"]]
        self.assertIn("TEXT-TEXT", kinds)

    def test_text_picture_overlap_fails(self):
        prs, s = _base_deck()
        s.shapes.add_picture(_png(), Cm(6.0), Cm(8.0), width=Cm(8.0), height=Cm(6.0))
        _tb(s, 6.5, 9.0, 6.0, 1.0, "压在图上", size=16)
        rc, d, _ = _run(prs)
        self.assertEqual(rc, 1)
        kinds = [h["kind"] for h in d["per_slide"][0]["overlaps"]]
        self.assertIn("TEXT-PICTURE", kinds)

    def test_line_through_text_fails(self):
        prs, s = _base_deck()
        _tb(s, 3.39, 10.0, 12.0, 1.2, "分隔线穿字", size=18)
        _line(s, 2.0, 10.6, 20.0, 10.6)
        rc, d, _ = _run(prs)
        self.assertEqual(rc, 1)
        kinds = [h["kind"] for h in d["per_slide"][0]["overlaps"]]
        self.assertIn("LINE-TEXT", kinds)

    def test_line_at_text_edge_passes(self):
        """Regression: a rule touching the bbox edge is NOT an overlap."""
        prs, s = _base_deck()
        _tb(s, 3.39, 10.0, 12.0, 1.2, "表下细线贴边", size=18)
        _line(s, 2.0, 11.2, 20.0, 11.2)
        rc, d, _ = _run(prs)
        self.assertEqual(rc, 0, d.get("problems"))

    def test_note_word_fails(self):
        prs, s = _base_deck()
        _tb(s, 3.39, 6.0, 20.0, 0.8, "注：这是一条注释行", size=14)
        rc, d, _ = _run(prs)
        self.assertEqual(rc, 1)
        self.assertTrue(d["per_slide"][0]["note_bad"], d)

    def test_disclaimer_fails(self):
        prs, s = _base_deck()
        _tb(s, 3.39, 6.0, 20.0, 0.8, "结果仅供参考", size=14)
        rc, d, _ = _run(prs)
        self.assertEqual(rc, 1)
        self.assertIn("仅供参考", d["per_slide"][0]["note_bad"])

    def test_body_budget_fails(self):
        prs, s = _base_deck()
        long_text = "这是一段很长的解释文字用来测试字数预算是否会被触发因为它已经超过了四十五个汉字的上限所以应当判为不合格"
        _tb(s, 3.39, 6.0, 26.0, 2.0, long_text, size=16)
        rc, d, _ = _run(prs, ["--max-body-chars", "45"])
        self.assertEqual(rc, 1)
        self.assertTrue(any("body CJK chars" in p for p in d["problems"]), d["problems"])

    def test_body_budget_threshold_override(self):
        prs, s = _base_deck()
        _tb(s, 3.39, 6.0, 26.0, 2.0, "短句一。短句二。", size=16)   # ~5 CJK
        rc, d, _ = _run(prs, ["--max-body-chars", "45"])
        self.assertEqual(rc, 0, d.get("problems"))
        rc2, d2, _ = _run(prs, ["--max-body-chars", "2"])
        self.assertEqual(rc2, 1)   # override really changes the verdict
        self.assertTrue(any("body CJK chars" in x for x in d2["problems"]))

    def test_text_blocks_budget_fails(self):
        prs, s = _base_deck()
        y = 5.0
        for i in range(13):
            _tb(s, 3.39, y, 6.0, 0.7, "块%d" % i, size=14, color="333333")
            y += 0.9
        rc, d, _ = _run(prs)   # default --max-text-blocks 12
        self.assertEqual(rc, 1)
        self.assertTrue(any("text blocks" in p for p in d["problems"]), d["problems"])
        self.assertEqual(d["thresholds"]["max_text_blocks"], 12)

    def test_title_too_long_fails(self):
        prs, _ = _new()
        s = prs.slides.add_slide(prs.slide_layouts[6])
        _tb(s, 3.39, 1.91, 26.0, 1.6,
            "这一页标题明显太长了已经远远超过了十八个汉字的上限规则", size=30, bold=True)
        rc, d, _ = _run(prs)
        self.assertEqual(rc, 1)
        self.assertTrue(any("title CJK" in p for p in d["problems"]), d["problems"])

    def test_theme_scheme_colour_fails(self):
        prs, s = _base_deck()
        box = s.shapes.add_textbox(Cm(3.39), Cm(6.0), Cm(12.0), Cm(0.9))
        tf = box.text_frame
        r = tf.paragraphs[0].add_run()
        r.text = "主题色标题"
        r.font.size = Pt(20)
        r.font.color.theme_color = MSO_THEME_COLOR.ACCENT_1
        rc, d, _ = _run(prs)
        self.assertEqual(rc, 1)
        self.assertTrue(any(x.get("color") == "THEME-SCHEME"
                            for x in d["per_slide"][0]["colour_bad"]),
                        d["per_slide"][0]["colour_bad"])

    def test_margin_fails(self):
        prs, s = _base_deck()
        _tb(s, 1.5, 6.0, 8.0, 0.8, "贴左边", size=16)
        rc, d, _ = _run(prs)
        self.assertEqual(rc, 1)
        kinds = [h["kind"] for h in d["per_slide"][0]["overlaps"]]
        self.assertIn("MARGIN", kinds)

    def test_margin_box_override_allows_edge_text(self):
        """--margin-box-cm re-bases the envelope (35571 实测基线) without disabling OFFSLIDE."""
        prs, s = _base_deck()
        _tb(s, 30.0, 6.0, 3.5, 0.8, "靠右缘", size=16)
        rc0, d0, _ = _run(prs)
        self.assertEqual(rc0, 1)
        self.assertIn("MARGIN", [h["kind"] for h in d0["per_slide"][0]["overlaps"]])
        rc1, d1, _ = _run(prs, ("--margin-box-cm", "0.10,33.70,0.60,18.90"))
        self.assertEqual(rc1, 0, d1["per_slide"][0]["overlaps"])
        self.assertEqual(d1["per_slide"][0]["overlaps"], [])

    def test_margin_box_override_keeps_offslide(self):
        prs, s = _base_deck()
        _tb(s, 32.0, 6.0, 4.0, 0.8, "出画布", size=16)
        rc, d, _ = _run(prs, ("--margin-box-cm", "0.10,33.70,0.60,18.90"))
        self.assertEqual(rc, 1)
        self.assertIn("OFFSLIDE", [h["kind"] for h in d["per_slide"][0]["overlaps"]])

    def test_margin_box_bad_value_falls_back(self):
        prs, s = _base_deck()
        _tb(s, 1.5, 6.0, 8.0, 0.8, "贴左边", size=16)
        rc, d, _ = _run(prs, ("--margin-box-cm", "abc"))
        self.assertEqual(rc, 1)
        self.assertIn("MARGIN", [h["kind"] for h in d["per_slide"][0]["overlaps"]])

    def test_text_overflow_fails(self):
        prs, s = _base_deck()
        # narrow box + long text at 18pt => estimated 2-3 wrapped lines > box height
        _tb(s, 3.39, 6.0, 3.0, 0.6, "这是一段很长的句子会被换成很多行放不下", size=18)
        rc, d, _ = _run(prs)
        self.assertEqual(rc, 1)
        kinds = [h["kind"] for h in d["per_slide"][0]["overlaps"]]
        self.assertIn("TEXT-OVERFLOW", kinds)

    def test_offslide_fails(self):
        prs, s = _base_deck()
        _tb(s, 32.0, 6.0, 6.0, 0.8, "出画布", size=16)
        rc, d, _ = _run(prs)
        self.assertEqual(rc, 1)
        kinds = [h["kind"] for h in d["per_slide"][0]["overlaps"]]
        self.assertIn("OFFSLIDE", kinds)

    def test_template_demo_passes_layout_gate(self):
        import subprocess
        demo = TMP / "demo.pptx"
        r = subprocess.run([sys.executable, "-X", "utf8", str(SCRIPTS / "deck_template.py"),
                            "--demo", str(demo)], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stderr)
        rc, d, _ = _run_file(demo)
        self.assertEqual(rc, 0, d.get("problems"))

    def test_white_text_allowed_with_flag(self):
        prs, s = _base_deck()
        _tb(s, 3.39, 6.0, 16.0, 0.9, "深底白字", size=18, color="FFFFFF")
        rc, d, _ = _run(prs)
        self.assertEqual(rc, 1)                      # default: white fails
        rc2, d2, _ = _run(prs, ["--allow-white-text"])
        self.assertEqual(rc2, 0, d2.get("problems"))

    def test_accent_text_flag_and_budget(self):
        prs, s = _base_deck()
        _tb(s, 3.39, 6.0, 16.0, 0.9, "红", size=18, color="D62728")   # 1 char -> share ~3%
        rc, d, _ = _run(prs)
        self.assertEqual(rc, 1)                      # default: colour fails
        rc2, d2, _ = _run(prs, ["--accent-text", "D62728"])
        self.assertEqual(rc2, 0, d2.get("problems"))
        # 超预算：满屏红字（accent share >12%）
        prs2, s2 = _base_deck()
        _tb(s2, 3.39, 6.0, 26.0, 0.9, "红" * 40, size=18, color="D62728")
        rc3, d3, _ = _run(prs2, ["--accent-text", "D62728"])
        self.assertEqual(rc3, 1)
        self.assertTrue(any("accent text share" in p for p in d3["problems"]), d3["problems"])

    def test_allow_text_colors_whitelist_passes(self):
        """P03 / 35571 palette: whitelisted hex text colours pass with --allow-text-colors."""
        prs, s = _base_deck()
        _tb(s, 3.39, 6.0, 16.0, 0.9, "青字术语", size=18, color="0097A7")
        _tb(s, 3.39, 7.0, 16.0, 0.9, "绿字术语", size=18, color="00B050")
        _tb(s, 3.39, 8.0, 16.0, 0.9, "紫字术语", size=18, color="7030A0")
        rc, d, _ = _run(prs)
        self.assertEqual(rc, 1)                                   # default: colour fails
        rc2, d2, _ = _run(prs, ["--allow-text-colors",
                                "0097A7,00B050,7030A0,1F4E79,EF8600"])
        self.assertEqual(rc2, 0, d2.get("problems"))
        self.assertEqual(d2["thresholds"]["allow_text_colors"],
                         "0097A7,00B050,7030A0,1F4E79,EF8600")

    def test_allow_text_colors_other_colour_still_fails(self):
        """A colour outside the whitelist (e.g. CGVC red D62728) still fails."""
        prs, s = _base_deck()
        _tb(s, 3.39, 6.0, 16.0, 0.9, "旧红字", size=18, color="D62728")
        rc, d, _ = _run(prs, ["--allow-text-colors", "0097A7,00B050,7030A0,1F4E79,EF8600"])
        self.assertEqual(rc, 1)
        self.assertTrue(any("non-black" in p for p in d["problems"]), d["problems"])

    def test_allow_text_colors_theme_still_fails(self):
        """The palette whitelist must never unlock theme-scheme colours."""
        prs, s = _base_deck()
        box = s.shapes.add_textbox(Cm(3.39), Cm(6.0), Cm(12.0), Cm(0.9))
        r = box.text_frame.paragraphs[0].add_run()
        r.text = "主题色术语"
        r.font.size = Pt(20)
        r.font.color.theme_color = MSO_THEME_COLOR.ACCENT_1
        rc, d, _ = _run(prs, ["--allow-text-colors", "0097A7,00B050,7030A0,1F4E79,EF8600"])
        self.assertEqual(rc, 1)
        self.assertTrue(any(x.get("color") == "THEME-SCHEME"
                            for x in d["per_slide"][0]["colour_bad"]),
                        d["per_slide"][0]["colour_bad"])

    def test_allow_text_colors_does_not_relax_budget_notes_or_overlap(self):
        """Whitelisted colour is the ONLY thing that changes: hard gates still fire."""
        prs, s = _base_deck()
        _tb(s, 3.39, 6.0, 26.0, 1.0, "注：注释行仍被禁", size=14, color="0097A7")
        rc, d, _ = _run(prs, ["--allow-text-colors", "0097A7"])
        self.assertEqual(rc, 1)
        self.assertTrue(d["per_slide"][0]["note_bad"], d)
        prs2, s2 = _base_deck()
        _tb(s2, 3.39, 6.0, 26.0, 2.0,
            "这是一段很长的解释文字用来测试字数预算是否会被触发因为它已经超过了四十五个汉字的上限所以应当判为不合格",
            size=16, color="0097A7")
        rc2, d2, _ = _run(prs2, ["--allow-text-colors", "0097A7"])
        self.assertEqual(rc2, 1)
        self.assertTrue(any("body CJK chars" in p for p in d2["problems"]), d2["problems"])
        prs3, s3 = _base_deck()
        _tb(s3, 3.39, 10.0, 12.0, 1.0, "色字一", size=18, color="0097A7")
        _tb(s3, 6.0, 10.3, 12.0, 1.0, "色字二", size=18, color="00B050")
        rc3, d3, _ = _run(prs3, ["--allow-text-colors", "0097A7,00B050"])
        self.assertEqual(rc3, 1)
        kinds = [h["kind"] for h in d3["per_slide"][0]["overlaps"]]
        self.assertIn("TEXT-TEXT", kinds)

    def test_max_palette_text_share(self):
        """v3.7: optional cap on whitelisted-colour text share (P03/35571); 0 = no cap."""
        prs, s = _base_deck()
        _tb(s, 3.39, 6.0, 16.0, 0.9, "青字术语", size=18, color="0097A7")
        rc, d, _ = _run(prs, ["--allow-text-colors", "0097A7"])
        self.assertEqual(rc, 0, d.get("problems"))
        self.assertGreater(d["per_slide"][0]["palette_share"], 0.0)
        rc2, d2, _ = _run(prs, ["--allow-text-colors", "0097A7", "--max-palette-text-share", "0.05"])
        self.assertEqual(rc2, 1)
        self.assertTrue(any("palette-coloured text share" in p for p in d2["problems"]), d2["problems"])
        rc3, d3, _ = _run(prs, ["--allow-text-colors", "0097A7", "--max-palette-text-share", "0.90"])
        self.assertEqual(rc3, 0, d3.get("problems"))
        self.assertEqual(d3["thresholds"]["max_palette_text_share"], 0.9)

    def test_nav_strip_exempts_margin_only_for_text_inside(self):
        """S02: text fully inside the left nav strip is exempt from MARGIN (and nothing else)."""
        prs, _ = _new()
        s = prs.slides.add_slide(prs.slide_layouts[6])
        _tb(s, 0.10, 4.56, 4.60, 0.70, "1 背景", size=14, color="FFFFFF")
        _tb(s, 5.30, 1.55, 20.0, 1.3, "窗点认得出，整窗对不上", size=20, bold=True)
        _tb(s, 5.30, 6.0, 16.0, 1.0, "窗 Recall 0.8121，AP50 0.0075", size=14)
        _tb(s, 28.9, 17.73, 2.0, 0.45, "2 / 10", size=10, color="595959")
        rc, d, _ = _run(prs, ["--allow-white-text"])              # flag off: nav text is MARGIN
        self.assertEqual(rc, 1)
        self.assertIn("MARGIN", [h["kind"] for h in d["per_slide"][0]["overlaps"]])
        rc2, d2, _ = _run(prs, ["--allow-white-text", "--nav-strip-cm", "4.88"])
        self.assertEqual(rc2, 0, d2.get("problems"))
        self.assertEqual(d2["thresholds"]["nav_strip_cm"], 4.88)

    def test_nav_strip_outside_text_still_fails_margin(self):
        """Text that pokes out of the nav strip is NOT exempt (e.g. x 0.10 w 12.0)."""
        prs, _ = _new()
        s = prs.slides.add_slide(prs.slide_layouts[6])
        _tb(s, 0.10, 4.56, 12.0, 0.70, "1 背景 这一块伸出竖条了", size=14, color="FFFFFF")
        _tb(s, 5.30, 1.55, 20.0, 1.3, "窗点认得出，整窗对不上", size=20, bold=True)
        rc, d, _ = _run(prs, ["--allow-white-text", "--nav-strip-cm", "4.88"])
        self.assertEqual(rc, 1)
        self.assertIn("MARGIN", [h["kind"] for h in d["per_slide"][0]["overlaps"]])

    def test_nav_strip_does_not_exempt_overlap(self):
        """Two nav-strip texts overlapping each other still FAIL (zero overlap unchanged)."""
        prs, _ = _new()
        s = prs.slides.add_slide(prs.slide_layouts[6])
        _tb(s, 0.10, 4.56, 4.60, 0.70, "1 背景", size=14, color="FFFFFF")
        _tb(s, 0.10, 4.70, 4.60, 0.70, "2 方法", size=14, color="9BACBC")
        _tb(s, 5.30, 1.55, 20.0, 1.3, "窗点认得出，整窗对不上", size=20, bold=True)
        rc, d, _ = _run(prs, ["--allow-white-text", "--nav-strip-cm", "4.88"])
        self.assertEqual(rc, 1)
        kinds = [h["kind"] for h in d["per_slide"][0]["overlaps"]]
        self.assertIn("TEXT-TEXT", kinds)

    def test_nav_strip_does_not_exempt_title_or_body_budget(self):
        """Nav strip labels still count toward the body CJK budget (hard gate unchanged)."""
        prs, _ = _new()
        s = prs.slides.add_slide(prs.slide_layouts[6])
        _tb(s, 0.10, 4.56, 4.60, 0.70, "一", size=14, color="FFFFFF")
        _tb(s, 5.30, 1.55, 20.0, 1.3, "标题", size=20, bold=True)
        _tb(s, 5.30, 6.0, 25.0, 1.0,
            "这一句正文已经明显超过了四十五个汉字的上限用来确认导航条标签也会被计入而非豁免再多写二十个字兜底",
            size=14)
        rc, d, _ = _run(prs, ["--allow-white-text", "--nav-strip-cm", "4.88"])
        self.assertEqual(rc, 1)
        self.assertTrue(any("body CJK chars" in p for p in d["problems"]), d["problems"])

    def test_bad_input_returns_2(self):
        self.assertEqual(CL.main([str(TMP / "missing.pptx")]), 2)


def _run_file(path, extra=()):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = CL.main([str(path), "--json", *extra])
    out = buf.getvalue()
    try:
        data = json.loads(out)
    except Exception:
        data = {}
    return rc, data, out


if __name__ == "__main__":
    unittest.main(verbosity=2)
