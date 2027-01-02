# -*- coding: utf-8 -*-
"""Layout & typography HARD gates for academic-report-ppt (v3, 2027-01-01).

Why: v18 shipped with (a) text/text and text/figure overlaps, (b) titles in blue instead of black,
(c) explanatory notes ("注：…") and disclaimers on slides, (d) too much text per slide.
This script makes those four failure modes machine-detectable.

Usage:
  python check_layout.py deck.pptx [--max-body-chars 45] [--max-text-blocks 7]
                                   [--ban-notes] [--black-only] [--json]
                                   [--allow-white-text] [--accent-text HEX]
                                   [--allow-text-colors HEX,HEX,...]
                                   [--max-palette-text-share FLOAT]
                                   [--nav-strip-cm FLOAT]

Checks (per slide):
  1. overlap  : text-text / text-picture / picture-picture / line-text  (zero tolerance)
  2. typography: every EXPLICIT text colour must be neutral dark (black / grey system):
                 saturation (max-min RGB) <= 24 and mean RGB <= 140.
                 Blue / orange / red text fails.  (Chart PNG internals are out of scope.)
                 White text passes only with --allow-white-text; a single accent colour
                 passes only with --accent-text (<=12% of chars); a style palette (e.g.
                 P03 = 35571) passes only via --allow-text-colors HEX,HEX,... (exact hex
                 whitelist; theme-scheme colours still fail; every other gate unchanged).
  3. no notes : slide text must not contain explanatory-note prefixes or disclaimer phrases
                 (注：/说明：/来源：/口径：/仅供参考/不代表/非官方/...)
  4. budget   : body CJK chars (title & page number excluded) <= --max-body-chars;
                 text blocks per slide <= --max-text-blocks
  5. margin   : text/picture must sit inside the 10% content box.
                 --nav-strip-cm F (S02 left nav strip, 35571 measured 4.88 cm) exempts
                 ONLY text boxes lying entirely inside the left strip [0,F] x [0,H] from
                 the margin check.  Overlap / notes / budget / title / colour checks are
                 NOT exempted.

Exit codes: 0 = PASS, 1 = FAIL, 2 = bad input.
"""
from __future__ import annotations

import argparse
import json
import re
import sys

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

EMU_IN = 914400.0
GAP_IN = 0.02          # overlap tolerance (inches) per axis
SAFE_SLACK_IN = 0.05   # shapes may exceed slide bounds by this much

BANNED_NOTE = [
    "注：", "注:", "说明：", "说明:", "来源：", "来源:", "资料来源", "数据来源",
    "口径：", "口径:", "备注：", "备注:", "仅供参考", "不代表", "非官方", "不构成",
    "仅供", "图注：", "表注：", "（注", "(注",
]
PAGE_NUM_RE = re.compile(r"^[\s\d/|–\-第页共]*\d[\d\s/|–\-第页共]*$")
CJK_RE = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]")


def is_picture(shape) -> bool:
    if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
        return True
    try:
        return hasattr(shape, "image") and shape.image is not None
    except Exception:
        return False


def is_line(shape) -> bool:
    if shape.shape_type == MSO_SHAPE_TYPE.LINE:
        return True
    return hasattr(shape, "begin_x") and hasattr(shape, "end_x")


def box_in(shape):
    return (shape.left / EMU_IN, shape.top / EMU_IN,
            (shape.left + shape.width) / EMU_IN, (shape.top + shape.height) / EMU_IN)


def inter(a, b):
    ix = min(a[2], b[2]) - max(a[0], b[0])
    iy = min(a[3], b[3]) - max(a[1], b[1])
    return ix, iy


def seg_hits_box(x1, y1, x2, y2, box, pad=0.05):
    """True if segment (x1,y1)-(x2,y2) crosses the interior of box shrunk by pad."""
    ix0, iy0, ix1, iy1 = box[0] + pad, box[1] + pad, box[2] - pad, box[3] - pad
    if ix1 <= ix0 or iy1 <= iy0:
        return False
    dx, dy = x2 - x1, y2 - y1
    p = [-dx, dx, -dy, dy]
    q = [x1 - ix0, ix1 - x1, y1 - iy0, iy1 - y1]
    u0, u1 = 0.0, 1.0
    for pi, qi in zip(p, q):
        if abs(pi) < 1e-12:
            if qi < 0:
                return False
        else:
            t = qi / pi
            if pi < 0:
                if t > u1:
                    return False
                u0 = max(u0, t)
            else:
                if t < u0:
                    return False
                u1 = min(u1, t)
    return u0 <= u1


