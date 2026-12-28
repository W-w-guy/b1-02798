# 验收 rubric（24 条）

| 编号 | 类型 | 阈值 | 判定方法 | 是否 |
|---|---|---|---|---|
| Q-01 | 视觉 | 分级格 5 档颜色各不相同（取 5 个色值去重后 = 5） | 读 72 个 rect 的 fill 去重计数 | 是 |
| Q-02 | 视觉 | 分级格格宽 48、格高 38（相邻格不重叠） | 读相邻两格 x 差与 width | 是 |
| Q-03 | 视觉 | 图例 5 项且每项含档位名与区间数字 | 读 #legend 的 5 个子项文本 | 是 |
| Q-04 | 视觉 | 深色主题下 body 背景与浅色主题不同（2 个主题各读 1 次背景色） | 切主题后读 computedStyle.backgroundColor | 是 |
| Q-05 | 视觉 | 折线宽 2、柱段无描边重叠（可辨认） | 读 polyline stroke-width 与柱段数量 | 是 |
| Q-06 | 视觉 | 375px 视口 scrollWidth ≤ 375 | 设视口 375 读 scrollWidth | 是 |
| Q-07 | 功能 | 72 个格子的 data-value 与 data.json 逐格相等 | 把页面格子的 value 序列与 data.json 比对 | 是 |
| Q-08 | 功能 | 每格 fill 等于 gradeOf(value) 的颜色（5 档逐档查） | 按区间表独立算颜色再与 DOM 比 | 是 |
| Q-09 | 功能 | 堆叠柱 12 根、每根 6 段，共 72 段 | 数 #svgStack rect.seg 数量与分组 | 是 |
| Q-10 | 功能 | 柱段高度之和与当月总量成正比（12 个月里最大值那根柱最高，段高合计 72 段） | 读各柱段高度求和后比较 | 是 |
| Q-11 | 功能 | 月均折线 12 个点，值等于可见对象当月均值 | 读 circle[data-mean] 与独立算出的均值比 | 是 |
| Q-12 | 功能 | 悬停 1 个格子出现提示，含对象 · 月 · 数值 · 档位 4 处信息 | mouse.move 到格子上读 #tooltip 文本 | 是 |
| Q-13 | 功能 | 取消勾选一个对象后格子从 72 变 60 | 点复选框后数 rect.cell | 是 |
| Q-14 | 功能 | 排序切到年均从高到低，第 1 行对象名变最高那个 | 读第一个 data-row-label 文本 | 是 |
| Q-15 | 功能 | 排序切到年均从低到高，第 1 行对象名变最低那个 | 读第一个 data-row-label 文本 | 是 |
| Q-16 | 功能 | 主题切到深色后 html 的 data-theme = dark（1 个属性值） | 读 documentElement 的 data-theme | 是 |
| Q-17 | 功能 | 导出 CSV 的表头为 对象 + 12 个月，行数 = 可见对象数 | 点导出后读 #csvOut 行数与表头 | 是 |
| Q-18 | 功能 | 导出内容与 data.json 当前可见行逐字段相等（6 行 × 12 列逐格比） | 解析 #csvOut 与 data.json 比对 | 是 |
| Q-19 | 定量 | 格子总数 = 6 × 12 = 72（不多不少） | 数 rect.cell 数量 | 是 |
| Q-20 | 定量 | 堆叠柱段总数 = 12 × 6 = 72，月均点 = 12 | 数 rect.seg 与 circle[data-mean] | 是 |
| Q-21 | 定量 | 每档格子数与按 data.json 独立统计一致（5 档逐个比计数） | 对 5 档分别统计并比对计数 | 是 |
| Q-22 | 定量 | 外网请求数 = 0（只有 127.0.0.1） | 监听请求域名集合 | 是 |
| Q-23 | 定量 | 可交互时间 ≤ 2000 ms | 从 goto 到 72 格出现计时 | 是 |
| Q-24 | 定量 | transition-duration > 0 且 prefers-reduced-motion 有 1 条对应规则 | 读 rect.seg 的 transition-duration 与 styles 里的媒体查询 | 是 |
