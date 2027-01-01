# 图表选型：高级、按任务、诚实（academic-report-ppt v3 · 2027-01-01）

> 规则来源（均已实测抓取 / 读过）：
> - **FT Visual Vocabulary**（Financial Times 视觉新闻团队，GitHub `Financial-Times/chart-doctor/visual-vocabulary`）：按数据任务分 9 族（Deviation / Correlation / Ranking / Distribution / Change over Time / Part-to-whole / Magnitude / Spatial / Flow）。
> - **From Data to Viz**（data-to-viz.com）：按输入数据结构分 20 族的决策树 + Caveats（pie / bar+error bars / overplotting / rainbow / spaghetti 等反例）。
> - **Weissgerber et al. 2015, PLoS Biology**（doi:10.1371/journal.pbio.1002128）：系统综述 703 篇顶刊，85.6% 用条形图；条/线是「visual tables」，掩盖分布 → 推荐一维散点 / 箱 / 直方图 / 显示全数据。
> - **Rougier, Droettboom & Bourne 2014, PLoS Comput Biol**（doi:10.1371/journal.pcbi.1003833）Ten Simple Rules for Better Figures：Rule 3 按媒介适配（幻灯=少元素/粗线/大字号）；Rule 5 不信默认；Rule 6 颜色只为编码，否则保持黑；Rule 7 **不要用饼图或 3D 图比较数量**；Rule 8 去 chartjunk；Rule 9 信息 > 美观。

## 0. 硬规则（先记这 8 条）

1. **一图一消息**：每张图只回答一个问题；标题（图题）就是这句话。
2. **先定任务，再选图型**：任务 → 图型见 §1；**不要默认用条形图 / 折线图 / 饼图**。
3. **不要 3D 统计图**（3D 柱、3D 饼、3D 面积）：Rougier Rule 7 明确列为「by design 误导」。3D 只来自真实三维数据（点云 / 表面 / 误差体）。
4. **不显示分布的均值图不算完成**：小样本 / 配对 / 多组对比必须让读者看见点（dot strip / raincloud / 配对连线）。
5. **颜色只用于编码**；其余保持黑/灰（Rougier Rule 6）。语义色全篇一致；色盲安全；不用 rainbow / jet。
6. **直接标注 + 注释**：值直接标在图上（不要靠图例猜）；关键点/门槛/落差用一次性注释（箭头 + 短语）。不用「注：…」长句（见 copy-style）。
7. **同一口径才对比**；坐标轴要么从 0 起，要么截断处明文标注。
8. **所有数字由脚本从 JSON/CSV 算出**，不手写；图脚本留断言（数值 + 口径）。

> **v3.1 默认色板**：`design-system.md §8`「CGVC 暖橙·蓝」——焦点 `#D62728`、基线 tab10 顺序、流程模块四组浅底+描边；顺序量用单色相浅→深。

## 1. 任务 → 图型选型表

| 数据任务（FT 族） | 首选「高级」图型 | 次选 / 仅在必要时 | 不要用 |
|---|---|---|---|
| **去向 / 漏斗**（Flow） | **Sankey / alluvial（冲积）**：左 → 右流带，宽 = 数量 | waterfall；waffle（单位格，小数时）；Marimekko | 3D 饼；多段堆叠柱（>3 段） |
| **两个指标同轴对照**（Ranking/Deviation） | **哑铃图 dumbbell**（每类一根细轴，蓝点/红点 + 连线 = 差值） | slope（配对前后）；paired dot plot；lollipop | 双向条形堆叠 |
| **小样本分布 / 不确定性**（Distribution） | **raincloud**（半小提琴 + 箱 + 抖动点） | beeswarm；dot strip + 均值线；ECDF | bar + error bar 单独用 |
| **多组分布比较** | ridgeline / joyplot（多峰脊线） | small multiples | 一图塞 8 个箱 |
| **排名变化** | **bump chart** / slope | ordered lollipop | 彩虹配色排名图 |
| **构成（部分-整体）** | **Marimekko** / waffle / treemap（层级） | 100% 堆叠条（≤3 段） | pie / donut 作主图 |
| **实测 vs 门槛** | **bullet chart**（实测条 + 门槛竖标 + 判定） | dumbbell + 阈值线 | 两张表对照 |
| **相关 / 高维** | connected scatter；hexbin / 2D density + 边际分布 | bubble（面积编码，非半径）；parallel coordinates（慎用 radar） | 双 Y 轴 |
| **时间变化** | slope；streamgraph；calendar heatmap；fan chart（投影误差） | 折线（单序列） | spaghetti（>5 线） |
| **误差 / 混淆** | 混淆矩阵 heatmap（TP/FN/FP/TN 四格数字）；3D 误差点图 | 2×2 数字卡 | 只报一个总体 F1 |
| **空间** | choropleth / hexbin map / 比例符号 | 点密度 | 巨细的行政区色阶 |

