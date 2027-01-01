# 混搭组合指南：布局 × 配色 × 图形语言（v3.4 · 理论驱动）

> 回答：「有些配色好、有些排版好、有些图表好——能不能拆开重组？不能随便组合，要讲道理。」
> 结论：**能，但不是 10! 排列**；三个维度各选 1 个（笛卡尔积）再被**设计学/色彩学硬规则**剪枝：
> **720 原始 → 607 合法 → 16 条精选**。规则不是拍脑袋：每条都对应可查的标准/文献（见 §1）。
> 机器可查：`scripts/combo_picker.py`（`--all / --curated / --random N --seed S / --check L P C`）。

## 0. 四条混合原则

1. **一套 deck 只用 1 个布局骨架（L）+ 1 套配色（P）+ 1 种图形语言（C）**，贯穿全册。
2. **骨架的带色/条色/竖条色 = 调色板主色 `primary`**——布局只决定几何，配色决定「带是什么颜色」。
   「S02 的排版 + P01 的配色」= S02 几何 + 深海军蓝带/条。
3. **配色不跨 P 拼色**；每页颜色 ≤3 个（主 + 强调 + 中性），对应 NN/g「Limit your palette to three colors」。
4. **对比度是硬门槛**：大字 ≥3:1、小字 ≥4.5:1（WCAG 2.2 AA）——不达标的组合一律非法，不是「建议」。

---

## 1. 理论依据（每条规则 → 出处 → 落到哪）

| # | 原则 | 关键数字/原话 | 来源（已抓取） | 落到本系统哪条规则 |
|---|---|---|---|---|
| T1 | WCAG 对比度（AA） | 「contrast ratio of at least **4.5:1**」（正文）；「Large-scale text… at least **3:1**」；「4.499:1 would not meet the 4.5:1 threshold」 | W3C WAI, SC 1.4.3 — https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html | `combo_picker.contrast()` + 全部 8 个 `*_ok` 属性 |
| T2 | 相对亮度 / 对比度公式 | 「(L1 + 0.05) / (L2 + 0.05)」；L = 0.2126·R + 0.7152·G + 0.0722·B；sRGB 线性化（≤0.04045 ? /12.92 : ((x+0.055)/1.055)^2.4）；比值域 1–21 | 同上 + https://www.w3.org/TR/WCAG22/ | `rel_luminance()` / `contrast()` 逐字实现 |
| T3 | 大文字定义 & 字号比 | 「large-scale text … at least **18 point or 14 point bold**」；14pt/18pt ≈ 1.2/1.5 em = **120%–150%** of default body text | 同上 | 标题 30pt / 正文 18–20pt（≥1.5×），归 3:1 大类 |
| T4 | 色相环和谐关系 | 同类 analogous =「next to each other… low color contrast」；互补 complementary =「opposite… high contrast」；分裂互补 split-complementary =「a color combined with others from either side of its complementary colour」；三色三角 triadic =「three equidistant colors (**120 degrees apart**)」 | NN/g "Using Color to Enhance Your Design" — https://www.nngroup.com/articles/color-enhance-design/ | `harmony_zone()`：同类 ≤30°、分裂互补 90–150°、互补 150–210°、30–90° = clash 拒绝（角度范围由色环几何推出，Itten/Munsell 原典未核实） |
| T5 | 60-30-10 配色比例 | 「colors should be used in **60%, 30%, and 10%** of your design area… Reserve the accent color for what you want to stand out the most」 | 同上 | 白底 60% + 主色 30% + 强调 ≤10%；强条块只允许出现在骨架色带 |
| T6 | 强调色只占 ~10% | 「10% towards an accent color」；强调色留给 primary call to action | 同上 | 红字 ≤12% 字数（项目自定的**文字级**代理指标，非原文阈值）+ 每页高饱和焦点 ≤1 |
| T7 | 调色板限 3 色 | 「Limit your palette to three colors. A small number of colors reinforces visual hierarchy and contrast」；「the more colors you introduce, the harder it can be to balance and enforce visual hierarchy」 | 同上 | 一页 = 主色 + 强调色 + 中性灰白（图表数据色另按 design-system §8） |
| T8 | 色盲安全 / Color Universal Design | 「One in twelve Caucasian (8%), one in 20 Asian (5%)… males」红绿色盲；原则含「Choose color schemes that can be easily identified by people with all types of color vision」+ 冗余编码 | Okabe & Ito CUD — https://jfly.uni-koeln.de/color/ | 数据图禁 rainbow/红绿对立；高饱和焦点只 1 个（冗余编码：位置/形状/文字） |
| T9 | rainbow / 红绿图谱误用 | 「rainbow-like and red–green colour maps」误导读数；jet/rainbow「visual error can be >**7%** of the displayed data variation」；全球 0.5% 女性 / 8% 男性有色觉障碍 | Crameri, Shephard & Heron 2020, *Nature Communications* 11:5444 — https://www.nature.com/articles/s41467-020-19160-7 | `chart-choice.md` 禁 rainbow/jet、禁红绿对立；C 语言只用单色相渐变或定性调色板 |
| T10 | 网格系统（瑞士国际主义） | 「a grid system helps you align screen elements based on sequenced columns and rows…」；引 Josef Müller-Brockmann（International Typographic Style 先驱）：「One must learn how to use the grid; it is an art that requires practice.」 | IxDF Grid Systems — https://ixdf.org/literature/topics/grid-systems | `layout-research.md` 12 列栅格、三种版式、固定图位 |
| T11 | 格式塔分组 | 邻近 Proximity：「We group closer-together elements, separating them from those farther apart.」；共同区域 Common Region：「We perceive elements that are in the same closed region as one group.」 | IxDF Gestalt — https://www.interaction-design.org/literature/topics/gestalt-principles | 块间距 ≥0.5cm、同语义同色、面板区域（S08 灰面板）、标题贴近其内容 |
| T12 | 图表调色板纪律（设计系统） | 定性调色板「applied in sequence strictly as described below… curated to maximize contrast between neighboring colors」（Carbon 分类色序列 14 槽）；「Never use a gradient in place of a sequential palette」；多个渐变常不可访问 | IBM Carbon data-viz colour palettes — https://carbondesignsystem.com/data-visualization/color-palettes/ | `chart-choice.md` 类别色按固定顺序取用；禁装饰性渐变（S10 封面渐变属版式不属数据色） |
| T13 | 地图/定性色板上限 | ColorBrewer 提供 sequential / diverging / categorical 色板（Crameri Box 2 引 Cynthia Brewer） | https://colorbrewer2.org/ | 类别色 ≤8–12 上限**未核实**（见 §1.1） |

