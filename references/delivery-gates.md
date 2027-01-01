# 交付门与复核（2026-12-24 升级：新增风格量化门禁）

## 机械门（全部必须通过）

```powershell
python "~/.agents/skills/academic-report-ppt\scripts\check_deck.py" "<deck.pptx>" --min-images 7
python "~/.agents/skills/academic-report-ppt\scripts\check_style.py" "<deck.pptx>" --preview-dir "<preview目录>" --require-preview
python "~/.agents/skills/academic-report-ppt\scripts\check_layout.py" "<deck.pptx>"
officecli validate "<deck.pptx>"
officecli view "<deck.pptx>" issues
officecli view "<deck.pptx>" text
```

- `check_deck.py`：≤10 页、16:9、图片数 ≥7、每页 speaker notes、无占位符、无禁用 AI 口吻。
- `check_layout.py`（v3 新，硬门）：**零遮挡**（文本-文本 / 文本-图 / 图-图 / 线穿字 / 文字溢出框 / 出画布）；**文字黑色系**（RGB 饱和 ≤24、均值 ≤140）；**无注释行/防御语**；**字数/块数预算**（正文 ≤45 汉字、文本块 ≤12）。任一 FAIL 必须改版式，不许调阈值。
- `check_style.py`：**风格量化门禁**。默认阈值：白像素均值 ≥0.78；图片面积均值 ≥0.30；hero pages ≥5；>4cm² 实心色块总面积 ≤650 cm²；每页大色块 ≤4；小色块 ≤60（同尺寸≥10 的图表微块自动豁免）；图片不重复且长边 ≥1600；显式字号 ≥9.5pt；文本重叠（v3 起由 `check_layout.py` 硬门拦截，0 容忍）。`--json` 输出全部指标。
- `officecli validate` 必须通过；`view issues` 必须 0。
- 逐页截图：`officecli view "<deck.pptx>" screenshot --page N -o preview/slideN.png`；`check_style.py` 读 `preview/slide1..N.png`（也接受 jpg/jpeg），所以**截图命名必须匹配 slide<数字>**。
- **最终文件绑定**：以上门禁必须对最终交付路径运行；workflow 在 mechanical_gate 后对最终文件做 `snapshot`，在 cross_family_review / archive 前用 `unchanged` 校验。主窗口另起脚本重建或返修最终文件后，必须对最终文件重新跑完整 gates + 复核；不得只让中间副本过门禁。

## 视觉审查（逐页过，并与参考 deck 并排比）

- 标题不换行溢出，正文不压图，图例/轴标签可读。
- 3D/点云：真实离散点、白底高对比、单一主体、四周留白；墙面点不过密；两色/多色可区分；误差点可见；无面片/旧截图。
- 图表：轴标签、单位、图例、直接数值标注；同口径对比不混口径。
- 留白与焦点：每页一个焦点；白底占比肉眼可见地高（参考 0.78+）；没有满页浅蓝卡片/彩色 chip/多色描边卡。
- 风格：白底、克制色（默认科研风锚点）、无阴影、无 AI 腔标题；与参考 deck 的 `preview` 图并排看气质是否同档。
- 禁止：底部小字来源/免责/客套；左下来源路径；装饰性杂色。

## 独立复核（跨家族，效率优先）

1. 另开一个不同模型家族的 reviewer（标准复核用 `kimi-verifier` 快模型或 `glm-5.3-flash`；关键结论升级 `oracle` / `momus`）。
2. 输入只给证据包：**最终 PPTX（记录 sha256）**、预览截图、`PLAN.md`/事实台账、禁用词清单、`check_deck.py`/`check_style.py` 输出、`officecli` 输出；不让 reviewer 读全仓、不重推原始数据。核对被审文件就是交付文件（sha256 写在 `reviewed_inputs`）。
3. 复核清单必须包含风格项：`check_style.py` 指标是否达标、是否白底留白/单焦点/去卡片/点云单主体高对比、与参考 deck 对照判断（不是只看“有没有压字”）。
4. 派工契约：`budget_calls: 12`、`questions: 2-3`、`write_first: yes`、`no_rederive: yes`；先写 `REVIEW.md` 骨架，再填 verdict PASS/BLOCKED、criterion-cited blockers、非阻断建议。
5. **异步/后台派发，不同步等**；硬上限 10 分钟（workflow `timeout_sec: 600`）。超时或只写了骨架就停：取消该任务，改用另一家族轻量 reviewer 或主 agent 自审，不得让复核阻塞交付。
6. 有 blocker 修复后重跑 `check_deck.py` + `check_style.py` + 截图；无 blocker 才交付。

## 交付

- 新版本 PPTX（如 `...-v6.pptx`），不覆盖旧版。
- 预览 PDF（截图合成时注明非矢量）；`preview/slideN.png` 截图目录。
- 资产目录（含源文件/相机/抽样/sha256）与生成脚本。
- `check_deck.py` / `check_style.py` / `officecli` 实际输出贴在交付说明里。
- 风格对照摘要：白像素均值、图片面积均值、色块面积/数量 vs 绿土杯 v4 基线。
