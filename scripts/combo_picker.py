#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""combo_picker.py - 三层混搭选择器（布局 L × 配色 P × 图形语言 C）

v3.4: 加入设计学/色彩学依据的硬规则（WCAG 2.x 对比度 + 色相和谐带）。
  - WCAG 2.x: 大字(≥18pt 或 ≥14pt 粗体) 对比度 ≥3:1；正文小字 ≥4.5:1（AA）
  - 色相环: 主色与强调色的色相差须落在 同类(≤30°) / 分裂互补(90–150°) / 互补(150–210°)，避开 30–90° 冲突带
  - 60-30-10：大面积=白(60) + 主色(30) + 强调(≤10%；红字 ≤12% 字数由 check_layout 管)

用法:
  python combo_picker.py --all                 # 合法组合计数
  python combo_picker.py --curated            # 精选组合
  python combo_picker.py --random 6 --seed 7  # 按 seed 抽 6 个合法组合
  python combo_picker.py --check S02 P01 C7   # 检查组合并打印对比度依据
  python combo_picker.py --list                # 打印 L/P/C 全表
"""
from __future__ import annotations

import argparse
import colorsys
import random
import sys

# ---------------- 布局（= style-gallery.md 的 S01–S10，几何骨架） ----------------
LAYOUTS = {
    "S01": {"name": "深蓝顶栏带", "src": "35550"},
    "S02": {"name": "左侧竖导航条", "src": "35571"},
    "S03": {"name": "极简白底", "src": "35505"},
    "S04": {"name": "红黑双色", "src": "35474"},
    "S05": {"name": "纯白居中公式", "src": "35528"},
    "S06": {"name": "底部深色页码条", "src": "35535"},
    "S07": {"name": "靛紫色带页眉", "src": "35549"},
    "S08": {"name": "深海军蓝页眉+灰面板", "src": "35504"},
    "S09": {"name": "黑白细页眉", "src": "35532"},
    "S10": {"name": "渐变封面+白底内页", "src": "35574"},
}

# ---------------- 配色（P01–P09；hex 源自 10 套 PDF 像素采样 + 目测确认） ----------------
PALETTES = {
    "P01": {"name": "深海蓝·冰蓝", "src": "35504", "primary": "#16233F",
            "secondary": "#546C84", "panel": "#E8EDF2", "accent": "#E1001A"},
    "P02": {"name": "炭藏青·天蓝", "src": "35550", "primary": "#1F2F3D",
            "secondary": "#2384B4", "panel": "#F2F5F8", "accent": "#2384B4"},
    # P03 = 35571 (SparseTSF, ICML 2024 Oral) 实测色：竖条/横幅 #1F4E79，导航未激活 #9BACBC，
    # 浅橙面板 #FFCD8C，术语强调 #0097A7（另有 #76F2FF 浅青面板 / #00B050 #7030A0 #FEA83A #1F77B4 #FF0000 见 guide）
    "P03": {"name": "深蓝·青（35571 原版）", "src": "35571", "primary": "#1F4E79",
            "secondary": "#9BACBC", "panel": "#FFCD8C", "accent": "#0097A7"},
    "P04": {"name": "靛紫·亮蓝·红", "src": "35549", "primary": "#3D3DB8",
            "secondary": "#B3B4E4", "panel": "#EEEEFA", "accent": "#E8112D"},
    "P05": {"name": "石板青·点红", "src": "35535", "primary": "#2C3E50",
            "secondary": "#7FB7B7", "panel": "#DDEBEB", "accent": "#C0392B"},
    "P06": {"name": "红黑", "src": "35474/35528", "primary": "#E4002B",
            "secondary": "#666666", "panel": "#F7F7F7", "accent": "#E4002B"},
    "P07": {"name": "单色黑白灰", "src": "35532", "primary": "#111111",
            "secondary": "#666666", "panel": "#F2F2F2", "accent": "#111111"},
    "P08": {"name": "无色·图给色", "src": "35505", "primary": "#000000",
            "secondary": "#666666", "panel": "#F5F5F5", "accent": "#D62728"},
    "P09": {"name": "橙粉紫渐变·桃", "src": "35574", "primary": "#F0824A",
            "secondary": "#9FB4E8", "panel": "#FCE9DC", "accent": "#E8843C"},
}

# ---------------- 图形语言（C1–C8；图表/示意图「怎么画」） ----------------
CHARTS = {
    "C1": {"name": "手绘细线盒图", "src": "35505", "desc": "黑描边白盒 + 手绘感箭头 + 热力图"},
    "C2": {"name": "反白流程图", "src": "35550", "desc": "深色面板 + 白圈白箭头（θ→x）"},
    "C3": {"name": "matplotlib 细线 + 虚线括号", "src": "35571", "desc": "细线数据图 + 虚线椭圆/括号注释"},
    "C4": {"name": "LaTeX 公式 + 红字强调", "src": "35528/35549", "desc": "居中公式 + 红色粗体关键词"},
    "C5": {"name": "扁平矢量 + 点线", "src": "35535", "desc": "Venn/几何矢量 + 点线轮廓标注"},
    "C6": {"name": "灰块箭头 + 曲线瓶颈", "src": "35532", "desc": "灰色块箭头 + 手绘感曲线/瓶颈"},
    "C7": {"name": "三线表 + 浅底面板", "src": "35504", "desc": "booktabs 三线表 + 浅蓝 Notation 面板"},
    "C8": {"name": "编号文字块", "src": "35574/35474", "desc": "编号段落 + 下划线/红字强调，无图"},
}

# ================= 色彩学：WCAG 2.x 对比度 + 色相 =================

WHITE = "#FFFFFF"
INK = "#111111"
AA_BODY = 4.5     # WCAG 2.x AA 正文小字
AA_LARGE = 3.0    # WCAG 2.x AA 大字（≥18pt 或 ≥14pt 粗体）


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def rel_luminance(h: str) -> float:
    """WCAG 2.x relative luminance."""
    r, g, b = [c / 255.0 for c in hex_to_rgb(h)]

    def lin(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def contrast(a: str, b: str) -> float:
    """WCAG contrast ratio (1..21)."""
    la, lb = rel_luminance(a), rel_luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def hue_deg(h: str) -> float:
    r, g, b = [c / 255.0 for c in hex_to_rgb(h)]
    return colorsys.rgb_to_hls(r, g, b)[0] * 360.0


def sat(h: str) -> float:
    r, g, b = [c / 255.0 for c in hex_to_rgb(h)]
    return colorsys.rgb_to_hls(r, g, b)[2]


def hue_diff(a: str, b: str) -> float:
    d = abs(hue_deg(a) - hue_deg(b)) % 360.0
    return min(d, 360.0 - d)


def harmony_zone(a: str, b: str) -> str:
    """按色相环把 主色×强调色 归入：同类 / 分裂互补 / 互补 / 冲突。"""
    sa, sb = sat(a), sat(b)
    if sa < 0.15 or sb < 0.15:
        return "neutral"           # 无彩色（黑/灰）不与任何色相冲突
    d = hue_diff(a, b)
    if d <= 30 or d >= 330:
        return "analogous"
    if 90 <= d <= 150:
        return "split"
    if 150 <= d <= 210:
        return "complementary"
    return "clash"                 # 30°–90°：不上不下，避免


def _attrs(p: str) -> dict:
    v = PALETTES[p]
    prim, acc, panel = v["primary"], v["accent"], v["panel"]
    return {
        "band_title_ok": contrast(WHITE, prim) >= AA_LARGE,      # 大号白字标题在色带上
        "strip_small_ok": contrast(WHITE, prim) >= AA_BODY,       # 小号白字条（导航/页脚）
        "dark_panel_ok": contrast(WHITE, prim) >= AA_BODY,        # 反白面板白线
        "accent_title_ok": contrast(acc, WHITE) >= AA_LARGE,      # 强调色大号标题在白底
        "accent_body_ok": contrast(acc, WHITE) >= AA_BODY,        # 强调色小字在白底
        "accent_warm": (sat(acc) >= 0.2 and (hue_deg(acc) >= 330 or hue_deg(acc) <= 45)),
        "panel_ink_ok": contrast(INK, panel) >= AA_BODY,           # 浅面板上黑字
        "cover_ink_ok": max(contrast(WHITE, prim), contrast(INK, prim)) >= AA_LARGE,  # 渐变大标题
    }


# 布局硬需求：该骨架「有色底 + 文字」处必须满足的对比度（WCAG 2.x AA）
LAYOUT_NEEDS = {
    "S01": ["band_title_ok"],                 # 顶部深蓝带 + 白字大标题
    "S02": ["strip_small_ok"],                # 左侧竖条 + 白字小号章节名（12pt）
    "S04": ["accent_title_ok"],               # 强调色大标题在白底
    "S05": ["accent_body_ok"],                # 强调色关键词在白底（正文字号）
    "S06": ["strip_small_ok"],                # 底部深色条 + 白字页码
    "S07": ["band_title_ok", "strip_small_ok"],  # 顶部色带白字标题 + 底部条小字
    "S08": ["band_title_ok", "strip_small_ok"],
    "S10": ["cover_ink_ok"],                  # 渐变封面：白或黑取高对比者，大字 ≥3
}

# 图形语言硬需求
CHART_NEEDS = {
    "C2": ["dark_panel_ok"],                          # 反白流程图要深色面板
    "C4": ["accent_body_ok", "accent_warm"],         # 红字强调：强调色小字过 4.5 且是暖色
    "C7": ["panel_ink_ok"],                          # 浅底面板上黑字
}


def explain(layout: str, palette: str, chart: str) -> list[str]:
    """返回该组合失败的原因（空列表 = 合法）。"""
    if layout not in LAYOUTS or palette not in PALETTES or chart not in CHARTS:
        return ["unknown id"]
    a = _attrs(palette)
    v = PALETTES[palette]
    fails = []
    for need in LAYOUT_NEEDS.get(layout, []):
        if not a[need]:
            if need == "band_title_ok":
                fails.append("%s 色带白字大标题对比度 %.2f < %.1f" % (layout, contrast(WHITE, v["primary"]), AA_LARGE))
            elif need == "strip_small_ok":
                fails.append("%s 条带白字小字对比度 %.2f < %.1f" % (layout, contrast(WHITE, v["primary"]), AA_BODY))
            elif need == "accent_title_ok":
                fails.append("%s 强调色标题对比度 %.2f < %.1f" % (layout, contrast(v["accent"], WHITE), AA_LARGE))
            elif need == "accent_body_ok":
                fails.append("%s 强调色正文对比度 %.2f < %.1f" % (layout, contrast(v["accent"], WHITE), AA_BODY))
            elif need == "cover_ink_ok":
                fails.append("%s 封面大字对比度不足" % layout)
    for need in CHART_NEEDS.get(chart, []):
        if not a[need]:
            if need == "dark_panel_ok":
                fails.append("%s 反白面板白线对比度 %.2f < %.1f" % (chart, contrast(WHITE, v["primary"]), AA_BODY))
            elif need == "accent_body_ok":
                fails.append("%s 强调色小字对比度 %.2f < %.1f" % (chart, contrast(v["accent"], WHITE), AA_BODY))
            elif need == "accent_warm":
                fails.append("%s 需要暖色强调，当前 accent %s 不是暖色" % (chart, v["accent"]))
            elif need == "panel_ink_ok":
                fails.append("%s 浅面板上黑字对比度 %.2f < %.1f" % (chart, contrast(INK, v["panel"]), AA_BODY))
    z = harmony_zone(v["primary"], v["accent"])
    if z == "clash":
        fails.append("主色×强调色 色相差 %.0f° 落在 30–90° 冲突带" % hue_diff(v["primary"], v["accent"]))
    return fails


def valid(layout: str, palette: str, chart: str) -> bool:
    return not explain(layout, palette, chart)


def all_valid() -> list[tuple[str, str, str]]:
    return [(l, p, c) for l in LAYOUTS for p in PALETTES for c in CHARTS if valid(l, p, c)]


# ---------------- 精选组合（curated） ----------------
CURATED = [
    ("S02", "P01", "C7", "冰蓝答辩", "长答辩 / 中期 / 毕业（30–45 min）",
     "左侧导航支撑多章节；深海军蓝+冰蓝克制耐看；三线表+浅面板扛信息密度"),
    ("S01", "P02", "C2", "藏青开场", "会议 oral 开场 / 要视觉冲击",
     "深蓝顶栏 + 白字标题最抓眼；反白流程图在深色图带上直接成立"),
    ("S03", "P08", "C1", "素白组会", "组会 / 论文精读 / 默认安全",
     "纯白极简，颜色只给图；手绘细线盒图适合讲方法与流程"),
    ("S04", "P06", "C8", "红黑观点", "立场 / Position 报告",
     "红黑锤式排版 + 编号文字块，没有图时最有力"),
    ("S05", "P06", "C4", "公式理论", "理论 / 公式推导",
     "居中公式 + 红字关键词是这套骨架的原生语言"),
    ("S07", "P04", "C3", "靛紫 oral", "正式会议 oral（Beamer 传统感）",
     "靛紫色带页眉+双层底条；细线图+虚线括号贴近实验图注"),
    ("S08", "P01", "C7", "海军蓝 seminar", "高密度 seminar / 读者多的报告",
     "深海军蓝页眉带 + 灰面板；三线表与 Notation 面板原生配套"),
    ("S09", "P07", "C6", "黑白数学", "数学味报告 / 论文直出感",
     "running header + 单色；灰块箭头/曲线瓶颈是这套的默认示意图语言"),
    ("S10", "P09", "C8", "渐变路演", "对外路演 / 竞赛 / 项目汇报",
     "橙→粉→淡蓝渐变封面撑场（封面用深色字过对比度）；内页白底+浅桃框+编号文字"),
    ("S06", "P05", "C5", "青灰 seminar", "常规 seminar / 读书报告",
     "底部深色页码条稳；石板青+点红；扁平矢量图（Venn）是原样"),
    ("S02", "P03", "C3", "深蓝青长报告", "长报告（想要一点暖色点缀）",
     "左侧竖条给导航、宝蓝+橙做强调；细线图+括号注释"),
    ("S03", "P01", "C1", "冰蓝极简", "组会（想要一点深蓝点缀）",
     "极简白底 + 深海军蓝点缀；手绘细线盒图"),
    ("S08", "P04", "C7", "靛紫密度", "信息密度高的正式 oral（备选）",
     "深色页眉带 + 灰面板；靛紫/红强调；三线表"),
    ("S06", "P07", "C5", "黑白读书", "读书报告（纯黑白版）",
     "底部深色条 + 单色；扁平矢量图"),
    ("S01", "P01", "C6", "海蓝开场", "会议 oral 开场（备选）",
     "深蓝顶栏 + 冰蓝；灰块箭头/曲线"),
    ("S10", "P03", "C8", "深蓝青路演", "对外路演（备选，更正式一点）",
     "渐变封面按 S10 几何，但主色用宝蓝（把渐变改宝蓝系）"),
]


def _fmt(layout: str, palette: str, chart: str) -> str:
    L, P, C = LAYOUTS[layout], PALETTES[palette], CHARTS[chart]
    return "%s %s ｜ %s %s(%s) ｜ %s %s" % (
        layout, L["name"], palette, P["name"], P["primary"], chart, C["name"])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="L×P×C 混搭选择器（含 WCAG 对比度规则）")
    ap.add_argument("--all", action="store_true", help="打印合法组合计数")
    ap.add_argument("--curated", action="store_true", help="打印精选组合")
    ap.add_argument("--random", type=int, default=0, help="抽 N 个合法组合")
    ap.add_argument("--seed", type=int, default=0, help="随机种子")
    ap.add_argument("--check", nargs=3, metavar=("L", "P", "C"), help="检查一个组合")
    ap.add_argument("--list", action="store_true", help="打印全表")
    a = ap.parse_args(argv)

    if a.list:
        for k, v in LAYOUTS.items():
            print("L", k, v["name"], "源", v["src"])
        for k, v in PALETTES.items():
            print("P", k, v["name"], "primary", v["primary"], "accent", v["accent"], "源", v["src"])
        for k, v in CHARTS.items():
            print("C", k, v["name"], "-", v["desc"])
        return 0

    if a.all:
        allv = all_valid()
        print("layouts=%d palettes=%d charts=%d  笛卡尔积=%d  合法=%d" % (
            len(LAYOUTS), len(PALETTES), len(CHARTS),
            len(LAYOUTS) * len(PALETTES) * len(CHARTS), len(allv)))
        for c in CHARTS:
            print(" ", c, CHARTS[c]["name"], sum(1 for x in allv if x[2] == c))
        return 0

    if a.curated:
        for i, (l, p, c, name, scene, why) in enumerate(CURATED, 1):
            ok = "OK " if valid(l, p, c) else "BAD"
            print("%2d. [%s] %s  %s  [%s]  %s" % (i, ok, name, _fmt(l, p, c), scene, why))
        return 0

    if a.check:
        l, p, c = a.check
        fails = explain(l, p, c)
        v = PALETTES.get(p, {})
        if v:
            print("contrast: white-on-primary %.2f | accent-on-white %.2f | ink-on-panel %.2f | hue diff %.0f° (%s)" % (
                contrast(WHITE, v["primary"]), contrast(v["accent"], WHITE),
                contrast(INK, v["panel"]), hue_diff(v["primary"], v["accent"]),
                harmony_zone(v["primary"], v["accent"])))
            print("attrs:", {k: bool(x) for k, x in _attrs(p).items()})
        if fails:
            print("INVALID", l, p, c)
            for f in fails:
                print("  -", f)
            return 1
        print("VALID", l, p, c)
        return 0

    if a.random:
        allv = all_valid()
        rng = random.Random(a.seed)
        picked = rng.sample(allv, min(a.random, len(allv)))
        for l, p, c in picked:
            print(" ", _fmt(l, p, c))
        return 0

    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
