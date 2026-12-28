# 验收说明（ACCEPTANCE）

订单编号：11809 · 题号 #02798 · 信息图 · Visual Coding SVG 与动画 · 专家

【验收证据（四元组）】

AC1 原文：一道完整的「信息图·Visual Coding SVG 与动画·专家」题：原始需求、输入素材、参考成品、rubric 四部分齐全，放一个目录/仓库。
判定方式：一道完整的「信息图·Visual Coding SVG 与动画·专家」题：原始需求、输入素材、参考成品、rubric 四部分齐全，放一个目录/仓库。 —— 路径一：对交付目录逐项断言 brief.md ≥800 字（含 R1→R3 与 F01~F14 逐条在文中）、data.json 6 行 × 12 月 = 72 格 + 5 档分级（每档 4 字段）、rubric.md 24 条 Q-01..Q-24、reference/ 3 个文件非空、wireframes/ 3 张 PNG ≥5KB；路径二：把包复制到全新临时目录起服务复读同一批四部分（磁盘清单与起服务后的复读是两条各自独立的依据）。压边界：brief 下限 800 字、data 恰 6 行 × 12 月 = 72 格、分级恰 5 档、rubric 恰 24 条、单张 PNG 下限 5120 字节、文本文件含 CRLF 的数量上限 0。反向对照：删 rubric.md 必须报 V03 红、data.json 删 values 必须报 V02 红——若删了还全绿，说明断言没咬住。反证：注入 I01（删 rubric.md）与 I02（删 values 字段）必须变红。逐对象：brief/data/rubric/reference/wireframes 五类逐个打印字数、条数、字节数。
复核命令：python tools/verify.py    # 39 条断言，逐条 [ACn] 锚点
实际输出原文：
[PASS] [AC1] V01 brief.md 存在且 ≥800 字且含 R1-R3 与全部 F01~F14 | brief.md=1513 字 feats=14/14 缺=[]
[PASS] [AC1] V02 data.json 6 行 × 12 月 + 5 档分级 | rows=6 months=12 grades=5 cells=72
[PASS] [AC1] V03 rubric.md 24 条（Q-01..Q-24） | rows=24 first=Q-01 last=Q-24
[PASS] [AC1] V04 参考成品 3 文件存在且非空 | index.html=1716B styles.css=1732B app.js=6866B
[PASS] [AC1] V05 3 张线框 PNG 存在且 ≥5KB | wf_heat.png=23978B wf_stack.png=12046B wf_line.png=18558B
[PASS] [AC1] V35 被校验的文本文件全部纯 LF（无 CRLF） | 含 CRLF 文件数=0 []

