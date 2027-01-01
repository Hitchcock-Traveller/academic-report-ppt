# -*- coding: utf-8 -*-
"""Mechanical QA for an academic report PPTX.

Usage:
  python check_deck.py deck.pptx [--max-slides 10] [--min-images 7] [--min-notes 1]
"""
from __future__ import annotations
import argparse
import json
import re
import sys
from pathlib import Path
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

DEFAULT_BANNED = [
    "一句话说清楚", "边界先说清", "哪些能说", "哪些还不能说", "能说", "不能说",
    "不是官方测试", "不是官方成绩", "不主张", "免费午餐", "三句话带走",
    "不替代主指标", "不产生官方成绩",
]
PLACEHOLDER_PATTERNS = [
    re.compile(r"lorem", re.I), re.compile(r"ipsum", re.I),
    re.compile(r"\bTODO\b", re.I), re.compile(r"\bTBD\b", re.I),
    re.compile(r"<TODO>", re.I), re.compile(r"\{\{.*?\}\}"),
    re.compile(r"\(\s*\)"), re.compile(r"\[\s*\]"), re.compile(r"xxxx", re.I),
]


def slide_texts(slide) -> list[str]:
    out = []
    for shape in slide.shapes:
        if shape.has_text_frame:
            for p in shape.text_frame.paragraphs:
                txt = "".join(r.text for r in p.runs).strip()
                if txt:
                    out.append(txt)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("deck")
    ap.add_argument("--max-slides", type=int, default=10)
    ap.add_argument("--min-images", type=int, default=7)
    ap.add_argument("--min-notes", type=int, default=1)
    ap.add_argument("--banned", nargs="*", default=DEFAULT_BANNED)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    path = Path(args.deck)
    if not path.is_file():
        print("ERROR: deck not found:", path)
        return 2
    prs = Presentation(str(path))
    slides = list(prs.slides)
    n = len(slides)
    if prs.slide_width is None or prs.slide_height is None:
        print("ERROR: slide size missing")
        return 2
    ratio = float(prs.slide_width) / float(prs.slide_height)
    images = 0
    missing_notes = []
    placeholder_hits = []
    banned_hits = []
    per_slide = []
    for i, s in enumerate(slides, 1):
        texts = slide_texts(s)
        joined = "\n".join(texts)
        per_slide.append({"slide": i, "chars": len(joined), "text": joined})
        for shape in s.shapes:
            if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                images += 1
        notes = ""
        if s.has_notes_slide:
            tf = s.notes_slide.notes_text_frame
            notes = tf.text.strip() if tf is not None else ""
        if len(notes) < args.min_notes:
            missing_notes.append(i)
        for pat in PLACEHOLDER_PATTERNS:
            if pat.search(joined):
                placeholder_hits.append({"slide": i, "pattern": pat.pattern})
        for phrase in args.banned:
            if phrase and phrase in joined:
                banned_hits.append({"slide": i, "phrase": phrase})
    problems = []
    if n > args.max_slides:
        problems.append(f"slide_count {n} > {args.max_slides}")
    if abs(ratio - 16 / 9) > 0.02:
        problems.append(f"aspect_ratio {ratio:.4f} not ~1.7778")
    if images < args.min_images:
        problems.append(f"images {images} < {args.min_images}")
    if missing_notes:
        problems.append(f"slides missing notes: {missing_notes}")
    if placeholder_hits:
        problems.append(f"placeholder hits: {placeholder_hits}")
    if banned_hits:
        problems.append(f"banned phrase hits: {banned_hits}")
    result = {
        "file": str(path), "slides": n, "aspect_ratio": round(ratio, 4),
        "images": images, "missing_notes": missing_notes,
        "placeholder_hits": placeholder_hits, "banned_phrase_hits": banned_hits,
        "problems": problems, "pass": not problems,
    }
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"file: {path}")
        print(f"slides: {n}; aspect: {ratio:.4f}; images: {images}")
        print("missing_notes:", missing_notes or "none")
        print("placeholder_hits:", placeholder_hits or "none")
        print("banned_phrase_hits:", banned_hits or "none")
        print("VERDICT:", "PASS" if not problems else "FAIL")
        for p in problems:
            print(" -", p)
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