### 1.1 未能核实（如实标注，不引用为事实）
- Itten / Munsell 原典里的「同类 ≈30°、分裂互补 ≈150°/210°」精确角度范围（本次只核实了 NN/g 的关系定义 + 三色三角 120°；角度范围是色环几何推导）。
- ColorBrewer 定性色板的**具体类别上限**（网站是 JS 应用，抓取文本无数字）。
- Okabe–Ito 的 8 个 hex 值（CUD 页面抓到了，色值表未提取；**不要硬编码**，用前重查）。
- Mayer 多媒体学习原则（coherence / signaling / spatial contiguity）的 URL —— 本次抓取 404，**未核实**。
- 幻灯片「标题:正文字号比」的教科书数值 —— 只核实 WCAG 的 120%–150% 相对正文比例。

---

## 2. 三轴拆解（来自 10 套 ICML 2024 oral slides）

- **L 布局骨架**：`style-gallery.md` 的 **S01–S10**（几何/标题位/色带位）。
- **P 配色调色板**：从 10 套 PDF 采样（`palette_extract.py`，40 dpi × 6 页，去掉白/黑/近灰，取主导彩色）后归并 **9 套**
  （35474 与 35528 同为红黑系 → P06；35505 为无色 → P08）。
- **C 图形语言**：图表/示意图「怎么画」→ **8 种**（C1–C8）。