## 2. 实现配方（Python / matplotlib / seaborn / python-pptx）

| 图型 | 做法（matplotlib / seaborn） | 关键参数 |
|---|---|---|
| **dumbbell** | `hlines(y, a, b)` + `scatter(a)` + `scatter(b)`；右列数值用 `ax.get_yaxis_transform()` | 点 6–8pt；连线 1.5pt；按差值排序；差标数 |
| **slope** | 两个 x 位置各 plot 一列点；每条线连 2 点 | 强调同向（3/3）用深色，其余灰 |
| **raincloud** | 左：`violinplot(cut=0)` 取半边（`PolyCollection` 裁一半）；中：`boxplot(showfliers=False)`；右：`stripplot(size=4)` 或手抖 `scatter` | 同 x 偏移；n<5 不画小提琴（只 dot） |
| **Sankey / alluvial** | matplotlib 手绘：`PolyCollection` 贝塞尔带 + 左右柱 | 带宽=占比；标签放流带内/柱旁 |
| **bullet** | `barh` + `vlines(target)` + 判定文字（过/未过） | 实测条 2 色（过/未过），门槛黑竖标 |
| **beeswarm** | `seaborn.swarmplot` | n 大时用 raincloud |
| **waffle** | 方格 grid（10×10）每格一单位 | 只用于整数/百分比 |
| **ridgeline** | KDE 曲线逐行上移（或 `joypy`） | 同带宽；强调 1 行着色 |
| **hexbin / 2D density** | `hexbin(x,y,gridsize=...)` 或 `hist2d` + `sns.marginal` | 顺序色板，不用 rainbow |

> 3D：只对**真实三维数据**（点云、表面、误差体）渲染 3D 投影（见 3d-charts-recipes.md）。

## 3. 禁止清单（硬）

- ❌ 3D 柱 / 3D 饼 / 3D 面积（比较数量用）。
- ❌ 饼图、甜甜圈作主图（比较角度不可靠；最多作为「已用百分比」的小徽章）。
- ❌ bar + error bar 作为唯一的分布展示（Weissgerber 2015）。
- ❌ 双 Y 轴、rainbow/jet 色板、堆叠 >3 段、spaghetti 线。
- ❌ 「为立体而立体」的 2.5D 装饰（真 3D 才给点云）。
- ❌ 手写数字 / 手改 CSV 里的值（必须脚本算 + 断言）。

## 4. 验收（机械 + 人眼）

- 图脚本自带 assert（口径 + 派生值）；图 meta：`text_pt_min`、`style`、`key_numbers`。
- 人眼：① 一眼能读出结论句吗？② 值是「数出来的」还是「量出来的」？③ 分布/不确定可见吗？④ 有没有饼图/3D 柱/双轴/rainbow？⑤ 颜色含义是否全篇一致？
- 高级标准：**若把图换成普通条形图，信息是否有损失？** 没有损失 → 说明图型没选对。
