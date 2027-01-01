r"""Reusable 绿土杯 white-background academic deck layout toolkit.

The style baseline comes from measurements of 绿土杯 v4 versus a pale card-wall
layout: white pixel mean 85.1% vs 67%; mean picture area 35% vs 26%; big solid
fill area 580 cm² vs 966 cm²; small fills 26 vs 131. ``check_style.py`` enforces
this baseline quantitatively. The reference deck is
``<REF_DECK_DIR>\绿土杯-单木枝叶分离-学术汇报-v4.pptx``.
科研风 palette anchors are documented in ``references/design-system.md``.

The module contains no project assets or content and has no import-time side
effects. Use ``python deck_template.py --demo OUT.pptx`` for a two-slide smoke
test; the demo is deliberately neutral and makes no data or point-cloud claims.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Cm, Pt

CANVAS_W = 33.87
CANVAS_H = 19.05
MARGIN = 3.39      # v3: 10% side margin (12-col grid gx(i)=3.39+2.2825*i)
TITLE_TOP = 1.91   # v3: title band 1.91-3.60
TITLE_SIZE = 30    # v3: 28-32pt black title
TOTAL_DEFAULT = 10

WHITE = "FFFFFF"
NAVY = "1F3A5F"
BLUE = "2E7DB8"
LIGHT_BLUE = "CFE0F0"
PALE = "E8EEF5"
PALE2 = "F2F5F8"
ORANGE = "EE9F55"
ORANGE_DARK = "E8853A"
RED = "C0392B"
TEAL = "3B9A83"
TEXT = "1A1A1A"
TITLE_INK = "000000"   # v3: titles are black (black-typography rule, 2027-01-01)
MUTED = "666666"       # v3: neutral grey (must keep RGB saturation <= 24)
LINE = "D5DEE8"
CN = "Microsoft YaHei"
NUM = "Times New Roman"


def rgb(h):
    """Convert a six-digit hexadecimal color string to ``RGBColor``."""
    return RGBColor.from_string(h)


def set_font(run, font=CN, size=18.0, bold=False, color=TEXT, italic=False):
    """Style a run and explicitly set Latin, East Asian, and complex-script fonts."""
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = rgb(color)
    run_properties = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        element = run_properties.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            run_properties.append(element)
        element.set("typeface", font)
    return run


def new_deck(width_cm=CANVAS_W, height_cm=CANVAS_H):
    """Create a presentation with the requested canvas and return it plus blank layout."""
    prs = Presentation()
    prs.slide_width = Cm(width_cm)
    prs.slide_height = Cm(height_cm)
    return prs, prs.slide_layouts[6]


def add_bg(slide, color=WHITE):
    """Paint the slide background a solid color, white by default."""
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = rgb(color)


def add_text(slide, x, y, w, h, text, font=CN, size=18.0, bold=False, color=TEXT,
             align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line_spacing=1.12,
             space_after=4, margin=0.04, italic=False, name=None):
    """Add a consistently styled, word-wrapped text box; newlines make paragraphs."""
    box = slide.shapes.add_textbox(Cm(x), Cm(y), Cm(w), Cm(h))
    if name:
        box.name = name
    text_frame = box.text_frame
    text_frame.clear()
    text_frame.word_wrap = True
    text_frame.margin_left = Cm(margin)
    text_frame.margin_right = Cm(margin)
    text_frame.margin_top = Cm(margin)
    text_frame.margin_bottom = Cm(margin)
    text_frame.vertical_anchor = valign
    for index, line in enumerate(str(text).split("\n")):
        paragraph = text_frame.paragraphs[0] if index == 0 else text_frame.add_paragraph()
        paragraph.alignment = align
        paragraph.line_spacing = line_spacing
        paragraph.space_after = Pt(space_after)
        run = paragraph.add_run()
        run.text = line
        set_font(run, font, size, bold, color, italic)
    return box


def add_rect(slide, x, y, w, h, fill=None, line=None, line_w=0.75,
             shape=MSO_SHAPE.RECTANGLE, name=None):
    """Add a flat vector shape with optional fill/outline and no default effects."""
    item = slide.shapes.add_shape(shape, Cm(x), Cm(y), Cm(w), Cm(h))
    if name:
        item.name = name
    if fill is None:
        item.fill.background()
    else:
        item.fill.solid()
        item.fill.fore_color.rgb = rgb(fill)
    if line is None:
        item.line.fill.background()
    else:
        item.line.color.rgb = rgb(line)
        item.line.width = Pt(line_w)
    shape_properties = item._element.spPr
    effects = shape_properties.find(qn("a:effectLst"))
    if effects is None:
        shape_properties.append(OxmlElement("a:effectLst"))
    else:
        for child in list(effects):
            effects.remove(child)
    return item


def add_line(slide, x1, y1, x2, y2, color=LINE, width=0.75):
    """Add a straight connector between two centimetre coordinates."""
    connector = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT, Cm(x1), Cm(y1), Cm(x2), Cm(y2))
    connector.line.color.rgb = rgb(color)
    connector.line.width = Pt(width)
    return connector


def image_size(path):
    """Return an image's native ``(width, height)`` in pixels."""
    with Image.open(path) as image:
        return image.size


def img_ratio(path):
    """Return an image's native width-to-height aspect ratio."""
    width, height = image_size(path)
    return width / height