def rgb_stats(rgb) -> tuple[int, int, int, int, int]:
    r, g, b = rgb[0], rgb[1], rgb[2]
    return max(r, g, b) - min(r, g, b), (r + g + b) // 3, r, g, b


def text_runs(shape):
    """Yield (text, color_rgb_or_None) for every run in shape (incl. table cells)."""
    if getattr(shape, "has_table", False) and shape.has_table:
        for row in shape.table.rows:
            for cell in row.cells:
                for p in cell.text_frame.paragraphs:
                    for r in p.runs:
                        yield r.text, run_rgb(r)
        return
    if getattr(shape, "has_text_frame", False):
        for p in shape.text_frame.paragraphs:
            for r in p.runs:
                yield r.text, run_rgb(r)


def run_rgb(run):
    """Return (r,g,b) for explicit sRGB runs, None for inherited, 'theme' for scheme colours."""
    try:
        c = run.font.color
        if c is None or c.type is None:
            return None
        try:
            return tuple(c.rgb)
        except Exception:
            return "theme"
    except Exception:
        return None



def _char_w(ch, size_pt):
    o = ord(ch)
    if o > 0x2E80 or ch in "（），。、；：？！“”‘’—…→≥≤·×÷−–":
        return size_pt
    if ch == " ":
        return 0.30 * size_pt
    return 0.56 * size_pt


def est_text_height_in(shape):
    """Estimate wrapped text height (inches) from runs; None if no sized runs."""
    w_in = (shape.width - shape.text_frame.margin_left - shape.text_frame.margin_right) / EMU_IN
    if w_in <= 0:
        return None
    total_pt = 0.0
    total_lines = 0
    any_run = False
    for para in shape.text_frame.paragraphs:
        runs = [r for r in para.runs if r.text]
        if not runs:
            continue
        any_run = True
        sizes = [r.font.size.pt if r.font.size is not None else None for r in runs]
        sizes = [x for x in sizes if x is not None]
        if not sizes:
            return None
        ps = max(sizes)
        width_pt = 0.0
        for r in runs:
            rs = r.font.size.pt if r.font.size is not None else ps
            width_pt += sum(_char_w(c, rs) for c in r.text)
        import math
        lines = max(1, math.ceil(width_pt / (w_in * 72.0) - 1e-6))
        ls = para.line_spacing
        ls = ls if isinstance(ls, float) else 1.2
        total_pt += lines * ps * ls
        total_lines += lines
    if not any_run:
        return None
    return total_lines, total_pt / 72.0