AC2 原文：参考成品能在干净环境启动运行，与原始需求逐条对应，达可交付水准。
判定方式：参考成品能在干净环境启动运行，与原始需求逐条对应，达可交付水准。 —— 路径一：把包复制到全新临时目录起 http 服务（python3 标准库），Playwright 真开浏览器读 DOM：http=200 且 72 个分级格、外网请求 0（只有 127.0.0.1）、console 报错 0、375px 视口 scrollWidth ≤ 375、可交互 ≤2000ms，再按 brief.md 的 F01~F14 逐条真点；路径二：期望值全由 data.json 独立算出（72 格的档位颜色、12 个月的堆叠总量、12 个点的可见行均值、导出 CSV 逐字段），与浏览器 DOM 的 fill / data-value / data-mean / #csvOut 比对（data.json 与浏览器 DOM 是两条各自独立的依据）。压边界：scrollWidth 上限 375、可交互上限 2000ms、格子恰 72（不是 71 或 73）、取消 1 个对象后恰 60 格、导出 CSV 表头恰 13 列、柱段恰 72 段。反向对照：取消勾选后格子必须从 72 变 60、勾回必须回到 72，否则「一律显示 60 格」也能让计数断言全绿；月均折线隐藏一行后必须重算（不只是格子变）。反证：变异 M01（所有格按第一档着色）必红 V12、M02（只画 11 个月）必红 V11、M03（均值除数固定 12）必红 V15、M05（降序写反）必红 V18。逐对象：72 格逐个打印对象·月·数值·档位，12 个月逐个打印总量。
复核命令：python tools/verify.py    # 39 条断言，逐条 [ACn] 锚点
实际输出原文：
[PASS] [AC2] V06 全新目录 http=200 并渲染出 72 个分级格 | http=200 cells=72 fresh_dir=yes
[PASS] [AC2] V07 外网请求数 = 0 | requests=4 hosts=['127.0.0.1:52208'] external=0
[PASS] [AC2] V08 console 报错数 = 0 | console_errors=0
[PASS] [AC2] V09 375px 无横向滚动 | scrollWidth=375 <= 375
[PASS] [AC2] V10 首屏可交互 ≤ 2000 ms | interactive_ms=318
[PASS] [AC2] V11 F01 72 个格子的对象·月·数值与 data.json 逐格相等 | cells=72 match=72 first=[('煤炭', 1, 420)]
[PASS] [AC2] V12 F02 每格填色与档位 = 按数值区间独立算出的结果 | cells=72 mismatched=0 []
[PASS] [AC2] V13 F03 图例 5 项且每项含档位名与区间数字 | legend=['低 0~180', '中低 181~260', '中 261~340', '较高 341~420', '高 421~600']
[PASS] [AC2] V14 F04 堆叠柱恰 12 根 × 6 段 = 72 段 | segments=72 months=12
[PASS] [AC2] V15 F05 月均折线 12 个点且值等于可见对象当月均值 | points=12 means=[308.33, 285, 288.33] expect=[308.33, 285.0, 288.33]
[PASS] [AC2] V16 F06 悬停格子出现提示含 对象·月·数值·档位 | tooltip=煤炭 · 1月 · 420 万吨 · 较高 hidden=False
[PASS] [AC2] V17 F07 取消勾选 1 个对象后格子 72→60 且月均折线重算 | cells=60 means_first=[286, 266] expect_first=[286.0, 266.0]
[PASS] [AC2] V17b F07 反向对照：勾回后格子回到 72 | cells=72
[PASS] [AC2] V18 F08 排序：年均降序首行=最高、升序首行=最低 | desc_first=['矿石'] expect=矿石 asc_first=['粮食'] expect=粮食
[PASS] [AC2] V19 F09 主题切到深色后 data-theme=dark 且背景色改变 | theme=dark bg_light=rgb(246, 248, 250) bg_dark=rgb(18, 22, 28)
[PASS] [AC2] V20 F10 导出 CSV 表头为 对象 + 12 个月、行数 = 可见对象数 | header_cols=13 rows=7 hdr0=['对象', '1月']
[PASS] [AC2] V21 每档格子数与按 data.json 区间独立统计一致 | dom={'较高': 12, '高': 16, '中': 16, '低': 8, '中低': 20} expect={'较高': 12, '高': 16, '中': 16, '低': 8, '中低': 20}
[PASS] [AC2] V22 月度总量：页面堆叠段求和与独立求和逐月相等，最高柱同月 | max_month=8 total=2150 expect=2150
[PASS] [AC2] V23 导出 CSV 每行与 data.json 逐字段相等 | rows=6 bad=[]
[PASS] [AC2] V38 F11 柱段有过渡动画且 styles 里有 prefers-reduced-motion 关闭规则 | transition_duration=0.5s, 0.5s reduced_motion_rule=True
[PASS] [AC2] V39 F13 三个控件都有 label 且可被 focus | controls=[['sortSel', True, True], ['themeSel', True, True], ['exportBtn', True, True]]

