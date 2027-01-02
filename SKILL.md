---
name: academic-report-ppt
description: 科研学术智能体团队的科研汇报 PPT 固定工作流（v3）：白底克制学术风、黑色系字体、一页一观点（≤45 汉字、≤6 元素、无注释/无防御语）、高级图表（哑铃/raincloud/Sankey/bullet，禁默认条形/折线/饼/3D 统计图）、真实数据 3D 点云、12 列栅格排版与零遮挡硬门、机械+量化+跨家族交付门。触发词：科研汇报PPT、组会汇报、答辩PPT、学术汇报、竞赛汇报、项目汇报、课题汇报、成果汇报、图文并茂、3D点云可视化、图表汇报、学术slides、美化PPT、重做PPT、精简PPT文字、去掉AI味、把报告做成PPT、presentation deck、academic slides、research talk。
---

# 科研汇报 PPT v3（白底学术 · 黑色文字 · 高级图表 · 一页一观点 · 零遮挡）

**Commander's intent**：一页只讲一件事；标题即结论（黑体、单行）；用一张高级图表承担信息；页面上最多 1–2 句见解（**≤45 个汉字**，**无注释、无口径、无防御语**——细节全部进 speaker notes）。图表按数据任务选型（不是默认条形/折线/饼），颜色只给图表、文字一律黑色系。任何数字、图、3D 点云必须能回溯到原始文件或 JSON；不确定的事实宁可不放，也不编造。

## v3 新增的四层（2027-01-01，Hitchcock 定）

1. **图表要高级**：按任务选型（`references/chart-choice.md`）——去向→Sankey/alluvial；两指标对照→哑铃；小样本分布→raincloud/beeswarm；实测 vs 门槛→bullet；构成→Marimekko/waffle；排名→lollipop/bump。**禁**：默认条形/折线/饼图作主图；3D 柱/3D 饼；bar+error bar 单用；双 Y 轴；rainbow 色板。
2. **更简洁**：一页一观点；标题 ≤18 汉字；正文 ≤45 汉字（约 1–2 句）；元素 ≤6（标题 + 主图 + 1 句 + 数字 + 页码）；**不放「注：/来源：/口径：/仅供参考/不代表」这类注释或防御行**；图下只留 1 行图题（≤14 汉字）。自信：只给事实与结论，不解释、不找补。
3. **文字黑色系**：标题/正文/图题/子图号一律黑（`#000000`–`#333333`；辅助灰 `#666666`）；**禁止蓝/橙/彩色文字**。强调用粗体或浅底块；颜色只用于图表标记与线（顶刊色板）。
4. **排版到位、零遮挡**：12 列栅格（`references/layout-research.md`）；只用三种版式（大图页 / 左右分栏 / 大数字页）；图位全册固定；文本 ↔ 文本 / 文本 ↔ 图 / 线穿字 / 文字溢出框 → **一律 FAIL**（`scripts/check_layout.py`）。
5. **风格按场景选（v3.2）**：`references/style-gallery.md` **10 套风格 S01–S10**（来自 ICML 2024 oral 原 slides）：组会→S03 极简白底；长答辩→S02 左侧竖导航条；会议 oral→S07 靛紫色带页眉 / S01 深蓝顶栏带；理论→S05；立场→S04；对外路演→S10。选定写进 `PLAN.md`「风格选择」。
6. **三轴混搭（v3.6 · 理论驱动；P03=35571 实测色）**：布局 L(S01–S10) × 配色 P(P01–P09) × 图形语言 C(C1–C8) —— 不是 10! 排列，而是笛卡尔积再被**设计学硬规则**剪枝：**720 → 614 合法** → 16 条精选（`references/combination-guide.md`，含理论出处表）。硬规则 = WCAG 2.2 对比度（大字 ≥3:1、小字 ≥4.5:1；例：P09 橙 #F0824A 上白字 2.63 → 不得配白字色带骨架）+ 色相环（主×强调 色相差避开 30–90° 冲突带）+ NN/g 60-30-10 / 每页 ≤3 色。机器可查 `scripts/combo_picker.py`（`--check L P C` 打印对比度与色相差）。**原则**：全册只 1 个 L + 1 个 P + 1 个 C；骨架带色/竖条色 = 调色板 `primary`；不跨 P 拼色（红字 ≤12%、暗底白字只在带内）。

## Defaults

