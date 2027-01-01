# Skill Decision Log

> Append-only 4-tuple log (诊断 / 候选修订 / 评估证据 / 结果). Inspired by SkillHone (Tencent 2026).

## 2026-12-23 · 创建 academic-report-ppt

- **诊断 (diagnosis)**: 绿土杯学术汇报 PPT 经历 v1（文本/卡片偏多）→ v2（真实 3D 点云与图表）→ v3（去页脚/小字注记）→ v4（图表增强、文案去 AI 味与防御式表达），经验散落在项目脚本与 references；需要团队级固定 skill，避免不同模型/agent 漂移。
- **候选修订 (candidates considered)**: A) 只写一条 SKILL.md 规则清单；B) SKILL.md + references + scripts + orchestrator 工作流；C) 直接复制项目脚本作为模板。选 B：既有可读规则，也可被 LangGraph orchestrator 以原文注入与固定顺序执行；C 与具体项目路径耦合，A 容易漂移。
- **评估证据 (evaluation evidence)**: v4 PPT 通过 `officecli validate`、`view issues=0`、10 页/16:9/9 图/全页 notes；`check_deck.py` PASS；视觉与数字独立复核 PASS（见 `<REF_DECK_DIR>\REVIEW-U-20261223-03.md`）。语言规则来自 `de-ai-writer`、`write-dachuang-proposals`、`dachuang-application`。
- **结果 (result)**: 建立 `~/.agents/skills/academic-report-ppt\`（SKILL.md + 5 references + check_deck.py）；配套工作流 `C:\Users\rog\.agents\orchestrator\workflows\academic_ppt.yaml` 固定阶段顺序、模型家族与交付门。
- **source**: 本会话（2026-12-23）绿土杯 PPT v4 迭代。

## 2026-12-23 · 复核效率优化

- **诊断 (diagnosis)**: 2026-12-23 实习汇报 v3 的 `kimi-verifier` 复核：第一次 2 次工具调用后停在骨架（113 分钟 idle），第二次 24/30 次调用耗时 1 小时以上、同步等待阻塞主会话；`budget=30`、宽泛问题、同步派发、慢模型叠加。
- **候选修订 (candidates considered)**: A) 维持现状；B) 降低复核模型档位 + 收窄预算/问题 + 异步/超时；C) 取消跨家族复核。选 B；C 会丢掉独立复核，A 已实证慢。
- **评估证据 (evaluation evidence)**: dispatch-guard 日志确认两次 `kimi-verifier` budget=30；`review_dispatch_gate.py watch` 显示 2/30 与 24/30 calls；`academic_ppt.yaml` validate 通过；`kimi-verifier` 使用 Kimi K3.2 Flash。
- **结果 (result)**: `kimi-verifier` 换 `kimi-coding/k3.2-flash` + 效率约束；`review_dispatch_gate` 默认预算 30→12；`academic_ppt.yaml` review 用 `glm_fast`/`kimi_fast` 并设 `timeout_sec: 600`；`research_task_hard.yaml` review 设 `timeout_sec: 900`；skill 交付门改为证据包+异步+10 分钟上限。
- **source**: 本会话（2026-12-23）复核卡死复盘。

## 2026-12-24 · 升级 v2：把「绿土杯高级感」变成量化门禁 + 模板

- **诊断 (diagnosis)**: 绿土杯 v4 后写出的 skill 只带走了文字/配色原则，没带走版式语法与度量；`check_deck.py` 不查留白/图片占比/色块密度。城市立面 v4/v5 用 skill 后仍做成满页浅蓝卡片、图片面积 26%、点云灰雾，PASS 但“不够高级”。同时 `academic_ppt` workflow 的 build_deck 产物是另一份 workflow_deck（5.99MB），最终交付 16MB 文件由主窗口另建、绕过了 workflow 的复核；且 review sandbox 跳过 >8MiB 文件，最终 PPTX 根本进不了沙箱。
- **候选修订 (candidates considered)**: A) 继续堆文字原则；B) 只换配色；C) 新增可复现模板 + 量化风格门禁 + workflow 最终文件绑定 + sandbox 大文件修复。选 C：可机械验收、可复现、能抓到 v5 类反例。
- **评估证据 (evaluation evidence)**: 实测绿土杯 v4 vs v5：白像素 0.851 vs 0.670；图片面积 0.35 vs 0.26；大色块 580 vs 966 cm²；小色块 26 vs 131。提出阈值后 `check_style.py` 对绿土杯 v4 判 PASS、对 v5 / workflow_deck_v4 判 FAIL（见脚本实测输出）。`academic_ppt.yaml` validate 通过；sandbox 单测通过。
- **结果 (result)**: 新增 `scripts/check_style.py`（白像素/图片面积/hero pages/大色块/小色块/字号/图片唯一性与分辨率/重叠）、`scripts/deck_template.py`（从 `build_ppt_v2.py` 提取的模板）、更新 `SKILL.md`/`references/design-system.md`/`delivery-gates.md`/`examples.md`；`academic_ppt.yaml` v2 增加「风格基准」节、check_style 门禁、mechanical_gate snapshot + cross_family_review/archive unchanged、复核风格清单；`team_workflow/sandbox.py` 强制复制最终 `test_script`（>8MiB 也带）。v5 遗留问题（卡片墙、点云灰雾）列为 v6 改造对象。
- **source**: 本会话（2026-12-24）v4/v5 评审与 skill/workflow 升级。

## 2027-01-01 · 升级 v3：四层（高级图表 / 简洁 / 黑色文字 / 排版零遮挡）

- **诊断**: H 审 v18 后判定「越来越离谱」：条形/折线/饼图太普通；页面堆字、防御语、注：「注：…」等注释性文字满屏；标题/文字用蓝色 `#1F4E96` 不是黑色系；排版差且出现文字-文字/文字-图遮挡。skill v2 只管白底/留白/色块与色板，不管图型、字数、文字色、版式几何与遮挡。
- **调研**: Naegle 2021 PLoS Comput Biol e1009554（一页一观点/1 分钟/标题即结论/≤6 元素/1 panel per slide/无文字页）；Rougier et al. 2014 PLoS Comput Biol e1003833（按媒介适配、不信默认、颜色为编码、禁饼图与 3D 统计图、去 chartjunk）；FT Visual Vocabulary（9 族任务）；Data-to-Viz（20 族决策树+Caveats）；Weissgerber 2015 PLoS Biol e1002128（85.6% 用条形图、条线掩盖分布）。
- **改动**: 新增 `references/chart-choice.md`、`references/layout-research.md`、`scripts/check_layout.py`（零遮挡 / 黑字 / 无注 / 字数与块数预算 / 文字溢出圈估）；重写 `SKILL.md` v3；增补 `design-system.md §3/§7`、`copy-style.md v3`、`delivery-gates.md`（check_layout 硬门）；`workflows/academic_ppt.yaml` v3；`scripts/tests/` 单测 + 集成 + E2E。
- **实测**: check_layout 对 v18（overlaps 2、colour_bad 71、note_bad 13、body_cjk 52–258、blocks 7–38 → FAIL）、v17（overlaps 2、colour_bad 63、note_bad 1 → FAIL）、绿土杯 v4（overlaps 4、colour_bad 97、note_bad 0、body_cjk 9–87 → FAIL，v3 更严）；合成干净夹具 → PASS（单测）。
- **source**: 2027-01-01 会话（H 指令：升级工作流 → 集成单元 + 端到端测试 → 交付）。

