# academic-report-ppt v3 验证记录（2027-01-01）

## 改了什么
- 新增：`references/chart-choice.md`、`references/layout-research.md`、`scripts/check_layout.py`、
  `scripts/tests/test_check_layout.py`、`scripts/tests/test_integration_e2e.py`、本文件。
- 重写：`SKILL.md`（v3，四层：高级图表 / 简洁 / 黑色系文字 / 排版零遮挡）。
- 增补：`design-system.md §3/§7`（并修去旧 36pt/1.5cm/深墨蓝文字等矛盾）、`copy-style.md v3`、
  `delivery-gates.md`（check_layout 硬门）、`README.md`（v3）、`decisions.md`（v3 条目）、
  `examples.md`（v3 基线）、`deck_template.py`（v3 几何 MARGIN 3.39 / TITLE_TOP 1.91 / TITLE_SIZE 30；
  黑色标题 TITLE_INK；浅色 chip 黑字；MUTED 666666）。
- 工作流：`~/.agents/orchestrator/workflows/academic_ppt.yaml` v3（build_deck gate +
  mechanical_gate 接线 `check_layout.py --ban-notes --black-only`；goal_contract 要求「图表选型」「版式几何」两节；
  提示词写入黑字/简洁/高级图表/零遮挡，并声明绿土杯 v4 仅作风格量级对照不得照搬其蓝字/白字方块/36pt/1.5cm）。

## check_layout.py（v3 硬门）检查项
1. 零遮挡：TEXT-TEXT / TEXT-PICTURE / PICTURE-PICTURE / LINE-TEXT（线段与文字框内部 · Liang–Barsky）/
   TEXT-OVERFLOW（换行估高 > 框高 ×1.15+0.04in）/ OFFSLIDE（出画布）。
2. 版心：MARGIN（文本框/图框须在 10% 版心内，容差 0.45 cm）。
3. 黑色系文字：显式 RGB 饱和 ≤24 且均值 ≤140；白字 FAIL；**主题色（SCHEME）一律判 non-black**。
4. 无注释/防御：注：/说明：/来源：/口径：/备注：/仅供参考/不代表/非官方/不构成/仅供/图注：/表注：。
5. 预算：正文（标题与页码除外）≤45 汉字；文本块 ≤12（默认）；**标题 ≤18 汉字且不换行**。

## 测试（scripts/tests，31 个；`python -X utf8 -m unittest discover -s scripts/tests` → OK）
- 单元（20）：干净 deck PASS；黑/灰通过；彩色字 FAIL；白字 FAIL；主题色 FAIL；TEXT-TEXT /
  TEXT-PICTURE / LINE-TEXT / TEXT-OVERFLOW / OFFSLIDE / MARGIN FAIL；线贴边不误报（回归）；注：FAIL；
  仅供参考 FAIL；字数预算 FAIL + `--max-body-chars` 真 override；文本块默认 12 FAIL；标题超 18 字 FAIL；
  模板 demo PASS；坏输入返回 2。
- 集成（7）：参考文件存在且被 SKILL.md 引用；v3 关键词；新 ref 关键词；yaml version 3 + check_layout ≥3 次 +
  `--ban-notes --black-only` + `图表选型, 版式几何`；team_workflow.cli validate ×3 profile valid；show 跑通。
- E2E（4）：CLI --help；deck_template --demo → check_deck PASS + check_layout PASS；
  绿土杯 v4 → check_deck PASS + check_style PASS（0.8507）+ check_layout FAIL（预期：旧版非黑字 + 边距）；
  v18 → check_layout FAIL（预期反例）。

## 基线（check_layout.py 最终版）
- v18：overlaps 2（TEXT-OVERFLOW）/ colour_bad 71（1F4E96 蓝标题+标签）/ note_bad 13 / body_cjk 52–258 / blocks 7–38 → FAIL
- v17：overlaps 2 / colour_bad 63 / note_bad 1 → FAIL
- 绿土杯 v4：overlaps 100（4 遮挡 + 96 MARGIN）/ colour_bad 97 / note_bad 0 / body_cjk 9–87 → FAIL（v3 更严）
- demo（v3 模板）：PASS；check_style 对 v4 仍 PASS（0.8507 / 0.35 / hero 6 / 580 cm² / 4 / 26）

## 跨家族复核（GLM-5.4，2027-01-01）
- 报告：原 `<local-evidence: REVIEW-V3-GLM.md>`
  （副本 `综合实习\work\week17-20261231\v18\review\REVIEW-V3-GLM.md`）。
- 结论 PASS-with-fixes（P0=0；P1×7 已全部修：文档去重、design-system 矛盾、模板 v3 几何、
  默认块数统一 12、标题 ≤18 机检、主题色绕过、workflow 提示词限定/去重/gate contains；P2 记 §待办）。
- 单元 U-20270101-15（工作流升级）、U-20270101-16（测试），producer deepseek / reviewer glm。

## 待办（后续）
- 用 v3 工作流重构 PPT（H：「先升级工作流，之后再谈 PPT 重构」）。
- Kimi 恢复后可做第二跨家族复核（本次复核由智谱 GLM-5.4 承担）。
