# academic-report-ppt

科研学术智能体团队的科研汇报 PPT 技能（**v3.6**，2027-01-02）：白底克制学术风、**黑色系文字**、**一页一观点**（≤45 汉字、≤6 元素、无注释/无防御语）、**高级图表**（按任务选型：Sankey / dumbbell / raincloud / bullet / slope …，禁默认条形/折线/饼/3D 统计图）、真实数据 3D 点云、12 列栅格排版与**零遮挡硬门**、机械 + 量化 + 跨家族复核。

## v3 四层（2027-01-01）
1. 图表高级：`references/chart-choice.md`
2. 简洁：`references/copy-style.md`（≤45 汉字、无注、无防御）
3. 黑色系文字：`references/design-system.md §3/§7`（`check_layout --black-only`）
4. 排版：`references/layout-research.md`（Naegle 2021 / Rougier 2014）+ `scripts/check_layout.py`（零遮挡硬门）

## v3.6 · P03/S02 改为 35571 原版实测（2027-01-02）
- P03 = 35571 实测色：primary `#1F4E79`、secondary `#9BACBC`、panel `#FFCD8C`、accent `#0097A7`（旧采样近似 #1F5C8B/#A8C4DC/#F5F8FB/#E8873A 作废）；合法组合 607 → **614**（P03 的 S04 现过 3:1：3.51）
- S02 几何按 35571 实测：左侧竖条 **14.4%**（103.7/720pt，1.92 in）、导航 14pt（首行 y≈97pt、行距 50.5pt，当前白字其余 #9BACBC）、标题黑 20pt、正文 14pt、页脚居中 8pt #3C3C3C、页码 10pt #595959、封面横幅 32.2% 高（白字 40pt + 18pt）

## v3.5 来源复核（2027-01-02）
- 原 4 项 UNVERIFIED 全部补证：Okabe–Ito 8 色 hex（#000000 #E69F00 #56B4E9 #009E73 #F0E442 #0072B2 #D55E00 #CC79A7，由 CUD Fig.16 的 RGB 换算）；ColorBrewer 定性上限 = 12 类（官方 cb.csv）；色相角度 150°/210° + ±30° + 120°（colourwheel.org + IxDF + NN/g）；Mayer 三原则（Cambridge Core 章节 + Mayer 2020 PDF）。残留：Itten/Munsell 原典无角度数字页面（角度属工具约定，已在 guide §1.1 标注）

## v3.3 / v3.4 三轴混搭（2027-01-01）
- `references/combination-guide.md`：布局 **L**（S01–S10）× 配色 **P**（P01–P09，从 10 套 PDF 像素采样归并）× 图形语言 **C**（C1–C8）；10×9×8=720 → 合法 **614** → **16 条精选**（`--curated`）；`scripts/combo_picker.py`（`--all / --random N --seed S / --check L P C`）
- v3.4 理论驱动硬规则（每条带出处，见 guide §1）：WCAG 2.2 对比度（大字≥3:1、小字≥4.5:1；白色 on P09 橙=2.63 被排除）+ 色相环（主×强调避开 30–90° 冲突带）+ NN/g 60-30-10 / 每页≤3色；`--check` 现场打印对比度/色相差
- 三条原则：全册 1 个 L + 1 个 P + 1 个 C；带色=调色板 primary；不跨 P 拼色

## v3.2 风格画廊（2027-01-01）
5. **风格按场景选**：`references/style-gallery.md` —— **10 套风格 S01–S10**（来自 ICML 2024 oral 原 slides；组会→S03 极简白底、长答辩→S02 左侧竖导航条、会议 oral→S07 靛紫色带页眉 / S01 深蓝顶栏带、理论→S05、立场→S04、对外路演→S10）——场景→风格表在 §0，选定写进 `PLAN.md`「风格选择」。
   - 跨风格不变：一页一观点 / ≠45 汉字 / 无注释 / 零遮挡；例外色 `--allow-white-text --accent-text D62728`（红字 ≤12%）。

## 文件
- 主文件：`SKILL.md`
- 设计规范：`references/design-system.md`
- 图表选型：`references/chart-choice.md`（v3）
- 排版调研：`references/layout-research.md`（v3）
- 风格画廊（10 套 S01–S10）：`references/style-gallery.md`（v3.2）
- 混搭指南（L×P×C）：`references/combination-guide.md`（v3.3）
- 混搭选择器：`scripts/combo_picker.py`（v3.3）
- 文案规范：`references/copy-style.md`
- 3D/图表配方：`references/3d-charts-recipes.md`
- 交付门：`references/delivery-gates.md`
- 范例与基线：`references/examples.md`
- 机械检查：`scripts/check_deck.py`
- 风格量化门禁：`scripts/check_style.py`
- **版式/排版硬门：`scripts/check_layout.py`（v3）**
- 单元/集成测试：`scripts/tests/`（`python -m unittest discover -s scripts/tests`）
- 可复用版式模板：`scripts/deck_template.py`
- 固定工作流：`C:\Users\rog\.agents\orchestrator\workflows\academic_ppt.yaml`（v3：mechanical_gate 加入 check_layout）
- 决策记录：`decisions.md`