def add_picture(slide, path, x, y, w=None, h=None, alt=""):
    """Insert an image at centimetre coordinates, optionally sized, with alt text."""
    options = {}
    if w is not None:
        options["width"] = Cm(w)
    if h is not None:
        options["height"] = Cm(h)
    picture = slide.shapes.add_picture(str(Path(path)), Cm(x), Cm(y), **options)
    if alt:
        picture._element.nvPicPr.cNvPr.set("descr", alt)
    return picture


def add_picture_contain(slide, path, x, y, box_w, box_h, alt="",
                        align="center", valign="middle"):
    """Fit an image inside a box without distortion and align it within that box."""
    ratio = img_ratio(path)
    box_ratio = box_w / box_h
    if ratio >= box_ratio:
        width = box_w
        height = box_w / ratio
    else:
        height = box_h
        width = box_h * ratio
    horizontal = {"left": 0.0, "center": (box_w - width) / 2, "right": box_w - width}
    vertical = {"top": 0.0, "middle": (box_h - height) / 2, "bottom": box_h - height}
    if align not in horizontal:
        raise ValueError(f"unknown horizontal alignment: {align}")
    if valign not in vertical:
        raise ValueError(f"unknown vertical alignment: {valign}")
    return add_picture(slide, path, x + horizontal[align], y + vertical[valign],
                       w=width, h=height, alt=alt)


def add_notes(slide, text):
    """Replace the slide's speaker notes with the supplied text."""
    slide.notes_slide.notes_text_frame.text = text


def add_title(slide, idx, title):
    """Add the numbered light chip and a 36 pt BLACK assertion title (v3 rule)."""
    add_rect(slide, MARGIN, TITLE_TOP, 1.0, 1.0, fill=PALE, name="ChapterSquare")
    add_text(slide, MARGIN, TITLE_TOP, 1.0, 1.0, f"{idx:02d}", font=NUM, size=18,
             bold=True, color=TITLE_INK, align=PP_ALIGN.CENTER,
             valign=MSO_ANCHOR.MIDDLE, margin=0.0)
    return add_text(slide, MARGIN + 1.3, TITLE_TOP, 24.9, 1.65, title, font=CN,
                    size=TITLE_SIZE, bold=True, color=TITLE_INK,
                    valign=MSO_ANCHOR.MIDDLE, name="SlideTitle")


def add_page_number(slide, num, total=TOTAL_DEFAULT, size=10):
    """Add only a muted right-bottom ``NN / NN`` page number, with no footer text."""
    return add_text(slide, CANVAS_W - MARGIN - 4.17, 17.50, 4.17, 0.55,
                    f"{num:02d} / {total:02d}", font=NUM, size=size, color=MUTED,
                    align=PP_ALIGN.RIGHT, valign=MSO_ANCHOR.MIDDLE, margin=0.0)


def add_panel(slide, x, y, w, h, fill=PALE2, line=None, name=None):
    """Add a flat pale panel, optionally with a thin outline."""
    return add_rect(slide, x, y, w, h, fill=fill, line=line, name=name)


def add_bullet_sq(slide, x, y, color, size=0.28):
    """Add the small square bullet used by the reference layout."""
    return add_rect(slide, x, y, size, size, fill=color, name="BulletSquare")


def demo(out_path):
    """Build and save a neutral two-slide deck to smoke-test the layout helpers."""
    output = Path(out_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    prs, blank = new_deck()

    first = prs.slides.add_slide(blank)
    add_bg(first)
    add_text(first, MARGIN, TITLE_TOP, 20.0, 1.3, "Demo", size=TITLE_SIZE,
             bold=True, color=TITLE_INK, margin=0.0)
    add_text(first, MARGIN, 4.2, 24.0, 1.0,
             "Reusable white-background academic layout.", size=18, color=TEXT, margin=0.0)
    add_panel(first, MARGIN, 6.0, 12.0, 3.0, fill=PALE2, line=LINE, name="DemoPanel")
    add_text(first, MARGIN + 0.4, 6.5, 11.2, 1.8, "Flat panel\nExplicit fonts and margins",
             size=16, color=TEXT, margin=0.0)
    add_page_number(first, 1, total=2)
    add_notes(first, "Demo slide 1. Smoke test only; no data are represented.")

    second = prs.slides.add_slide(blank)
    add_bg(second)
    add_title(second, 1, "Layout smoke test")
    add_bullet_sq(second, MARGIN, 4.35, BLUE)
    add_text(second, MARGIN + 0.45, 4.10, 24.0, 1.0,
             "Title, text, panel, page number, and notes are callable helpers.",
             size=18, color=TEXT, margin=0.0)
    add_line(second, MARGIN, 5.55, MARGIN + 18.0, 5.55, color=LINE)
    add_page_number(second, 2, total=2)
    add_notes(second, "Demo slide 2. Smoke test only; no point cloud or results are claimed.")

    prs.save(str(output))
    return output


def main(argv=None):
    """CLI entry point for the opt-in demo deck."""
    parser = argparse.ArgumentParser(description="Build a neutral deck_template smoke test.")
    parser.add_argument("--demo", required=True, metavar="OUT.pptx", help="output PPTX path")
    args = parser.parse_args(argv)
    output = demo(args.demo)
    print("saved:", output)
    print("slides: 2")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