### 2.1 布局 L（10）
| ID | 名称 | 源 | 骨架是否用「色底 + 文字」 |
|---|---|---|---|
| S01 | 深蓝顶栏带 | 35550 | 顶部带白字大标题 → 需 `band_title_ok` |
| S02 | 左侧竖导航条 | 35571 | 左侧竖条白字小字 → 需 `strip_small_ok` |
| S03 | 极简白底 | 35505 | 无 |
| S04 | 红黑双色 | 35474 | 强调色大标题在白底 → 需 `accent_title_ok` |
| S05 | 纯白居中公式 | 35528 | 强调色关键词在白底 → 需 `accent_body_ok` |
| S06 | 底部深色页码条 | 35535 | 底部条白字小字 → 需 `strip_small_ok` |
| S07 | 靛紫色带页眉 | 35549 | 顶部带 + 底部条 → 需 `band_title_ok` + `strip_small_ok` |
| S08 | 深海军蓝页眉+灰面板 | 35504 | 同上 + 浅面板黑字 `panel_ink_ok` |
| S09 | 黑白细页眉 | 35532 | 无 |
| S10 | 渐变封面+白底内页 | 35574 | 封面大字：白或 #111 取高对比者 → 需 `cover_ink_ok` |

### 2.2 配色 P（9）与实测色彩学指标
> 指标由 `combo_picker.py` 现场计算（WCAG 2.2 公式）：`white-on-primary` = 白字/主色底；`accent-on-white` = 强调色字/白底；`ink-on-panel` = #111/面板底；`hue diff` = 主色与强调色的色相差。

| ID | 名称 | primary | white-on-primary | accent-on-white | ink-on-panel | hue diff | 色相区间 |
|---|---|---|---|---|---|---|---|
| P01 | 深海蓝·冰蓝 | #16233F | 15.60 | 4.98 | 16.03 | 132° | 分裂互补 |
| P02 | 炭藏青·天蓝 | #1F2F3D | 13.71 | 4.17 | 17.26 | 8° | 同类 |
| P03 | 宝蓝·橙 | #1F5C8B | 7.09 | 2.64 | 17.72 | 180° | 互补 |
| P04 | 靛紫·亮蓝·红 | #3D3DB8 | 8.21 | 4.62 | 16.41 | 112° | 分裂互补 |
| P05 | 石板青·点红 | #2C3E50 | 10.98 | 5.44 | 15.43 | 156° | 互补 |
| P06 | 红黑 | #E4002B | 4.85 | 4.85 | 17.63 | 0° | 同类 |
| P07 | 单色黑白灰 | #111111 | 18.88 | 18.88 | 16.87 | 0° | 中性 |
| P08 | 无色·图给色 | #000000 | 21.00 | 5.02 | 17.32 | 0° | 中性 |
| P09 | 橙粉紫渐变·桃 | #F0824A | **2.63** | **2.69** | 16.03 | 5° | 同类 |

- 全表其余字段（secondary / panel / accent hex）：P01 `#546C84 / #E8EDF2 / #E1001A`；P02 `#2384B4 / #F2F5F8 / #2384B4`；
  P03 `#A8C4DC / #F5F8FB / #E8873A`；P04 `#B3B4E4 / #EEEEFA / #E8112D`；P05 `#7FB7B7 / #DDEBEB / #C0392B`；
  P06 `#666666 / #F7F7F7 / #E4002B`；P07 `#666666 / #F2F2F2 / #111111`；P08 `#666666 / #F5F5F5 / #D62728`；
  P09 `#9FB4E8 / #FCE9DC / #E8843C`。
- **P09 是浅主色**（白字对比度 2.63 < 3:1）→ 不能做「白字色带」；只能用于纯白骨架（S03/S09）或渐变封面（S10，改用 #111 深字，对比度 7.18）。
- **全 9 套主色×强调色色相差都落在允许区**（0°/5°/8°/112°/132°/156°/180°），没有一套落在 30–90° 冲突带。

