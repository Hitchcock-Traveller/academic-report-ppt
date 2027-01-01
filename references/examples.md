# 标准范例：绿土杯学术汇报 v4（风格基准）

产物（2026-12-23）：

- 目录：`<REF_DECK_DIR>\`
- PPTX：`绿土杯-单木枝叶分离-学术汇报-v4.pptx`（10 页，16:9）
- 预览：`绿土杯-单木枝叶分离-学术汇报-v4-预览.pdf`；截图 `preview_v4\slide1.png` … `slide10.png`
- 资产：`assets\hero_tree24_3d.png`, `tree_grid_3d.png`, `tree60_pipeline_3d.png`, `tree60_confusion_3d.png`, `tree60_refine_3d.png`, `dotstrip_30trees.png`, `ablation_43dim.png`
- 脚本：`render3d_v2.py`, `make_charts_v4.py`, `build_ppt_v2.py`, `make_preview_pdf_v2.py`（模板 `scripts/deck_template.py` 从 `build_ppt_v2.py` 提取）
- 复核：`REVIEW-U-20261223-03.md`（v2 版复核 PASS；v4 延续同样门槛）

## 实测风格指标（check_style.py 法）

| 指标 | 绿土杯 v4（标准） | 城市立面 v5（卡片墙反例） |
|---|---|---|
| 白像素均值 | **0.851** | 0.670 |
| 图片面积均值 | **0.35** | 0.26 |
| hero pages（图片面积 ≥0.30） | **6** | 5 |
| >4cm² 实心色块总面积 | **580 cm²** | 966 cm² |
| 单页大色块最多 | 4 | 6 |
| 小色块（豁免图表微块后） | 26 | 131 原始 |
| 最小显式字号 | 10pt | 14pt |
| 图片 | 9 张全不同、最小长边 2184px | 9 张全不同、4600px |

v5 虽然把色板收成蓝/橙，但满页浅蓝卡片 + 图片占比低仍被 `check_style.py` 判 FAIL；v6 起把“去卡片化 + 单焦点 + 点云单主体”落地后才算过风格门。

## 这套为什么好（高级感来自版式，不是色板）

- 10 页有 9 张真实数据图（6 页 3D 点云），点云是白底、高对比、单一主体的“作品”，不是满屏密墙点 + 色块。
- 页面骨架白底留白高（0.85），每页基本一个主焦点；少量浅灰/深墨蓝块，绝大多数是文字 + 细线 + 一张大图。
- 封面/结论用真实 3D 单木，错误页用双视角误差图，精化页用三联图；新增“同口径对比 + 43/46 维构成”图。
- 文案从 v1 的“边界先说清/能说不能说/不是官方成绩”改成“已验证结果与下一步/核心结论”，更自信。
- 页面只留右下角页码；无左下路径/底部免责小字；图例压到一行短句。

## 反例教训（2026-12-24 v4/v5 复盘）

- 只把配色换掉（v5）≠ 绿土杯级：白底被 103 个浅蓝卡填满（白像素 67%）、图片面积均值只有 26%、点云发灰无主体，仍会感觉“不够高级”。
- workflow 若只审中间副本（5.99MB workflow_deck）而最终交付另起脚本重建（16MB 文件），门禁与复核会脱节；v2 已加 snapshot/unchanged 与 sandbox 最终文件强制复制。

## v3 门禁基线（2027-01-01，`check_layout.py` 实测）

| deck | 规则版本 | overlaps | colour_bad | note_bad | body_cjk（每页） | blocks | 判定 |
|---|---|---|---|---|---|---|---|
| 绿土杯 v4（10 页） | v2（2026-12） | 4（2 TEXT-TEXT + 2 TEXT-PICTURE） | 97（navy/blue 标题与白字方块） | 0 | 9–87 | 2–13 | FAIL（v3 更严；check_style 仍 PASS：0.8507 / 0.35 / hero 6 / 580 cm² / 4 / 26） |
| v17（11 页） | v2 | 2（TEXT-OVERFLOW） | 63 | 1 | 19–101 | 3–20 | FAIL |
| v18（12 页） | v2+豆包 | 2（TEXT-OVERFLOW） | 71 | 13 | 52–258 | 7–38 | FAIL（H 2027-01-01 判「越来越离谱」的反例） |
| deck_template `--demo`（2 页） | v3 | 0 | 0 | 0 | 0 | 3 / 2 | **PASS**（单测 `test_template_demo_passes_layout_gate`） |

- v3 规则：文字黑色系（RGB 饱和 ≤24、均值 ≤140）、无「注：/来源：/口径：/仅供参考/不代表」、正文 ≤45 汉字、文本块 ≤12、零遮挡（text-text / text-pic / pic-pic / 线穿字内部判定 / 文字溢出框 / 出画布）。
- 命令：`python scripts/check_layout.py <deck.pptx>`（默认阈值见 `--help`）。
- 说明：绿土杯 v4 是 v2 时代的风格量级基线（白底/留白/色块），不再当 v3 免检模板；v3 下 **新 deck 必须 `check_layout` PASS + `check_style` PASS + `check_deck` PASS**。
