# 港口货物吞吐量信息图（信息图 · 专家 · #02798）

Visual Coding 造题一件：**原始需求 / 输入素材 / 参考成品 / 验收 rubric** 四部分齐全。

- `brief.md` —— 原始需求（R1→R3 三轮演进，14 个功能点 F01~F14）
- `data.json` —— 输入素材：6 个对象 × 12 个月 + 5 档分级表
- `wireframes/` —— 3 张线框 PNG（分级格 / 堆叠柱 / 折线）
- `reference/` —— 参考成品（index.html + styles.css + app.js，零第三方前端库）
- `rubric.md` —— 24 条 rubric（视觉 6 / 功能 12 / 定量 6）
- `SOURCES.md` —— 素材来源与授权（覆盖训练并允许改写）
- `tools/verify.py` —— 断言（每条带 [ACn] 锚点）

## 起服务

    cd 包根目录 && python -m http.server 8000
    浏览器打开 http://127.0.0.1:8000/reference/index.html

## 复跑自检

    python tools/verify.py --require-browser
    python -m pytest tests -q
    python tools/mutate.py
    python tools/inject.py