### 2.3 图形语言 C（8）
| ID | 名称 | 说明 | 源 | 硬需求 |
|---|---|---|---|---|
| C1 | 手绘细线盒图 | 黑描边白盒 + 手绘感箭头 + 热力图 | 35505 | — |
| C2 | 反白流程图 | 深色面板 + 白圈白箭头（θ→x） | 35550 | `dark_panel_ok`：白线/深面板 ≥4.5 |
| C3 | matplotlib 细线 + 虚线括号 | 细线数据图 + 虚线椭圆/括号注释 | 35571 | — |
| C4 | LaTeX 公式 + 红字强调 | 居中公式 + 红色粗体关键词 | 35528/35549 | `accent_body_ok` + `accent_warm` |
| C5 | 扁平矢量 + 点线 | Venn/几何矢量 + 点线轮廓标注 | 35535 | — |
| C6 | 灰块箭头 + 曲线瓶颈 | 灰色块箭头 + 手绘感曲线/瓶颈 | 35532 | — |
| C7 | 三线表 + 浅底面板 | booktabs 三线表 + 浅蓝 Notation 面板 | 35504 | `panel_ink_ok`：#111/面板 ≥4.5 |
| C8 | 编号文字块 | 编号段落 + 下划线/红字强调，无图 | 35574/35474 | — |

---

## 3. 硬规则（理论驱动）与排除结果