AC3 原文：rubric 对视觉、功能、定量结果各有可判定（是/否）的达标条件。
判定方式：rubric 对视觉、功能、定量结果各有可判定（是/否）的达标条件。 —— 路径一：解析 rubric.md 表格 24 行 × 5 列（编号/类型/阈值/判定方法/是否）；路径二：与包内独立的手写期望常量 docs/EXPECTED_RUBRIC.json（行数 24 与 视觉6/功能12/定量6 的字面量，不由 rubric.md 生成）逐条比对——一条从 rubric.md 解析得到，一条由手写常量给出，是两条各自独立的依据。压边界：行数恰 24、类型分布恰 视觉 6 / 功能 12 / 定量 6、是否列只允许「是」或「否」、阈值列每条必须含数字。反向对照：把某条的是否列写成「或许」必须报 V27 红；把阈值列的数字删掉必须报 V28 红——否则「恒判是」也能过。反证：注入 I01（删 rubric.md）必须报 V03/V24 红。逐对象：24 条 Q-01..Q-24 逐行打印类型与阈值。
复核命令：python tools/verify.py    # 39 条断言，逐条 [ACn] 锚点
实际输出原文：
[PASS] [AC3] V24 rubric 24 行 × 5 列可解析 | rows=24 cols=[5]
[PASS] [AC3] V25 类型分布恰为 视觉6 / 功能12 / 定量6 | counts={'视觉': 6, '功能': 12, '定量': 6} expect={'视觉': 6, '功能': 12, '定量': 6}
[PASS] [AC3] V26 阈值列全部非空 | empty=0
[PASS] [AC3] V27 是否列只允许 是 或 否 | values=['是']
[PASS] [AC3] V28 阈值列每条含数字 | no_digit=0
[PASS] [AC3] V29 另一段正则独立重数恰为 24 条且与解析一致 | regex_rows=24 first=['Q-01'] last=['Q-24']
[PASS] [AC3] V30 判定方法列全部非空 | empty=0

AC4 原文：附素材来源与授权说明（覆盖训练并允许改写）。
判定方式：附素材来源与授权说明（覆盖训练并允许改写）。 —— 路径一：SOURCES.md 逐条列 4 个素材（data.json + 3 张线框 PNG），每条含「训练」与「改写」两词，对 4 个文件重算 sha256 与文档里记的逐位比对；路径二：正则扫 SOURCES.md/brief.md/README.md/BUILD.md 的外链，除 127.0.0.1 本机地址外必须为 0（文档声明与磁盘文件哈希是两条各自独立的依据）。压边界：素材恰为 4 个、授权两词在文档里各出现 ≥4 次、sha256 恰 64 位十六进制逐位相等、外部链接上限 0。反向对照：改掉一位 sha 必须报 V33 红；加一条外链必须报 V34 红。反证：注入 I03（SOURCES.md 改一位 sha）必须报 V33 红。逐对象：4 个素材逐个打印文件名与哈希比对结果。
复核命令：python tools/verify.py    # 39 条断言，逐条 [ACn] 锚点
实际输出原文：
[PASS] [AC4] V31 SOURCES.md 列全 4 个素材 | rel=['data.json', 'wireframes/wf_heat.png', 'wireframes/wf_line.png', 'wireframes/wf_stack.png']
[PASS] [AC4] V32 每条素材含 训练 与 改写 两词 | 训练=5 改写=5
[PASS] [AC4] V33 sha256 与盘上文件逐位一致 | checked=4 bad=[]
[PASS] [AC4] V34 无外链 / 第三方素材 | links=2 external=0

AC5 原文：属指定场景与题型，不与其他单重复。
判定方式：属指定场景与题型，不与其他单重复。 —— 路径一：metadata.json 断言 code=02798（五位前导零原样）、scene=info、type=Visual Coding SVG 与动画、rubric_count=24；路径二：本单关键词集合与 neighbors.json 里其余同场景单的关键词集合求交集，必须为空（metadata.json 与 neighbors.json 是两条各自独立的依据）。压边界：code 必须五位且前导零不能丢、keywords ≥3 个、交集上限 0。反向对照：把 scene 改成别的词必须报 V36 红；把关键词写成与邻单相同必须报 V37 红。逐对象：场景 / 题型 / 题号 / 关键词交集 四项逐个打印。
复核命令：python tools/verify.py    # 39 条断言，逐条 [ACn] 锚点
实际输出原文：
[PASS] [AC5] V36 metadata：code/scene/type/rubric_count=24 | code=02798 scene=info type=Visual Coding SVG 与动画 rubric_count=24
[PASS] [AC5] V37 与相邻同场景单的关键词交集 = 0 | mine=6 inter={}