| 参数 | 默认 | 说明 |
|---|---|---|
| 页数 | 9–10 页，最多 10 页 | 超过先拆主线或删次要内容 |
| 比例 | 16:9 (33.87 × 19.05 cm) | 投影/组会通用 |
| 背景 | 纯白 `#FFFFFF` | 无渐变、无底纹、无阴影 |
| 文字色 | **黑色系**：标题 `#000000`；正文 `#111111`–`#333333`；辅助 `#666666` | 不许彩色文字（`check_layout --black-only`） |
| 图表色 | **默认 = CGVC 暖橙·蓝（`design-system.md §8`）**：焦点 `#D62728`；基线 `#1F77B4 #FF7F0E #2CA02C #9467BD #8C564B #E377C2 #BCBD22 #17BECF`；流程模块 fill `#FDEBD0 #CFE2F3 #D5E8D4 #F8CECC` + border `#E8A33D #2E7DB8 #2D9F2D #D52727`；一语义一色，禁 rainbow/jet | 颜色只在图表/线/块；每页高饱和焦点 ≤1 |
| 语义色 | 红 `#C0392B` 仅失败/外溢的极小面积；暖橙每页最多 1 处强调 | 不作文字色 |
| 字体 | 中文 `Microsoft YaHei`；数字/英文 `Times New Roman` | 标题 28–32pt 黑粗；正文 16–20pt；图题 16–18pt；最小显式字号 ≥9.5pt |
| 页面配额 | 标题 ≤18 汉字；正文 ≤45 汉字；文本块 ≤12（元素 ≤6） | `check_layout.py` 机检 |
| 禁注释/防御 | 「注：」「说明：」「来源：」「口径：」「备注：」「仅供参考」「不代表」「非官方」「不构成」等 | `check_layout --ban-notes` |
| 风格硬指标 | 白像素 ≥0.78；图片面积 ≥0.30；hero ≥5；大色块 ≤650cm² 且每页 ≤4；小色块 ≤60；图片不重复且长边 ≥1600 | `scripts/check_style.py`（绿土杯 v4 实测 0.851 / 0.35 / 6 / 580 / 4 / 26） |
| 布局硬门 | 零遮挡（文本-文本 / 文本-图 / 图-图 / 线穿字 / 文字溢出框 / 出画布） | `scripts/check_layout.py` |
| 视觉覆盖 | ≥7/10 页含真实数据图；≥3 页含真实 3D 点云 | 少于这个数说明还像文本报告 |
| 图片 | 真实数据渲染优先；图脚本自带数值断言 + meta | 每图有 1 行图题（≤14 汉字），不写长注 |
| 版式风格 | **10 选 1（S01–S10，`references/style-gallery.md` §0 场景表）；默认 S03 极简白底** | 一套 deck 只用一种风格；风格 token（色带/竖条/标题色）按 style-gallery |
| 页脚 | 只保留右下角「n / N」 | 无左下路径、无免责条 |
| 说话备注 | 每页 1 段 speaker notes | 口径、抽样、参数、局限、来源全部放这里 |

## Step 1: 运行时检测（先探测再动手）

- 环境：`python -c "import pptx, PIL, numpy, matplotlib; print('ok')"`；点云数据再查 `laspy` / `open3d`。
- 渲染校验：`officecli --version`；可用则 `validate`、`view issues`、`view screenshot`；否则 python-pptx 统计 + 截图。
- 数据探测：`out/`、`diagnostics.json`、`accuracy_assessment.json`、`points.npz`、LAZ/LAS……列出可回溯数字。
- 源数据不足 3D 时只用真实 2D 图；**不造 3D**。
- 输出：一句运行时判断写进 `PLAN.md`。

## Step 2: 事实台账 + 10 页以内故事板（每页 1 观点 + 1 张图）

1. 读 `STATE.md` / `REPORT.md` / 指标 JSON / `diagnostics.json` / 已有图 → 建事实台账（值 / 指标名 / 模型 / 划分 / 来源文件）。
2. `PLAN.md` 必含六节：**完成判据 / 事实清单 / 叙事结构 / 视觉资产 / 验收 / 风格基准**；另加 **图表选型表**（每页：数据任务 → 图型（chart-choice §1）→ 数据来源 → 为何不用 bar/pie）与 **版式表**（每页：大图页 / 左右分栏 / 大数字页）。
3. 故事线：封面 → 问题 → 方法 → 主结果 → 关键图（消融/构成/分布）→ 误差/失败案例 → 改进 → 下一步 → 结论。
4. 每页一句话提纲（=标题）；没有图的页 ≤2 页。
5. 所有数字由 JSON/脚本产出，不手写。

**Exit gate**：每个上屏数字都能指到源文件；每页都有「任务→图型」的选择记录。

## Step 3: 语言：简洁、自信、只阐释