## 2027-01-01 · v3 复核后修补（GLM-5.4 PASS-with-fixes）

- 修 P1-1 文档整份重复（design-system / copy-style / examples / decisions 各去重）；
- P1-2 design-system 旧 36pt/1.5cm/深墨蓝文字等矛盾改齐 v3（§1/§2/§3）；
- P1-3 deck_template 改 v3 几何（MARGIN 3.39 / TITLE_TOP 1.91 / TITLE_SIZE 30，页码 y 17.50）；
- P1-4 check_layout 默认 `--max-text-blocks 12`（与文档统一，单测断言默认值）；
- P1-5 新增标题 ≤18 汉字 + 不换行机检；P1-6 主题色（SCHEME）判 non-black；新增 MARGIN 版心检查；
- P1-7 workflow 提示词加 v4 限定、去重复句、goal_contract gate contains 加「图表选型」「版式几何」；
- P2-7 gate 命令显式 `--ban-notes --black-only`；P2-8 SKILL 图表色加 chart-choice 交叉引用。
- 单测 20 + 集成 7 + E2E 4 = 31 OK；基线 v18/v17/v4 均 FAIL（旧版），demo PASS。

## 2027-01-01 · 发布到 GitHub

- 仓库：https://github.com/Hitchcock-Traveller/academic-report-ppt（public，MIT，main 分支，commit 2a408c0）。
- 发布方式：脱敏 staging 目录 `C:\Users\rog\repos\academic-report-ppt`（本机绝对路径替换为占位符；workflows/academic_ppt.yaml 的 skill_roots 改为相对路径 ../../skills 与 ../../../.config/opencode/skills）；
  用 git credential manager 的 GitHub 凭证建 repo 并 push（article-architect / github-push-fast 内嵌 token 已 401 过期，已弃用该路径）。
