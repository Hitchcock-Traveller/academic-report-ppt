"""Deterministic quantitative style gate for white, image-led academic decks.

Usage:
  python check_style.py DECK.pptx [--preview-dir DIR] [--require-preview] [--json]

The checker is read-only. Preview files must be named slide<N>.png, .jpg, or
.jpeg. Exit codes: 0 = pass, 1 = style failure, 2 = deck not found.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import defaultdict
from io import BytesIO
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.enum.dml import MSO_FILL
from pptx.enum.shapes import MSO_SHAPE_TYPE

PREVIEW_RE = re.compile(r"^slide(\d+)\.(png|jpe?g)$", re.IGNORECASE)


def white_fraction(path: Path) -> float:
    """Return the fraction of pixels whose Pillow L luminance is above 245."""
    with Image.open(path) as im:
        gray = im.convert("L")
        hist = gray.histogram()
        total = gray.size[0] * gray.size[1]
    return sum(hist[246:]) / total if total else 0.0


def preview_metrics(directory: Path, slide_count: int):
    """Measure slide previews and return values plus deterministic problems."""
    problems = []
    if not directory.is_dir():
        return None, [], [f"preview_dir not found: {directory}"]
    numbered = []
    for path in directory.iterdir():
        match = PREVIEW_RE.match(path.name)
        if path.is_file() and match:
            numbered.append((int(match.group(1)), path))
    numbered.sort(key=lambda item: (item[0], item[1].name.lower()))
    numbers = [number for number, _ in numbered]
    expected = set(range(1, slide_count + 1))
    missing = sorted(expected - set(numbers))
    extra = sorted(set(numbers) - expected)
    duplicates = sorted({number for number in numbers if numbers.count(number) > 1})
    if len(numbered) != slide_count or missing or extra or duplicates:
        problems.append(
            f"preview_count/mapping mismatch: files={len(numbered)}, slides={slide_count}, "
            f"missing={missing}, extra={extra}, duplicate_numbers={duplicates}"
        )
    values = [white_fraction(path) for _, path in numbered]
    mean = sum(values) / len(values) if values else None
    return mean, values, problems


def text_overlap_count(slide) -> int:
    """Count text-box pairs whose intersection exceeds 25% of the smaller box."""
    boxes = []
    for shape in slide.shapes:
        if not getattr(shape, "has_text_frame", False) or not shape.text_frame.text.strip():
            continue
        if shape.width <= 0 or shape.height <= 0:
            continue
        boxes.append((shape.left, shape.top, shape.left + shape.width,
                      shape.top + shape.height, shape.width * shape.height))
    count = 0
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            intersection = max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(
                0, min(a[3], b[3]) - max(a[1], b[1]))
            if intersection > 0.25 * min(a[4], b[4]):
                count += 1
    return count


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deck")
    parser.add_argument("--preview-dir")
    parser.add_argument("--require-preview", action="store_true")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--min-white-fraction", type=float, default=0.78)
    parser.add_argument("--min-mean-image-area", type=float, default=0.30)
    parser.add_argument("--min-hero-pages", type=int, default=5)
    parser.add_argument("--max-big-fill-area-cm2", type=float, default=650.0)
    parser.add_argument("--max-big-fills-per-slide", type=int, default=4)
    parser.add_argument("--max-small-fills", type=int, default=60)
    parser.add_argument("--min-image-long-side", type=int, default=1600)
    parser.add_argument("--min-font-pt", type=float, default=9.5)
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    path = Path(args.deck)
    if not path.is_file():
        print("ERROR: deck not found:", path)
        return 2
    prs = Presentation(str(path))
    slides = list(prs.slides)
    slide_count = len(slides)
    slide_area = float(prs.slide_width) * float(prs.slide_height)
    aspect_ratio = float(prs.slide_width) / float(prs.slide_height)
    problems = []
    if abs(aspect_ratio - 16 / 9) > 0.02:
        problems.append(f"aspect_ratio {aspect_ratio:.4f} not ~1.7778")

    image_areas = []
    image_shas = defaultdict(list)
    image_long_sides = []
    image_read_errors = []
    big_fills_per_slide = []
    big_fill_area = 0.0
    small_fills = []
    font_sizes = []
    font_runs_no_size = 0
    overlap_per_slide = []

    for slide_number, slide in enumerate(slides, 1):
        picture_area = 0.0
        big_on_slide = 0
        for shape in slide.shapes:
            if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                picture_area += float(shape.width) * float(shape.height)
                try:
                    blob = shape.image.blob
                    digest = hashlib.sha256(blob).hexdigest()
                    image_shas[digest].append(slide_number)
                    with Image.open(BytesIO(blob)) as im:
                        image_long_sides.append(max(im.size))
                except (AttributeError, KeyError, OSError, TypeError, ValueError) as exc:
                    image_read_errors.append(f"slide {slide_number}: {exc}")
                continue
            fill = getattr(shape, "fill", None)
            if fill is not None and fill.type == MSO_FILL.SOLID:
                try:
                    rgb = fill.fore_color.rgb
                    color = str(rgb).upper() if rgb is not None else None
                except (AttributeError, ValueError):
                    color = None  # theme/scheme colors have no explicit RGB value
                if color and color != "FFFFFF":
                    width_cm = float(shape.width) / 360000.0
                    height_cm = float(shape.height) / 360000.0
                    area_cm2 = width_cm * height_cm
                    if area_cm2 > 4.0:
                        big_on_slide += 1
                        big_fill_area += area_cm2
                    else:
                        signature = (round(width_cm, 1), round(height_cm, 1), color)
                        small_fills.append((signature, slide_number))
            if getattr(shape, "has_text_frame", False):
                for paragraph in shape.text_frame.paragraphs:
                    for run in paragraph.runs:
                        if run.font.size is None:
                            font_runs_no_size += 1
                        else:
                            font_sizes.append(run.font.size.pt)
        image_areas.append(picture_area / slide_area if slide_area else 0.0)
        big_fills_per_slide.append(big_on_slide)
        overlap_per_slide.append(text_overlap_count(slide))

    images = sum(1 for slide in slides for shape in slide.shapes
                 if shape.shape_type == MSO_SHAPE_TYPE.PICTURE)
    image_area_mean = sum(image_areas) / slide_count if slide_count else 0.0
    hero_pages = sum(area >= args.min_mean_image_area for area in image_areas)
    duplicates = {sha: numbers for sha, numbers in image_shas.items() if len(numbers) > 1}
    if duplicates:
        problems.append("duplicate_image_sha: " + "; ".join(
            f"{sha[:12]} on slides {numbers}" for sha, numbers in sorted(duplicates.items())))
    if image_read_errors:
        problems.append("image_read_errors: " + " | ".join(image_read_errors))
    min_image_long_side = min(image_long_sides) if image_long_sides else None
    if min_image_long_side is not None and min_image_long_side < args.min_image_long_side:
        problems.append(f"min_image_long_side {min_image_long_side} < {args.min_image_long_side}")
    if image_area_mean < args.min_mean_image_area:
        problems.append(f"image_area_mean {image_area_mean:.4f} < {args.min_mean_image_area:.4f}")
    if hero_pages < args.min_hero_pages:
        problems.append(f"hero_pages {hero_pages} < {args.min_hero_pages}")

    white_mean = None
    white_per_slide = []
    if args.preview_dir:
        white_mean, white_per_slide, preview_problems = preview_metrics(
            Path(args.preview_dir), slide_count)
        problems.extend(preview_problems)
        if white_mean is not None and white_mean < args.min_white_fraction:
            problems.append(f"white_fraction_mean {white_mean:.4f} < {args.min_white_fraction:.4f}")
    elif args.require_preview:
        problems.append("white_fraction: preview required but --preview-dir not supplied")

    grouped_small = defaultdict(list)
    for signature, slide_number in small_fills:
        grouped_small[signature].append(slide_number)
    chart_micro_marks = sum(len(numbers) for numbers in grouped_small.values() if len(numbers) >= 10)
    small_fills_raw = len(small_fills)
    small_fills_total = small_fills_raw - chart_micro_marks
    big_fills_total = sum(big_fills_per_slide)
    if big_fill_area > args.max_big_fill_area_cm2:
        problems.append(f"big_fill_area_cm2_sum {big_fill_area:.2f} > {args.max_big_fill_area_cm2:.2f}")
    overloaded = [(i, count) for i, count in enumerate(big_fills_per_slide, 1)
                  if count > args.max_big_fills_per_slide]
    if overloaded:
        problems.append(f"big_fills_per_slide > {args.max_big_fills_per_slide}: {overloaded}")
    if small_fills_total > args.max_small_fills:
        problems.append(f"small_fills_total {small_fills_total} > {args.max_small_fills}")

    min_font_pt = min(font_sizes) if font_sizes else None
    if min_font_pt is not None and min_font_pt < args.min_font_pt:
        problems.append(f"min_font_pt {min_font_pt:.2f} < {args.min_font_pt:.2f}")
    thresholds = {
        "min_white_fraction": args.min_white_fraction,
        "min_mean_image_area": args.min_mean_image_area,
        "min_hero_pages": args.min_hero_pages,
        "max_big_fill_area_cm2": args.max_big_fill_area_cm2,
        "max_big_fills_per_slide": args.max_big_fills_per_slide,
        "max_small_fills": args.max_small_fills,
        "min_image_long_side": args.min_image_long_side,
        "min_font_pt": args.min_font_pt,
    }
    result = {
        "file": str(path), "slides": slide_count, "aspect_ratio": round(aspect_ratio, 4),
        "images": images, "image_area_mean": round(image_area_mean, 4),
        "image_area_per_slide": [round(value, 4) for value in image_areas],
        "hero_pages": hero_pages, "unique_image_shas": len(image_shas),
        "min_image_long_side": min_image_long_side,
        "white_fraction_mean": round(white_mean, 4) if white_mean is not None else None,
        "white_fraction_per_slide": [round(value, 4) for value in white_per_slide],
        "big_fills_total": big_fills_total, "big_fill_area_cm2_sum": round(big_fill_area, 2),
        "big_fills_per_slide": big_fills_per_slide, "small_fills_total": small_fills_total,
        "small_fills_raw": small_fills_raw, "chart_micro_marks": chart_micro_marks,
        "min_font_pt": min_font_pt, "text_overlap_pairs": sum(overlap_per_slide),
        "thresholds": thresholds, "problems": problems, "pass": not problems,
        "font_runs_explicit": len(font_sizes), "font_runs_no_size": font_runs_no_size,
    }
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"file: {path}")
        print(f"slides: {slide_count}; aspect_ratio: {aspect_ratio:.4f}")
        print(f"images: {images}; unique_image_shas: {len(image_shas)}; "
              f"min_image_long_side: {min_image_long_side}")
        print(f"image_area_mean: {image_area_mean:.4f}; hero_pages: {hero_pages}; "
              f"image_area_per_slide: {[round(v, 4) for v in image_areas]}")
        if white_mean is None and not args.preview_dir and not args.require_preview:
            print("white_fraction: skipped (no --preview-dir)")
        else:
            mean_text = f"{white_mean:.4f}" if white_mean is not None else "unavailable"
            print(f"white_fraction_mean: {mean_text}; white_fraction_per_slide: "
                  f"{[round(v, 4) for v in white_per_slide]}")
        print(f"big_fills_total: {big_fills_total}; big_fill_area_cm2_sum: {big_fill_area:.2f}; "
              f"big_fills_per_slide: {big_fills_per_slide}")
        print(f"small_fills_total: {small_fills_total}; small_fills_raw: {small_fills_raw}; "
              f"chart_micro_marks: {chart_micro_marks}")
        print(f"min_font_pt: {min_font_pt}; explicit_font_runs: {len(font_sizes)}; "
              f"runs_without_explicit_size: {font_runs_no_size}")
        print(f"text_overlap_pairs: {sum(overlap_per_slide)} (informational)")
        print("VERDICT:", "PASS" if not problems else "FAIL")
        for problem in problems:
            print(" -", problem)
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