先加载团队语言 skill（若可用）：`de-ai-writer`、`write-dachuang-proposals`、`dachuang-application`。核心（`references/copy-style.md`）：

- 一页只一句观点（标题）；正文最多 1–2 句；**能不放的字都不放**。
- 删：开场预告、客服腔、免责堆叠、翻案腔、假洞察、三项排比、每段收口。
- 删 AI 口吻：`一句话说清楚`、`边界先说清：哪些能说，哪些还不能说`、`三句话带走`、`净效果……不是免费午餐`。
- 删防御：`能说/不能说`、`不是官方成绩`、`不主张新颖性`、`仅供参考`、`不代表`；口径写一次客观标签（如 `30 株训练集 grouped-OOF`）或进 notes。
- **不放注释行**：`注：…`、`说明：…`、`来源：…`、`口径：…`、`备注：…`——全部进 speaker notes 或删。
- 短句；少用冒号/破折号；删空词（赋能/闭环/全链条/多维/智能化/构建/融合）。
- 少解释多给数：`FP 9,914 → 7,904（−2,010）；FN 4,873 → 4,968（+95）`。

**Exit gate**：`check_layout --ban-notes` + `check_deck` 的 banned 全过；每页 body ≤45 汉字。

## Step 4: 图表与 3D（按任务选型）

- 先读 `references/chart-choice.md`：**任务 → 图型**（Sankey / dumbbell / raincloud / bullet / slope / Marimekko / waffle / lollipop / bump / connected scatter / hexbin / ridge）。
- 3D 只来自真实三维数据（点云 / 误差体，见 `references/3d-charts-recipes.md`）；**不画 3D 柱/3D 饼**。
- 点云主视觉：白底、高对比、单一主体、四周 25–30% 白边；墙面点浅灰减密，实例 4–6 低饱和分明色。
- 图表规范：轴标签 + 单位；直接标注值；阈值线/均值线；一个强调色；同口径才对比。
- 图内文字 14pt 起（显示缩放后 ≥12pt）；图内文字 #333333；meta 记录 `text_pt_min`、`style`、`key_numbers`。
- **图题 = 1 行结论**（≤14 汉字，16–18pt 黑粗，图正下方居中）；**不写第二行图注**；口径进 notes。
- 详细配方：`references/design-system.md`、`references/chart-choice.md`、`references/3d-charts-recipes.md`。

**Exit gate**：≥7 页真实数据图、≥3 页真实 3D；每张图「能一眼读出结论」；无饼图/3D 统计图/双轴/rainbow。

## Step 5: 排版（12 列栅格 + 三种版式）

- 先按 `references/style-gallery.md §0` 选定风格（S01–S10；PLAN.md 写「风格选择」：编号 + 场景 + 依据），再按该风格的 token（色带/竖条/标题色/字号）排版；要**混搭**（换配色 / 换图形语言）时按 `references/combination-guide.md` 三轴选（L×P×C：布局 × 配色 × 图形语言），骨架带色 = 调色板 primary；白字/红字例外用 `check_layout.py --allow-white-text --accent-text D62728`。
- 读 `references/layout-research.md`：几何（左右 3.39、上 1.91、标题带 1.91–3.60、主内容 3.80–16.90、页码右下 17.50）；12 列栅格 `gx(i)=3.39+2.2825·i`，列宽 1.9825，沟 0.30。
- **只用三种版式**：① 大图页（图整宽 27.09×9–11 + 1 句）；② 左右分栏（图 6–7 列 + 要点 3–4 列，间距 ≥0.8 cm，中心对齐）；③ 大数字页/封面。
- 一页 ≤6 元素；不叠第四层（不要底栏脚注/进度条/多卡片）。
- 文本框高度 ≥ 文字实际高度 +10–15%（防溢出）；块间距 ≥0.5 cm；**bbox 不许相交**。
- 模板：`scripts/deck_template.py`（`new_deck / add_text / add_title / add_page_number / add_picture_contain / add_rect / add_line / add_notes`）。

**Exit gate**：`check_layout.py` PASS（重叠 0、黑字、无注、字数/块数达标）。

## Step 6: 生成 PPTX（新版本，不覆盖）

- python-pptx + `scripts/deck_template.py`；输出独立版本文件（如 `...-v9.pptx`），不覆盖旧版。
- 所有图片写 alt text；每页写 speaker notes（口径、抽样、参数、局限、来源、口径说明全进 notes）。
- 逐页截图 `preview/slideN.png`；**交付物就是过门禁的那一个路径**。

## Step 7: 交付门（必须全过）