- 已上传 20 个文件（SKILL.md、8 references、4 scripts、2 tests、workflows、README、LICENSE、.gitignore、decisions.md）。

## 2027-01-01 · v3.1 色板：CGVC 暖橙·蓝（H 从 22 篇顶会论文 + 3 轮 10 选里选定）

- H 浏览 `<reference-lib>\01-Papers` 22 篇论文主图页（80+ 页，3 轮各 10 个候选）后选定 CGVC（2026）Fig 2/3 + Fig 6/7 的配色。
- 新增 `design-system.md §8`：流程图/原理图模块浅底+描边（#FDEBD0/#CFE2F3/#D5E8D4/#F8CECC + #E8A33D/#2E7DB8/#2D9F2D/#D52727）、数据图焦点 #D62728 + 基线 tab10 族、雷达 5 色、顺序色带、v19 四张图的角色映射。
- SKILL Defaults 图表色行改指针 → §8；chart-choice 顶部加默认色板提示。

## 2027-01-01 · v3.2 风格画廊（10 套 S01–S10，来自 ICML 2024 oral slides）

- 下载 10 套 ICML 2024 oral slides（icml.cc/media/icml-2024/Slides/<id>.pdf；`<reference-lib>\05-Talk-Slides\icml-2024\`），合并 287 页合集 `ICML2024-oral-slides-合集.pptx`。
- 归纳 10 种风格（一套一个，不再合并）：S01 深蓝顶栏带(35550) / S02 左侧竖导航条(35571) / S03 极简白底(35505) / S04 红黑双色(35474) / S05 纯白居中公式(35528) / S06 底部深色页码条(35535) / S07 靛紫色带页眉(35549) / S08 深海军蓝页眉+灰面板(35504) / S09 黑白细页眉(35532) / S10 渐变封面(35574) + 场景→风格表。
- 新增 `references/style-gallery.md`；SKILL.md 加第 5 层「风格按场景选」+ Defaults「版式风格」行；layout-research / README 加指针；workflow gate contains 加「风格选择」。
- `check_layout.py` 加 `--allow-white-text` 与 `--accent-text HEX`（≤12% 字数）；33 测试 OK。

## 2027-01-01 · v3.3 三轴混搭（布局 × 配色 × 图形语言）

- 背景：Hitchcock 指出有的 deck 配色好、有的排版好、有的图表好，问能否组合；10! 太多。
- 方案：把 10 套拆成三个独立维度——L 布局（沿用 S01–S10）、P 配色（从 10 套 PDF 40dpi 采样归并 9 套 P01–P09：35474/35528 同红黑 → P06；35505 无色 → P08）、C 图形语言（C1–C8）。
- 组合 = 每维选 1 个的笛卡尔积：10×9×8=720；硬规则（C2 需深主色；C4 需红强调）→ 合法 660；精选 16 条（--curated）；随机抽样 `--random N --seed S` 可复现。
- 三条原则：全册只 1 个 L+1 个 P+1 个 C；骨架带色 = 调色板 primary；不跨 P 拼色。
- 新增 `references/combination-guide.md`、`scripts/combo_picker.py`、`scripts/tests/test_combo_picker.py`。

## 2027-01-01 · v3.4 混搭规则理论化（WCAG 2.2 对比度 + 色相环）

- H 要求「组合不能随意，要有设计学/美术学理论依据」。librarian 检索（unit U-20270101-17，k3.1-pro 月度配额耗尽→deepseek-flash 回退）核实来源：WCAG 2.2 SC 1.4.3（4.5:1 正文 / 3:1 大字；4.499 不算过）、WCAG 相对亮度公式、NN/g（60-30-10；limit palette to three colors；harmony 类型/triadic 120°）、Crameri 2020 Nat Commun 11:5444（rainbow 误差>7%）、Okabe-Ito CUD、IxDF grid/Gestalt、IBM Carbon 调色板。
- `combo_picker.py` v3.4 改为理论驱动：`contrast()` / `rel_luminance()` / `hue_diff()` / `harmony_zone()`；LAYOUT_NEEDS（S01/S07/S08 带白字大字≥3；S02/S06 条白字小字≥4.5；S04 强调色标题≥3；S05 强调色正文≥4.5；S10 封面白或黑取高者≥3）+ CHART_NEEDS（C2 反白≥4.5；C4 红字≥4.5 且暖色；C7 面板黑字≥4.5）+ 色相冲突带（30–90°）。
- 结果：720 → 合法 607（原 660）；16 条精选全合法；未核实项（Itten 精确角度、ColorBrewer 类别上限、Okabe-Ito hex、Mayer URL）已标注。

## 2027-01-02 · v3.5 理论来源复核（4 项 UNVERIFIED 全补证）

- Okabe–Ito 8 色：CUD Fig.16（jfly.uni-koeln.de/color/image/pallete.jpg）印 RGB 0–255，转 hex #000000 #E69F00 #56B4E9 #009E73 #F0E442 #0072B2 #D55E00 #CC79A7。
- ColorBrewer 定性上限：官方 cb.csv（axismaps/colorbrewer）→ 8 个 qualitative scheme 最大 12 类（Paired/Set3=12）。
- 色相角度：colourwheel.org/colour-harmony/（分裂互补 0/150/210°、同类 ±30°）+ IxDF color-theory（analogous、complementary、split-complementary、triadic 120°）+ NN/g 120°；Itten/Munsell 原典无角度数字页面（标注）。
- Mayer 三原则：Cambridge Core《Multimedia Learning》Ch.4 Coherence、Handbook Ch.12、Mayer 2020 PDF （coherence / signaling / spatial contiguity 原话）。
- guide 升 v3.5；测试加 7 个 hex + 6 个关键词断言。

## 2027-01-02 · v3.6 P03/S02 改为 35571 原版实测（H 指定 v19 全用这份 PDF 的颜色/排版/文字色系）

- PyMuPDF 解析 35571.pdf（SparseTSF ICML 2024 Oral, 18p, 720×405pt）：P03 原值（采样近似 #1F5C8B/#A8C4DC/#F5F8FB/#E8873A）作废，改为实测：primary #1F4E79、secondary #9BACBC、panel #FFCD8C、accent #0097A7；辅助面板 #76F2FF；文字强调 #0097A7 #00B050 #7030A0 #1F4E79 #EF8600；数据 #1F77B4 #199AD4 #FEA83A #FFAB40 #00B050 #7030A0 #FF0000；高亮 #FFFF00 #FF00FF #31EBFF #92D050；灰 #434343 #595959 #3C3C3C #B3B3B3。
- S02 几何实测：左竖条 103.7pt/720 = 14.4%（旧写 10% 错）；导航 14pt（x=3pt，首行 y≈97，行距 50.5）；标题黑 20pt；正文 14pt；页脚居中 8pt #3C3C3C；页码 10pt #595959；封面横幅 130.4pt=32.2% 页高（y 122.5→252.9）、白字 40pt/18pt。
- 组合数 607 → 614（P03 的 accent 3.51 使 S04 过 3:1）；curated #11/#16 改名深蓝青长报告/深蓝青路演；测试同步。