| 规则 | 判定 | 依据 | 被排除的 P |
|---|---|---|---|
| S01 色带白字大标题 | white/primary ≥ **3:1** | T1 + T3（大字 3:1） | P09（2.63） |
| S02 / S06 条带白字小字 | white/primary ≥ **4.5:1** | T1（正文 4.5:1） | P09（2.63） |
| S07 / S08 色带 + 底条 | 同时满足 3:1 与 4.5:1 | T1 | P09（2.63） |
| S04 强调色大标题 | accent/white ≥ **3:1** | T1 + T3 | P03（2.64）、P09（2.69） |
| S05 强调色关键词（正文字号） | accent/white ≥ **4.5:1** | T1 | P02（4.17）、P03、P09 |
| S10 渐变封面大字 | max(白, #111) / primary ≥ 3:1 | T1 + T3 | 无（P09 用 #111 深字 7.18 过） |
| C2 反白流程图 | white/primary ≥ **4.5:1** | T1 | P09（2.63） |
| C4 LaTeX 红字 | accent/white ≥ 4.5 **且** 暖色（色相 ≥330° 或 ≤45°） | T1 + T4 | P02 蓝、P03 橙对比不足、P07 黑、P09 橙（全排除）→ 只剩 P01/P04/P05/P06/P08 |
| C7 浅底面板黑字 | #111/panel ≥ 4.5:1 | T1 | 无（全部 ≥15.4） |
| 色相冲突带 | 主色×强调色色相差 ∈ (30°, 90°) → 拒绝 | T4 | 无（9 套全部落在允许区） |
| 每页 ≤3 色 / 强调 ≤10% | 由 `check_layout.py` 的红字 ≤12% 字数和单焦点规则兜底 | T5/T6/T7 | 由门禁执行，不进组合枚举 |

**计数**：`10 L × 9 P × 8 C = 720`（笛卡尔积）→ **合法 607**。
- 按布局：S01/S02/S06/S07/S08 = 61；S03/S09/S10 = 67；S04 = 54；S05 = 47。
- 按图表：C1/C3/C5/C6/C7/C8 = 80；C2 = 77；C4 = 50。
- 按配色：P01/P04/P05/P06/P08 = 80；P07 = 70；P02 = 63；P03 = 56；P09 = 18。
验证：`python -X utf8 scripts/combo_picker.py --all`（会打印 607 与逐项计数）。

---

## 4. 精选组合（16 条，`--curated` 可直接打印）

| # | 名称 | L | P | C | 场景 | 为什么好 |
|---|---|---|---|---|---|---|
| 1 | 冰蓝答辩 | S02 | P01 | C7 | 长答辩/中期/毕业 30–45min | 左侧导航扛多章节；深海军蓝+冰蓝（白字对比 15.6，红字 4.98）；三线表扛信息密度 |
| 2 | 藏青开场 | S01 | P02 | C2 | 会议 oral 开场/要冲击 | 深蓝顶栏白字（13.7）；反白流程图在深色面板上对比 13.7 |
| 3 | 素白组会 | S03 | P08 | C1 | 组会/精读/默认 | 纯白极简、色只给图；手绘细线盒图适合讲方法流程 |
| 4 | 红黑观点 | S04 | P06 | C8 | 立场/Position | 红黑锤式排版（红字 4.85）+ 编号文字块，无图最有力量 |
| 5 | 公式理论 | S05 | P06 | C4 | 理论/公式推导 | 居中公式 + 红字关键词（4.85）是原生语言 |
| 6 | 靛紫 oral | S07 | P04 | C3 | 正式会议 oral（Beamer 感） | 靛紫色带（8.2）+ 双层底条；细线图+虚线括号像实验图注 |
| 7 | 海军蓝 seminar | S08 | P01 | C7 | 高密度 seminar | 深海军蓝页眉带（15.6）+ 灰面板；三线表与 Notation 面板原生配套 |
| 8 | 黑白数学 | S09 | P07 | C6 | 数学味/论文直出 | running header + 单色；灰块箭头/曲线瓶颈 |
| 9 | 渐变路演 | S10 | P09 | C8 | 对外路演/竞赛/项目 | 渐变封面撑场（封面改 #111 深字过 3:1）；内页白底+浅桃框 |
| 10 | 青灰 seminar | S06 | P05 | C5 | 常规 seminar/读书报告 | 底部深色页码条；石板青+点红（5.44）；扁平矢量（Venn） |
| 11 | 宝蓝长报告 | S02 | P03 | C3 | 长报告（要暖色点缀） | 左侧竖条导航；宝蓝+橙强调（色相 180° 互补）；细线图 |
| 12 | 冰蓝极简 | S03 | P01 | C1 | 组会（要深蓝点缀） | 极简白底 + 深海军蓝点缀；手绘细线盒图 |
| 13 | 靛紫密度 | S08 | P04 | C7 | 高密度正式 oral（备选） | 深色页眉带 + 灰面板；靛紫/红强调（4.62）；三线表 |
| 14 | 黑白读书 | S06 | P07 | C5 | 读书报告（纯黑白版） | 底部深色条 + 单色；扁平矢量图 |
| 15 | 海蓝开场 | S01 | P01 | C6 | 会议 oral 开场（备选） | 深蓝顶栏 + 冰蓝；灰块箭头/曲线 |
| 16 | 宝蓝路演 | S10 | P03 | C8 | 对外路演（更正式） | 渐变封面按 S10 几何，主色改宝蓝 |

---

## 5. 怎么用（选组合的步骤）

1. 按 `style-gallery.md §0` 场景表锁定 **L（布局）**（本任务：综合实习答辩 → S02，备选 S03/S06）。
2. 按需要的「图表气质」选 **C**（方法流程图→C1/C2/C6；实验数据图→C3；公式→C4；表/面板→C7；无图→C8）。
3. 选 **P**（配色）：先被 §3 硬规则过滤（`combo_picker.py --check L P C` 会打印对比度与色相差），再按场景气质挑。
4. 想探索：`python -X utf8 scripts/combo_picker.py --random 5 --seed 7`（同 seed 可复现）。
5. 写进 `PLAN.md`「风格选择」：`L=S0x P=P0x C=Cx + 一句依据 + 对比度数字（--check 输出）+ seed（如用随机）`。

---

## 6. 证据

- 采样：`<reference-lib>\05-Talk-Slides\icml-2024\*`（10 PDF）→ `palette_extract.json`（`<tmp-v18>\`）
- 版式/图表描述：`look_at` 复核 `icml_style_sheets\styles_1.png / styles_2.png`（2027-01-01）
- 理论检索：`design-theory-research.md`（unit `U-20270101-17`，librarian；含 14 条原则 + 未核实清单）
- 组合 mock 图：`<tmp-v18>\combo_sheets\sheet_curated_1_8.png`、`sheet_random_seed7.png`
- 机器可查：`scripts/combo_picker.py`、`scripts/tests/test_combo_picker.py`（对比度/色相/计数/文档一致性测试）
