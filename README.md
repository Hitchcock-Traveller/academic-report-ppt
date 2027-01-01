# academic-report-ppt

科研学术智能体团队的科研汇报 PPT 技能（**v3**，2027-01-01）：白底克制学术风、**黑色系文字**、**一页一观点**（≤45 汉字、≤6 元素、无注释/无防御语）、**高级图表**（按任务选型：Sankey / dumbbell / raincloud / bullet / slope …，禁默认条形/折线/饼/3D 统计图）、真实数据 3D 点云、12 列栅格排版与**零遮挡硬门**、机械 + 量化 + 跨家族复核。

## v3 四层（2027-01-01）
1. 图表高级：`references/chart-choice.md`
2. 简洁：`references/copy-style.md`（≤45 汉字、无注、无防御）
3. 黑色系文字：`references/design-system.md §3/§7`（`check_layout --black-only`）
4. 排版：`references/layout-research.md`（Naegle 2021 / Rougier 2014）+ `scripts/check_layout.py`（零遮挡硬门）

## 文件
- 主文件：`SKILL.md`
- 设计规范：`references/design-system.md`
- 图表选型：`references/chart-choice.md`（v3）
- 排版调研：`references/layout-research.md`（v3）
- 文案规范：`references/copy-style.md`
- 3D/图表配方：`references/3d-charts-recipes.md`
- 交付门：`references/delivery-gates.md`
- 范例与基线：`references/examples.md`
- 机械检查：`scripts/check_deck.py`
- 风格量化门禁：`scripts/check_style.py`
- **版式/排版硬门：`scripts/check_layout.py`（v3）**
- 单元/集成测试：`scripts/tests/`（`python -m unittest discover -s scripts/tests`）
- 可复用版式模板：`scripts/deck_template.py`
- 固定工作流：`~/.agents/orchestrator/workflows/academic_ppt.yaml`（v3：mechanical_gate 加入 check_layout）
- 决策记录：`decisions.md`