1. 机械：`check_deck.py <deck.pptx>`；`check_style.py <deck.pptx> --preview-dir preview --require-preview`；**`check_layout.py <deck.pptx>`**；`officecli validate`；`officecli view issues` 为 0。
2. 视觉：逐页 `look_at` 预览（对照参考 deck 并排）：一眼结论 / 单焦点 / 白底留白 / 无遮挡 / 点云高对比。
3. 文案：AI 口吻、防御、注释行扫 0；与事实台账逐项核对。
4. 独立复核：跨家族 reviewer（证据包 + budget 12 + ≤3 问 + 异步/10 分钟上限）。
5. 导出预览 PDF（截图合成注明）；`officecli save`；路径写回输出模板。

**Exit gate**：所有门实际输出贴进交付说明；未改动封存包/相邻任务线。

## Output template

1. 产物路径：PPTX / 预览 PDF / 截图目录 / 资产目录 / 脚本
2. 页数与结构：N 页 + 每页标题（结论句）+ 每页图型
3. 视觉资产：3D / 高级图型清单 + 来源 + 断言说明
4. 文案变更：删掉了哪些注释/防御/解释
5. 验证输出：check_deck / check_style / check_layout / officecli / 截图复核 / reviewer verdict
6. 边界：未改动文件与已知未覆盖项

## 复刻参考 PPT（抓重点 · 取精华 · 抓大放小）

复刻任何一份参考 PPT 时，**先读 `references/replicate-checklist.md`**（Hitchcock 2027-01-02 定），
必抓 6 条：① 所有图都要有坐标系且刻度有数值 ② 标题/副标题/结论句居中于内容区中心
③ 字号层级 + 加粗规则（**页标题不粗**）④ 学方法页图风格（两图+箭头 / 上图+两级 bullets /
**同一图带 + 红色虚线框逐页右移**）⑤ 学数据页摆放形式（三线表+爆炸徽章 / 公式+橙 brace 标注 /
四象限 / 表+bullets / small multiples）⑥ 强制网格（右缘统一 33.57、行高 1.19、bullet 顺延）。
**可放掉**：图内容必须换成自己的（3D 点云/自己数据），不逐像素抄图内细节，不搬 logo 与文字内容。

## Reference Files

- **🌿 按需分支（不要每次加载）**：`references/gewu-slide-reverse-engineering.md`
  —— **格物 · 幻灯片逆向工程**。**仅当用户明确要求「复刻 / 临摹 / 仿照 / 学某份 PPT」时才读**；
  普通汇报任务不要加载它。它是主干上的一条树枝：九维实测审计（字体/矢量图形/网格对齐/配色/表格图表/
  视觉重心与叙事/逐页逐元素全清单/PDF 结构与绘制顺序/资产与形状语法）→ 7 份规格落盘 → 模板强制 → 门禁锁定。
- `references/replicate-checklist.md`：**复刻参考 PPT 的 6 条必抓 + 可放掉清单 + 参考库**（2027-01-02）
- `references/chart-choice.md`：**高级图表选型**（任务→图型表、实现配方、禁止清单）
- `references/layout-research.md`：**学术 PPT 排版调研 + 版式规范**（Naegle 2021 / Rougier 2014 → 几何/元素预算/零遮挡）
- `references/style-gallery.md`：**10 套风格 S01–S10 + 场景→风格表**（来自 ICML 2024 oral slides；v3.2）
- `references/combination-guide.md`：**三轴混搭指南（理论驱动）**（布局 L × 配色 P01–P09 × 图形语言 C1–C8；WCAG 对比度 + 色相环硬规则；720→614→16 精选；v3.6）
- `references/design-system.md`：白底学术风、黑色文字系统、配色、字体、版式、页脚
- `references/copy-style.md`：文案规范（简洁、自信、无注释、无防御）
- `references/3d-charts-recipes.md`：3D 点云渲染、误差图、对比图配方
- `references/delivery-gates.md`：交付门命令、视觉审查清单、独立复核清单
- `references/examples.md`：绿土杯 v4 基线 + v18 反例
- `scripts/check_deck.py`：页数/比例/图片/备注/占位符/AI口吻
- `scripts/check_style.py`：白像素/图片面积/色块/字号/图片唯一性
- `scripts/check_layout.py`：**零遮挡 + 黑字 + 无注释 + 字数/块数预算**（v3 新）
- `scripts/deck_template.py`：可复用版式模板
- `scripts/combo_picker.py`：L×P×C 混搭选择器（`--all` / `--curated` / `--random N --seed S` / `--check L P C`）
- `decisions.md`：skill 创建与调整记录（含 v3 2027-01-01）
