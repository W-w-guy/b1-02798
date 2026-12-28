# 验证矩阵（AC → 断言编号 → 硬阈值 → 复核命令）

| AC | 断言编号 | 硬阈值 | 复核命令 |
|---|---|---|---|
| AC1 | V01 V02 V03 V04 V05 V35 | brief ≥800 字；data 6×12=72 格 + 5 档；rubric 24 行；reference 3 文件非空；PNG ≥5KB；文本纯 LF | python tools/verify.py |
| AC2 | V06 V07 V08 V09 V10 V11 V12 V13 V14 V15 V16 V17 V17b V18 V19 V20 V21 V22 V23 V38 V39 | http=200；外网 0；console 0；scrollWidth≤375；可交互≤2000ms；F01~F14 逐条 | python tools/verify.py |
| AC3 | V24 V25 V26 V27 V28 V29 V30 | 24 行×5 列；视觉6/功能12/定量6；阈值含数字；是/否；另一正则同数 | python tools/verify.py |
| AC4 | V31 V32 V33 V34 | 4 素材全列；含训练+改写；sha256 逐位；外部链接 0 | python tools/verify.py |
| AC5 | V36 V37 | code/scene/type/24；与相邻单关键词交集=0 | python tools/verify.py |

## 变异与注入（故意改坏 → 必须变红）

| 编号 | 改坏什么 | 预期结果 |
|---|---|---|
| M01 | app.js gradeOf 恒返回第一档 | V12 必红 |
| M02 | app.js 分级格只画 11 个月（66 格） | V11 必红 |
| M03 | app.js 月均折线除数固定 12 | V15 必红 |
| M04 | app.js 导出 CSV 表头少一列 | V20 必红 |
| M05 | app.js 年均降序写反 | V18 必红 |
| M06 | app.js 取消勾选不生效 | V17 必红 |
| I01 | 删 rubric.md | V03 必红 |
| I02 | data.json 删 values 字段 | V02 必红 |
| I03 | SOURCES.md 改一位 sha256 | V33 必红 |
| I04 | 删一张线框 PNG | V05 必红 |
| I05 | README.md 写成 CRLF 字节 | V35 必红 |

## 判据有判别力（正向自证）

- V11/V12/V15/V21/V22/V23 的期望值全部由 data.json 独立算出，与浏览器 DOM 的 data-value / fill / data-mean / #csvOut 比对（两路不同源）
- V17 有反向对照 V17b：取消勾选 72→60，勾回必须回到 72（否则「一直显示 60 格」也能过）
- V16 悬停提示要求四处信息（对象·月·数值·档位）同时出现，缺一不算通过
- V12 逐格比对 fill 与 data-grade，与 gradeOf 的实现路径无关（独立按区间表重算）
