# academic-report-ppt

**科研汇报 / 学术汇报 PPT 工作流** —— 一个 OpenCode skill：把「一页只讲一件事、用高级图表说话、黑色系文字、零遮挡排版」落成**可执行规则 + 机械门禁 + 模板 + 测试**。

> v3 · 2027-01-01 · MIT

## 它是什么

- **规则**：`SKILL.md` + `references/`（设计系统、图表选型、排版调研、文案规范、3D 配方、交付门、范例与基线）
- **门禁**：4 个 Python 脚本（`check_deck.py` / `check_style.py` / `check_layout.py` / `deck_template.py`）
- **工作流**：`workflows/academic_ppt.yaml`（plan → build → mechanical gate → cross-family review → archive → report）
- **测试**：`scripts/tests/` 31 个单元 / 集成 / E2E 测试

面向中文学术汇报（组会、答辩、竞赛、项目汇报），与具体项目数据无关。所有数字须由脚本从数据文件算出并断言，禁止手写。

## v3 四层（Hitchcock 2027-01-01）

| 层 | 规则 | 机械门（`scripts/check_layout.py`） |
|---|---|---|
| ① 图表要高级 | 按数据任务选型（`references/chart-choice.md`；依据 FT Visual Vocabulary / Data-to-Viz / Weissgerber 2015 / Rougier 2014）：去向→Sankey/alluvial；两指标对照→dumbbell；小样本分布→raincloud/beeswarm；实测 vs 门槛→bullet；构成→Marimekko/waffle；排名→lollipop/bump。**禁**默认条形/折线/饼、3D 统计图、bar+errorbar 单用、双轴、rainbow | 人眼 + 图脚本断言 + meta（图是 PNG） |
| ② 更简洁 | 一页一观点；标题 ≤18 汉字单行；正文 ≤45 汉字；文本块 ≤12；**无「注：/说明：/来源：/口径：/备注：/仅供参考/不代表/非官方」**；图下只 1 行图题 ≤14 汉字；细节全进 speaker notes | `--ban-notes`、`--max-body-chars 45`、`--max-text-blocks 12`、`--max-title-chars 18` |
| ③ 黑色系文字 | 标题/正文/图题/子图号一律黑（#000000–#333333，辅助 #666666）；禁彩色文字；颜色只给图表标记/线/块 | `--black-only`（RGB 饱和 ≤24、均值 ≤140；白字/主题色均 FAIL） |
| ④ 排版到位 · 零遮挡 | 12 列栅格（左右 3.39、上 1.91、列宽 1.9825、沟 0.30）；三种版式（大图页 / 左右分栏 / 大数字页）；块间距 ≥0.5 cm；`references/layout-research.md` | `check_layout.py`：TEXT-TEXT / TEXT-PICTURE / PICTURE-PICTURE / LINE-TEXT（线段穿字内部）/ TEXT-OVERFLOW / OFFSLIDE / MARGIN |

另保留 v2 的量化风格门（`check_style.py`）：白像素均值 ≥0.78、图片面积均值 ≥0.30、hero pages ≥5、>4cm² 实心色块 ≤650 cm² 且每页 ≤4、小色块 ≤60、图片不重复且长边 ≥1600、最小显式字号 ≥9.5pt。

## 文件

```
academic-report-ppt/
├── SKILL.md                          # 主文件（v3，四层规则 + 步骤 + 交付门）
├── README.md  LICENSE  decisions.md  # 说明 / 许可证 / 决策记录（v1→v2→v3）
├── references/
│   ├── chart-choice.md               # 高级图表选型（任务→图型表、配方、禁止清单）
│   ├── layout-research.md            # 学术 PPT 排版调研 + 版式规范（Naegle 2021 / Rougier 2014）
│   ├── design-system.md              # 白底学术风、黑色文字系统、配色锚点、字体
│   ├── copy-style.md                 # 文案规范（简洁、自信、无注释、无防御）
│   ├── 3d-charts-recipes.md          # 3D 点云 / 误差图 / 图表配方
│   ├── delivery-gates.md             # 交付门命令、视觉审查清单、独立复核
│   ├── examples.md                   # 绿土杯 v4 基线 + v3 门禁基线
│   └── v3-verification-20270101.md   # v3 验证记录（测试 / 基线 / 复核）
├── scripts/
│   ├── check_deck.py                 # 页数 / 比例 / 图片 / 备注 / 占位符 / AI 口吻
│   ├── check_style.py                # 白像素 / 图片面积 / 色块 / 字号 / 图片唯一性
│   ├── check_layout.py               # 零遮挡 / 黑字 / 无注 / 字数 / 标题 / 版心（v3 新）
│   ├── deck_template.py              # 可复用版式模板（python deck_template.py --demo OUT.pptx）
│   └── tests/
│       ├── test_check_layout.py      # 20 个单元测试
│       └── test_integration_e2e.py   # 7 集成 + 4 E2E（可选环境变量见文件头）
└── workflows/academic_ppt.yaml       # 固定工作流（v3，接入 check_layout）
```

## 用法

依赖：`python-pptx`、`Pillow`、`numpy`、`matplotlib`；可选 `officecli`（渲染/截图校验）。

```bash
# 安装：把本目录放进 OpenCode 的 skills 根，如 ~/.agents/skills/ 或 ~/.config/opencode/skills/

# 1) 骨架
python -X utf8 scripts/deck_template.py --demo out/demo.pptx

# 2) 门禁
python -X utf8 scripts/check_deck.py  out/demo.pptx --min-images 0
python -X utf8 scripts/check_layout.py out/demo.pptx
python -X utf8 scripts/check_style.py out/demo.pptx --preview-dir out/preview --require-preview

# 3) 测试
python -X utf8 -m unittest discover -s scripts/tests -v
```

`scripts/tests/test_integration_e2e.py` 的可选环境变量：`ACADEMIC_PPT_WORKFLOW`、`ORCH_PY`、`ACADEMIC_PPT_REF_DECK`、`ACADEMIC_PPT_REF_PREVIEW`、`ACADEMIC_PPT_V18_DECK`（不设则跳过相应 E2E）。

## 来源与致谢

- Naegle KM (2021). *Ten simple rules for effective presentation slides.* PLoS Comput Biol 17(12): e1009554. https://doi.org/10.1371/journal.pcbi.1009554
- Rougier NP, Droettboom M, Bourne PE (2014). *Ten Simple Rules for Better Figures.* PLoS Comput Biol 10(9): e1003833. https://doi.org/10.1371/journal.pcbi.1003833
- Weissgerber TL, Milic NM, Winham SJ, Garovic VD (2015). *Beyond Bar and Line Graphs.* PLoS Biol 13(4): e1002128. https://doi.org/10.1371/journal.pbio.1002128
- Financial Times Visual Vocabulary（GitHub `Financial-Times/chart-doctor`）
- From Data to Viz（data-to-viz.com）
- ggsci（`nanxstats/ggsci`，顶刊配色）

## 版本

| 版本 | 日期 | 变化 |
|---|---|---|
| v1 | 2026-12-23 | 初始（白底学术风、去 AI 味文案、真实数据 3D 点云） |
| v2 | 2026-12-24 | 量化门禁 `check_style.py` + 可复用模板 `deck_template.py` |
| v3 | 2027-01-01 | 四层（高级图表 / 简洁 / 黑色系文字 / 排版零遮挡）+ `check_layout.py` + 31 测试 + GLM-5.4 跨家族复核 PASS-with-fixes |

## License

MIT