def slide_report(slide, idx, sw_in, sh_in, args):
    texts, pics, lines = [], [], []
    for shape in slide.shapes:
        b = box_in(shape)
        name = shape.name or ""
        if is_line(shape):
            lines.append((name, b, shape))
        elif is_picture(shape):
            pics.append((name, b))
        elif getattr(shape, "has_text_frame", False) and shape.text_frame.text.strip():
            texts.append((name, b, shape))
        elif getattr(shape, "has_table", False) and shape.has_table:
            pics.append((name, b))
    hits = []
    # ---- 1. overlap ----
    for i in range(len(texts)):
        for j in range(i + 1, len(texts)):
            ix, iy = inter(texts[i][1], texts[j][1])
            if ix > GAP_IN and iy > GAP_IN:
                hits.append({"kind": "TEXT-TEXT", "a": texts[i][0], "b": texts[j][0],
                             "ix": round(ix, 2), "iy": round(iy, 2),
                             "a_txt": texts[i][2].text_frame.text[:24].replace("\n", " "),
                             "b_txt": texts[j][2].text_frame.text[:24].replace("\n", " ")})
    for tn, tb, _ in texts:
        for pn, pb in pics:
            ix, iy = inter(tb, pb)
            if ix > GAP_IN and iy > GAP_IN:
                hits.append({"kind": "TEXT-PICTURE", "a": tn, "b": pn,
                             "ix": round(ix, 2), "iy": round(iy, 2)})
    for i in range(len(pics)):
        for j in range(i + 1, len(pics)):
            ix, iy = inter(pics[i][1], pics[j][1])
            if ix > 0.05 and iy > 0.05:
                hits.append({"kind": "PICTURE-PICTURE", "a": pics[i][0], "b": pics[j][0],
                             "ix": round(ix, 2), "iy": round(iy, 2)})
    for ln, lb, shp in lines:
        try:
            x1, y1 = shp.begin_x / EMU_IN, shp.begin_y / EMU_IN
            x2, y2 = shp.end_x / EMU_IN, shp.end_y / EMU_IN
        except Exception:
            x1, y1, x2, y2 = lb[0], lb[1], lb[2], lb[3]
        for tn, tb, _ in texts:
            if seg_hits_box(x1, y1, x2, y2, tb):
                hits.append({"kind": "LINE-TEXT", "a": ln, "b": tn})
    # ---- text overflow estimate (wrapped text taller than its box) ----
    for tn, tb, shp in texts:
        est = est_text_height_in(shp)
        if est is not None:
            n_lines, h_est = est
            box_h = tb[3] - tb[1]
            if n_lines >= 2 and h_est > box_h * 1.15 + 0.04:
                hits.append({"kind": "TEXT-OVERFLOW", "a": tn, "b": "",
                             "lines": n_lines, "est_in": round(h_est, 2),
                             "box_in": round(box_h, 2),
                             "txt": shp.text_frame.text[:24].replace("\n", " ")})
    # ---- overflow outside slide ----
    for name, b, *_ in [(t[0], t[1]) for t in texts] + [(p[0], p[1]) for p in pics]:
        if b[0] < -SAFE_SLACK_IN or b[1] < -SAFE_SLACK_IN or \
                b[2] > sw_in + SAFE_SLACK_IN or b[3] > sh_in + SAFE_SLACK_IN:
            hits.append({"kind": "OFFSLIDE", "a": name, "b": "",
                         "box": [round(v, 2) for v in b]})
    # ---- margin check: inside the 10% content box (33.87x19.05 -> x 3.39..30.48, y 1.91..18.3) ----
    # box_in() returns inches -> convert the 10% content box from cm to inches
    L_M, R_M, T_M, B_M = ((3.39 - 0.45) / 2.54, (33.87 - 3.39 + 0.45) / 2.54,
                          (1.91 - 0.45) / 2.54, 18.35 / 2.54)
    margin_box = (getattr(args, "margin_box_cm", "") or "").strip()
    if margin_box:
        try:
            parts = [float(v) for v in margin_box.split(",")]
        except ValueError:
            parts = []
        if len(parts) == 4:
            L_M, R_M, T_M, B_M = (parts[0] / 2.54, parts[1] / 2.54,
                                  parts[2] / 2.54, parts[3] / 2.54)
    strip_in = float(getattr(args, "nav_strip_cm", 0.0) or 0.0) / 2.54

    def in_nav_strip(box) -> bool:
        """S02: text sitting entirely inside the left nav strip [0,F] x [0,H] (inches)."""
        if strip_in <= 0:
            return False
        return (box[0] >= -SAFE_SLACK_IN and box[2] <= strip_in + 1e-6
                and box[1] >= -SAFE_SLACK_IN and box[3] <= sh_in + SAFE_SLACK_IN)

    for name, b, *_ in [(t[0], t[1]) for t in texts] + [(p[0], p[1]) for p in pics]:
        if b[0] < L_M or b[2] > R_M or b[1] < T_M or b[3] > B_M:
            if any(t[0] == name and in_nav_strip(t[1]) for t in texts):
                continue
            hits.append({"kind": "MARGIN", "a": name, "b": "",
                         "box": [round(v, 2) for v in b]})
    # ---- 2. colour ----
    colour_bad = []
    sizes = []
    accent_hex = (args.accent_text or "").upper().lstrip("#")
    allow_colors = {c.strip().upper().lstrip("#")
                    for c in (getattr(args, "allow_text_colors", "") or "").split(",")
                    if c.strip()}
    accent_chars = 0
    total_chars = 0
    allow_chars = 0
    for tn, tb, shp in texts:
        total_chars += len(shp.text_frame.text.replace(" ", ""))
        for text, rgb in text_runs(shp):
            if rgb == "theme":
                colour_bad.append({"shape": tn, "color": "THEME-SCHEME", "text": text[:20]})
            elif rgb is not None:
                r, g, b = rgb[0], rgb[1], rgb[2]
                hexv = "%02X%02X%02X" % (r, g, b)
                if accent_hex and hexv == accent_hex:
                    accent_chars += len(text.replace(" ", ""))
                    continue
                if hexv in allow_colors:
                    allow_chars += len(text.replace(" ", ""))
                    continue
                if args.allow_white_text and min(r, g, b) >= 238:
                    continue
                sat, mean = rgb_stats(rgb)[0], rgb_stats(rgb)[1]
                if sat > 24 or mean > 140:
                    colour_bad.append({"shape": tn, "color": hexv, "text": text[:20]})
        for p in shp.text_frame.paragraphs:
            for r in p.runs:
                if r.font.size is not None:
                    sizes.append(r.font.size.pt)
    accent_share = round(accent_chars / max(1, total_chars), 3)
    palette_share = round(allow_chars / max(1, total_chars), 3)
    # ---- 3. banned notes / disclaimers ----
    joined = "\n".join(shp.text_frame.text for _, _, shp in texts)
    note_bad = [w for w in BANNED_NOTE if w in joined]
    # ---- 4. budget ----
    page_shapes = [t for t in texts if PAGE_NUM_RE.match(t[2].text_frame.text.strip())]
    content = [t for t in texts if t not in page_shapes]
    title_idx = None
    if content:
        def max_size(t):
            vals = [r.font.size.pt for p in t[2].text_frame.paragraphs for r in p.runs
                    if r.font.size is not None]
            return max(vals) if vals else 0.0
        title_idx = max(range(len(content)), key=lambda k: max_size(content[k]))
    body_texts = [t for k, t in enumerate(content) if k != title_idx]
    body_cjk = sum(len(CJK_RE.findall(t[2].text_frame.text)) for t in body_texts)
    blocks = len(content)
    title_txt = content[title_idx][2].text_frame.text if title_idx is not None else ""
    title_cjk = len(CJK_RE.findall(title_txt))
    title_wraps = False
    if title_idx is not None:
        est = est_text_height_in(content[title_idx][2])
        if est is not None and est[0] >= 2:
            title_wraps = True
    if "\n" in title_txt:
        title_wraps = True
    return {
        "slide": idx, "overlaps": hits, "colour_bad": colour_bad,
        "note_bad": note_bad, "body_cjk": body_cjk, "text_blocks": blocks,
        "title_guess": title_txt[:30], "title_cjk": title_cjk, "title_wraps": title_wraps,
        "accent_share": accent_share, "palette_share": palette_share,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("deck")
    ap.add_argument("--max-body-chars", type=int, default=45)
    ap.add_argument("--max-text-blocks", type=int, default=12)
    ap.add_argument("--max-title-chars", type=int, default=18)
    ap.add_argument("--ban-notes", dest="ban_notes", action="store_true", default=True)
    ap.add_argument("--allow-notes", dest="ban_notes", action="store_false")
    ap.add_argument("--black-only", dest="black_only", action="store_true", default=True)
    ap.add_argument("--allow-colour", dest="black_only", action="store_false")
    ap.add_argument("--allow-white-text", action="store_true", default=False,
                    help="style B/C/F: white text on dark bands is permitted")
    ap.add_argument("--accent-text", default="", metavar="HEX",
                    help="style E: one accent colour (e.g. D62728) allowed for <=12%% of chars")
    ap.add_argument("--allow-text-colors", default="", metavar="HEX,HEX,...",
                    help="style palette whitelist of explicit text colours, e.g. P03/35571: "
                         "0097A7,00B050,7030A0,1F4E79,EF8600 (exact hex; theme colours still fail)")
    ap.add_argument("--max-palette-text-share", type=float, default=0.0, metavar="FLOAT",
                    help="cap on share of chars in --allow-text-colors whitelist colours (0=off; e.g. 0.20)")
    ap.add_argument("--nav-strip-cm", type=float, default=0.0, metavar="FLOAT",
                    help="S02 left nav strip width in cm (35571 measured 4.88); exempts ONLY "
                         "text boxes lying fully inside [0,F] x [0,H] from the margin check")
    ap.add_argument("--margin-box-cm", default="", metavar="L,R,T,B",
                    help="override the margin envelope in cm (default L=2.94 R=30.93 T=1.46 "
                         "B=18.35). Use when replicating a measured reference deck whose "
                         "content runs to the page edge (e.g. 35571: 0.13,33.68,0.68,18.87)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    try:
        prs = Presentation(args.deck)
    except Exception as exc:  # noqa: BLE001
        print("ERROR: cannot open deck:", exc)
        return 2
    sw_in = prs.slide_width / EMU_IN
    sh_in = prs.slide_height / EMU_IN
    rows = [slide_report(s, i, sw_in, sh_in, args)
            for i, s in enumerate(prs.slides, 1)]
    problems = []
    for r in rows:
        if r["overlaps"]:
            problems.append("slide %d: %d overlap(s) %s" % (
                r["slide"], len(r["overlaps"]),
                "; ".join("%s(%s~%s)" % (h["kind"], h.get("a", ""), h.get("b", ""))
                          for h in r["overlaps"][:4])))
        if args.black_only and r["colour_bad"]:
            problems.append("slide %d: non-black text %s" % (
                r["slide"], ["%s %s" % (c["color"], c["text"]) for c in r["colour_bad"][:4]]))
        if args.ban_notes and r["note_bad"]:
            problems.append("slide %d: explanatory-note words %s" % (r["slide"], r["note_bad"]))
        if r["body_cjk"] > args.max_body_chars:
            problems.append("slide %d: body CJK chars %d > %d" % (
                r["slide"], r["body_cjk"], args.max_body_chars))
        if r["text_blocks"] > args.max_text_blocks:
            problems.append("slide %d: text blocks %d > %d" % (
                r["slide"], r["text_blocks"], args.max_text_blocks))
        if r.get("title_cjk", 0) > args.max_title_chars:
            problems.append("slide %d: title CJK %d > %d (%s)" % (
                r["slide"], r["title_cjk"], args.max_title_chars, r.get("title_guess", "")[:18]))
        if r.get("title_wraps"):
            problems.append("slide %d: title wraps to >1 line (%s)" % (
                r["slide"], r.get("title_guess", "")[:18]))
        if r.get("accent_share", 0) > 0.12:
            problems.append("slide %d: accent text share %.0f%% > 12%%" % (
                r["slide"], r["accent_share"] * 100))
        if args.max_palette_text_share > 0 and r.get("palette_share", 0) > args.max_palette_text_share:
            problems.append("slide %d: palette-coloured text share %.0f%% > %.0f%%" % (
                r["slide"], r["palette_share"] * 100, args.max_palette_text_share * 100))
    result = {
        "file": args.deck, "slides": len(rows),
        "thresholds": {"max_body_chars": args.max_body_chars,
                       "max_text_blocks": args.max_text_blocks,
                       "ban_notes": args.ban_notes, "black_only": args.black_only,
                       "allow_white_text": args.allow_white_text,
                       "accent_text": args.accent_text,
                       "allow_text_colors": args.allow_text_colors,
                       "nav_strip_cm": args.nav_strip_cm,
                       "max_palette_text_share": args.max_palette_text_share},
        "per_slide": rows, "problems": problems, "pass": not problems,
    }
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("file:", args.deck)
        print("slide  overlap  colour_bad  note_bad  body_cjk  blocks")
        for r in rows:
            print("%5d  %7d  %10d  %8d  %8d  %6d" % (
                r["slide"], len(r["overlaps"]), len(r["colour_bad"]), len(r["note_bad"]),
                r["body_cjk"], r["text_blocks"]))
        print("VERDICT:", "PASS" if not problems else "FAIL")
        for p in problems:
            print(" -", p)
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
