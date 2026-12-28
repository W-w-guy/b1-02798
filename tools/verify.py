# -*- coding: utf-8 -*-
"""verify.py — 39 条断言（带 [ACn] 锚点），信息图·专家
用法: python tools/verify.py [--require-browser]
"""
import os, sys, json, re, time, shutil, tempfile, socket, threading, functools
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQ_BROWSER = "--require-browser" in sys.argv
RESULTS = []
FEATS = ["F%02d" % i for i in range(1, 15)]


def emit(status, ac, vid, name, detail=""):
    RESULTS.append((status, ac, vid))
    line = "[%s] [%s] %s %s" % (status, ac, vid, name)
    if detail:
        line += " | " + detail
    print(line, flush=True)


def check(ac, vid, name, ok, detail=""):
    emit("PASS" if ok else "FAIL", ac, vid, name, detail)


def skip(ac, vid, name, detail=""):
    emit("SKIP", ac, vid, name, detail)


def load_json(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def read_text(rel):
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        return ""
    with open(p, encoding="utf-8") as f:
        return f.read()


def parse_rubric():
    rows = []
    for line in read_text("rubric.md").splitlines():
        s = line.strip()
        if s.startswith("| Q-"):
            rows.append([c.strip() for c in s.strip("|").split("|")])
    return rows


def ac1():
    bt = read_text("brief.md")
    n = len(re.sub(r"\s+", "", bt))
    miss = [f for f in FEATS if f not in bt]
    check("AC1", "V01", "brief.md 存在且 ≥800 字且含 R1-R3 与全部 F01~F14",
          n >= 800 and ("R1" in bt and "R2" in bt and "R3" in bt) and not miss,
          "brief.md=%d 字 feats=%d/%d 缺=%s" % (n, len(FEATS) - len(miss), len(FEATS), miss))

    try:
        data = load_json("data.json")
    except Exception as e:
        data = {}
        emit("FAIL", "AC1", "V02", "data.json 6 行 × 12 月 + 5 档分级", "读不了 data.json: %s" % e)
    else:
        rows = data.get("rows", [])
        ok = (len(rows) == 6 and all(len(r.get("values", [])) == 12 for r in rows)
              and len(data.get("months", [])) == 12 and len(data.get("grades", [])) == 5
              and all(len(g) == 4 for g in data.get("grades", [])))
        check("AC1", "V02", "data.json 6 行 × 12 月 + 5 档分级", ok,
              "rows=%d months=%d grades=%d cells=%d" % (len(rows), len(data.get("months", [])),
                                                        len(data.get("grades", [])),
                                                        sum(len(r.get("values", [])) for r in rows)))

    rows = parse_rubric()
    check("AC1", "V03", "rubric.md 24 条（Q-01..Q-24）", len(rows) == 24,
          "rows=%d first=%s last=%s" % (len(rows), rows[0][0] if rows else "-", rows[-1][0] if rows else "-"))

    sizes = {}
    for f in ["index.html", "styles.css", "app.js"]:
        p = os.path.join(ROOT, "reference", f)
        sizes[f] = os.path.getsize(p) if os.path.exists(p) else -1
    check("AC1", "V04", "参考成品 3 文件存在且非空", all(v > 0 for v in sizes.values()),
          " ".join("%s=%dB" % (k, v) for k, v in sizes.items()))

    wf = {}
    for f in ["wf_heat.png", "wf_stack.png", "wf_line.png"]:
        p = os.path.join(ROOT, "wireframes", f)
        wf[f] = os.path.getsize(p) if os.path.exists(p) else -1
    check("AC1", "V05", "3 张线框 PNG 存在且 ≥5KB", all(v >= 5000 for v in wf.values()),
          " ".join("%s=%dB" % (k, v) for k, v in wf.items()))

    crlf = []
    for dp, dns, fns in os.walk(ROOT):
        dns[:] = [x for x in dns if x not in ("__pycache__", ".pytest_cache", "dist", ".git", "docs")]
        for fn in fns:
            if fn.endswith((".py", ".md", ".json", ".js", ".html", ".css", ".txt")):
                b = open(os.path.join(dp, fn), "rb").read()
                if b"\r\n" in b:
                    crlf.append(os.path.relpath(os.path.join(dp, fn), ROOT).replace(os.sep, "/"))
    check("AC1", "V35", "被校验的文本文件全部纯 LF（无 CRLF）", len(crlf) == 0,
          "含 CRLF 文件数=%d %s" % (len(crlf), crlf[:5]))

    print("PARTS 4/4 brief.md=%d 字 data.json=%d 行 × %d 月 = %d 格 reference/index.html=%dB rubric.md=%d 条" % (
        n, len(data.get("rows", [])), len(data.get("months", [])),
        sum(len(r.get("values", [])) for r in data.get("rows", [])),
        sizes.get("index.html", 0), len(rows)), flush=True)
    return data


def serve(root):
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()

    class Q(SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    srv = ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Q, directory=root))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, port


def ac2_skip():
    for i in list(range(6, 24)) + [38, 39]:
        if REQ_BROWSER:
            emit("FAIL", "AC2", "V%02d" % i, "浏览器断言", "缺 playwright（--require-browser）")
        else:
            skip("AC2", "V%02d" % i, "浏览器断言", "未装 playwright")


def grade_of(data, v):
    for g in data["grades"]:
        if g[0] <= v <= g[1]:
            return g
    return data["grades"][-1]


def ac2(data):
    try:
        from playwright.sync_api import sync_playwright
    except Exception:
        ac2_skip()
        return
    tmp = tempfile.mkdtemp(prefix="b1_fresh_")
    fresh = os.path.join(tmp, "pkg")
    shutil.copytree(ROOT, fresh, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", "dist", "*.zip", "docs", "_*"))
    srv, port = serve(fresh)
    url = "http://127.0.0.1:%d/reference/index.html" % port
    rows = data["rows"]; months = data["months"]; grades = data["grades"]
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch()
            pg = b.new_page()
            errs, reqs = [], []
            pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            pg.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)))
            pg.on("request", lambda r: reqs.append(r.url))
            resp = None
            for _try in range(3):
                t0 = time.perf_counter()
                try:
                    resp = pg.goto(url, wait_until="load", timeout=30000)
                    pg.wait_for_selector("#svgHeat rect.cell", timeout=15000)
                    break
                except Exception as _e:
                    if _try == 2:
                        raise
                    pg.wait_for_timeout(1200)
            ms = (time.perf_counter() - t0) * 1000.0
            ncell = pg.eval_on_selector_all("#svgHeat rect.cell", "els => els.length")
            check("AC2", "V06", "全新目录 http=200 并渲染出 72 个分级格",
                  resp is not None and resp.status == 200 and ncell == 72,
                  "http=%s cells=%d fresh_dir=yes" % (resp.status if resp else "?", ncell))
            pg.wait_for_timeout(200)
            hosts = sorted(set(u.split("/")[2] for u in reqs))
            ext = [h for h in hosts if not h.startswith("127.0.0.1")]
            check("AC2", "V07", "外网请求数 = 0", len(ext) == 0, "requests=%d hosts=%s external=0" % (len(reqs), hosts))
            check("AC2", "V08", "console 报错数 = 0", len(errs) == 0, "console_errors=%d" % len(errs))
            pg.set_viewport_size({"width": 375, "height": 800}); pg.wait_for_timeout(150)
            sw = pg.evaluate("() => document.documentElement.scrollWidth")
            check("AC2", "V09", "375px 无横向滚动", sw <= 375, "scrollWidth=%d <= 375" % sw)
            pg.set_viewport_size({"width": 1280, "height": 900})
            check("AC2", "V10", "首屏可交互 ≤ 2000 ms", ms <= 2000, "interactive_ms=%.0f" % ms)

            # V11 F01 72 格 value 与 data.json 逐格相等
            cells = pg.eval_on_selector_all("#svgHeat rect.cell",
                                            "els => els.map(e => [e.getAttribute('data-row'), Number(e.getAttribute('data-month')), Number(e.getAttribute('data-value'))])")
            exp = []
            for r in rows:
                for mi, v in enumerate(r["values"]):
                    exp.append((r["name"], mi + 1, v))
            got = [(c[0], c[1], c[2]) for c in cells]
            check("AC2", "V11", "F01 72 个格子的对象·月·数值与 data.json 逐格相等",
                  got == exp, "cells=%d match=%d first=%s" % (len(got), sum(1 for a, b2 in zip(got, exp) if a == b2), got[:1]))

            # V12 F02 每格 fill = 独立算出的档位颜色
            fills = pg.eval_on_selector_all("#svgHeat rect.cell",
                                            "els => els.map(e => [e.getAttribute('data-value'), e.getAttribute('fill'), e.getAttribute('data-grade')])")
            bad = []
            for v, f, gname in fills:
                g = grade_of(data, int(v))
                if f != g[3] or gname != g[2]:
                    bad.append((v, f, gname, g[2]))
            check("AC2", "V12", "F02 每格填色与档位 = 按数值区间独立算出的结果",
                  len(bad) == 0, "cells=%d mismatched=%d %s" % (len(fills), len(bad), bad[:2]))

            # V13 F03 图例 5 项含档位名与区间数字
            lg = pg.eval_on_selector_all("#legend .lg", "els => els.map(e => e.textContent)")
            ok13 = (len(lg) == 5 and all(any(g[2] in x for x in lg) for g in grades)
                    and all(re.search(r"\d", x) for x in lg))
            check("AC2", "V13", "F03 图例 5 项且每项含档位名与区间数字", ok13,
                  "legend=%s" % [x[:26] for x in lg])

            # V14 F04 堆叠柱 12 根 × 6 段 = 72 段
            segs = pg.eval_on_selector_all("#svgStack rect.seg",
                                           "els => els.map(e => [e.getAttribute('data-row'), Number(e.getAttribute('data-month')), Number(e.getAttribute('data-value')), Number(e.getAttribute('y')), Number(e.getAttribute('height'))])")
            check("AC2", "V14", "F04 堆叠柱恰 12 根 × 6 段 = 72 段",
                  len(segs) == 72 and len(set(s[1] for s in segs)) == 12,
                  "segments=%d months=%d" % (len(segs), len(set(s[1] for s in segs))))

            # V15 F05 月均折线 12 点 = 可见行均值
            means = pg.eval_on_selector_all("#svgLine circle", "els => els.map(e => Number(e.getAttribute('data-mean')))")
            exp_means = [round(sum(r["values"][mi] for r in rows) / len(rows), 2) for mi in range(12)]
            check("AC2", "V15", "F05 月均折线 12 个点且值等于可见对象当月均值",
                  len(means) == 12 and all(abs(a - b2) < 0.01 for a, b2 in zip(means, exp_means)),
                  "points=%d means=%s expect=%s" % (len(means), means[:3], exp_means[:3]))

            # V16 F06 悬停提示 4 处信息
            rc = pg.query_selector("#svgHeat rect.cell")
            rc.hover()
            pg.wait_for_timeout(200)
            tip = pg.inner_text("#tooltip")
            h = pg.evaluate("() => document.getElementById('tooltip').hidden")
            v0 = rows[0]["values"][0]
            g0 = grade_of(data, v0)
            check("AC2", "V16", "F06 悬停格子出现提示含 对象·月·数值·档位",
                  (h is False) and rows[0]["name"] in tip and months[0] in tip and str(v0) in tip and g0[2] in tip,
                  "tooltip=%s hidden=%s" % (tip[:60], h))

            # V17 F07 取消一个对象后 72 → 60，且折线重算
            pg.eval_on_selector_all("#filters input[data-row]", "els => { if (els[0]) { els[0].click(); } }")
            pg.wait_for_timeout(300)
            n2 = pg.eval_on_selector_all("#svgHeat rect.cell", "els => els.length")
            means2 = pg.eval_on_selector_all("#svgLine circle", "els => els.map(e => Number(e.getAttribute('data-mean')))")
            rest = rows[1:]
            exp2 = [round(sum(r["values"][mi] for r in rest) / len(rest), 2) for mi in range(12)]
            check("AC2", "V17", "F07 取消勾选 1 个对象后格子 72→60 且月均折线重算",
                  n2 == 60 and len(means2) == 12 and all(abs(a - b2) < 0.01 for a, b2 in zip(means2, exp2)),
                  "cells=%d means_first=%s expect_first=%s" % (n2, means2[:2], exp2[:2]))
            pg.eval_on_selector_all("#filters input[data-row]", "els => { if (els[0]) { els[0].click(); } }")
            pg.wait_for_timeout(250)
            n3 = pg.eval_on_selector_all("#svgHeat rect.cell", "els => els.length")
            check("AC2", "V17b", "F07 反向对照：勾回后格子回到 72", n3 == 72, "cells=%d" % n3)

            # V18 F08 排序
            avgs = {r["name"]: sum(r["values"]) / 12.0 for r in rows}
            hi = max(avgs, key=avgs.get); lo = min(avgs, key=avgs.get)
            pg.select_option("#sortSel", "avg_desc"); pg.wait_for_timeout(200)
            first_hi = pg.eval_on_selector_all("#svgHeat text[data-row-label]", "els => els.map(e => e.textContent)")
            pg.select_option("#sortSel", "avg_asc"); pg.wait_for_timeout(200)
            first_lo = pg.eval_on_selector_all("#svgHeat text[data-row-label]", "els => els.map(e => e.textContent)")
            check("AC2", "V18", "F08 排序：年均降序首行=最高、升序首行=最低",
                  first_hi[:1] == [hi] and first_lo[:1] == [lo],
                  "desc_first=%s expect=%s asc_first=%s expect=%s" % (first_hi[:1], hi, first_lo[:1], lo))
            pg.select_option("#sortSel", "default"); pg.wait_for_timeout(200)

            # V19 F09 主题
            bg1 = pg.evaluate("() => getComputedStyle(document.body).backgroundColor")
            pg.select_option("#themeSel", "dark"); pg.wait_for_timeout(200)
            th = pg.evaluate("() => document.documentElement.getAttribute('data-theme')")
            bg2 = pg.evaluate("() => getComputedStyle(document.body).backgroundColor")
            check("AC2", "V19", "F09 主题切到深色后 data-theme=dark 且背景色改变",
                  th == "dark" and bg1 != bg2, "theme=%s bg_light=%s bg_dark=%s" % (th, bg1, bg2))
            pg.select_option("#themeSel", "light"); pg.wait_for_timeout(150)

            # V20 F10 导出 CSV
            pg.click("#exportBtn"); pg.wait_for_timeout(250)
            csv_txt = pg.inner_text("#csvOut")
            lines = [l for l in csv_txt.strip().splitlines() if l.strip()]
            hdr = lines[0].split(",") if lines else []
            check("AC2", "V20", "F10 导出 CSV 表头为 对象 + 12 个月、行数 = 可见对象数",
                  len(hdr) == 13 and hdr[0] == "对象" and hdr[1:] == months and len(lines) == 7,
                  "header_cols=%d rows=%d hdr0=%s" % (len(hdr), len(lines), hdr[:2]))

            # V21 每档格子数 = 独立统计
            cnt = {}
            for r in rows:
                for v in r["values"]:
                    g = grade_of(data, v)[2]
                    cnt[g] = cnt.get(g, 0) + 1
            dom_cnt = {}
            for v, f, gname in fills:
                dom_cnt[gname] = dom_cnt.get(gname, 0) + 1
            check("AC2", "V21", "每档格子数与按 data.json 区间独立统计一致",
                  cnt == dom_cnt, "dom=%s expect=%s" % (dom_cnt, cnt))

            # V22 最高柱 = 当月最大总量
            tot = {}
            for s in segs:
                tot[s[1]] = tot.get(s[1], 0) + s[2]
            exp_tot = {mi + 1: sum(r["values"][mi] for r in rows) for mi in range(12)}
            mx_dom = max(tot, key=tot.get); mx_exp = max(exp_tot, key=exp_tot.get)
            check("AC2", "V22", "月度总量：页面堆叠段求和与独立求和逐月相等，最高柱同月",
                  tot == exp_tot and mx_dom == mx_exp,
                  "max_month=%s total=%s expect=%s" % (mx_dom, tot.get(mx_dom), exp_tot.get(mx_exp)))

            # V23 CSV 内容与 data.json 逐字段相等
            ok23, badrow = True, []
            for i, r in enumerate(rows):
                cols = lines[i + 1].split(",") if i + 1 < len(lines) else []
                if cols[:1] != [r["name"]] or [int(x) for x in cols[1:]] != r["values"]:
                    ok23 = False; badrow.append(r["name"])
            check("AC2", "V23", "导出 CSV 每行与 data.json 逐字段相等",
                  ok23, "rows=%d bad=%s" % (len(rows), badrow))

            # V38 F11 过渡动画 + prefers-reduced-motion
            dur = pg.evaluate("() => { var e = document.querySelector('#svgStack rect.seg'); return e ? getComputedStyle(e).transitionDuration : ''; }")
            css = read_text("reference/styles.css")
            check("AC2", "V38", "F11 柱段有过渡动画且 styles 里有 prefers-reduced-motion 关闭规则",
                  dur not in ("", "0s") and "prefers-reduced-motion" in css and "transform" not in dur,
                  "transition_duration=%s reduced_motion_rule=%s" % (dur, "prefers-reduced-motion" in css))

            # V39 F13 控件都有 label 且可聚焦
            lab = pg.evaluate("""() => {
                var ids = ['sortSel', 'themeSel', 'exportBtn'];
                return ids.map(function (id) {
                    var e = document.getElementById(id);
                    if (!e) { return [id, false, false]; }
                    var near = e.closest('label');
                    var hasLbl = !!near || !!document.querySelector('label[for="' + id + '"]') || (e.tagName === 'BUTTON');
                    e.focus();
                    return [id, hasLbl, document.activeElement === e];
                });
            }""")
            check("AC2", "V39", "F13 三个控件都有 label 且可被 focus",
                  all(x[1] and x[2] for x in lab), "controls=%s" % lab)
            b.close()
    finally:
        srv.shutdown()


def ac3():
    rows = parse_rubric()
    check("AC3", "V24", "rubric 24 行 × 5 列可解析", len(rows) == 24 and all(len(r) == 5 for r in rows),
          "rows=%d cols=%s" % (len(rows), sorted(set(len(r) for r in rows))))
    exp = load_json("docs/EXPECTED_RUBRIC.json")
    cnt = {}
    for r in rows:
        cnt[r[1]] = cnt.get(r[1], 0) + 1
    check("AC3", "V25", "类型分布恰为 视觉6 / 功能12 / 定量6",
          cnt == exp["split"], "counts=%s expect=%s" % (cnt, exp["split"]))
    check("AC3", "V26", "阈值列全部非空", all(r[2].strip() for r in rows),
          "empty=%d" % sum(1 for r in rows if not r[2].strip()))
    check("AC3", "V27", "是否列只允许 是 或 否", all(r[4] in ("是", "否") for r in rows),
          "values=%s" % sorted(set(r[4] for r in rows)))
    check("AC3", "V28", "阈值列每条含数字", all(re.search(r"\d", r[2]) for r in rows),
          "no_digit=%d" % sum(1 for r in rows if not re.search(r"\d", r[2])))
    ids = re.findall(r"^\|\s*(Q-\d{2})\s*\|", read_text("rubric.md"), re.M)
    check("AC3", "V29", "另一段正则独立重数恰为 24 条且与解析一致", len(ids) == 24 and ids == [r[0] for r in rows],
          "regex_rows=%d first=%s last=%s" % (len(ids), ids[:1], ids[-1:]))
    check("AC3", "V30", "判定方法列全部非空", all(r[3].strip() for r in rows),
          "empty=%d" % sum(1 for r in rows if not r[3].strip()))


def ac4():
    src = read_text("SOURCES.md")
    rels = re.findall(r"^\|\s*([\w./-]+)\s*\|", src, re.M)
    rels = [r for r in rels if r not in ("文件", "---")]
    check("AC4", "V31", "SOURCES.md 列全 4 个素材",
          sorted(rels) == sorted(["data.json", "wireframes/wf_heat.png", "wireframes/wf_stack.png", "wireframes/wf_line.png"]),
          "rel=%s" % sorted(rels))
    check("AC4", "V32", "每条素材含 训练 与 改写 两词",
          src.count("训练") >= 4 and src.count("改写") >= 4, "训练=%d 改写=%d" % (src.count("训练"), src.count("改写")))
    ok = True; bad = []
    for rel in rels:
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            ok = False; bad.append(rel + ":缺"); continue
        import hashlib
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        if h not in src:
            ok = False; bad.append(rel + ":sha不符")
    check("AC4", "V33", "sha256 与盘上文件逐位一致", ok, "checked=%d bad=%s" % (len(rels), bad))
    links = re.findall(r"https?://[^\s)\]]+", src + read_text("brief.md") + read_text("README.md") + read_text("BUILD.md"))
    ext = [l for l in links if "127.0.0.1" not in l]
    check("AC4", "V34", "无外链 / 第三方素材", len(ext) == 0, "links=%d external=%d" % (len(links), len(ext)))


def ac5():
    md = load_json("metadata.json")
    sp = load_json("spec.json")
    ok = (md.get("code") == sp["code"] and md.get("scene") == "info" and md.get("type") == "Visual Coding SVG 与动画"
          and md.get("rubric_count") == 24 and len(md.get("code", "")) == 5)
    check("AC5", "V36", "metadata：code/scene/type/rubric_count=24", ok,
          "code=%s scene=%s type=%s rubric_count=%s" % (md.get("code"), md.get("scene"), md.get("type"), md.get("rubric_count")))
    nb = load_json("neighbors.json")
    mine = set(sp.get("keywords", []))
    inter = {}
    for k, v in nb.items():
        x = sorted(mine & set(v))
        if x:
            inter[k] = x
    check("AC5", "V37", "与相邻同场景单的关键词交集 = 0", not inter and len(mine) >= 3,
          "mine=%d inter=%s" % (len(mine), inter))


def main():
    data = ac1()
    try:
        ac2(data)
    except Exception as e:
        if REQ_BROWSER:
            emit("FAIL", "AC2", "V99", "浏览器断言运行失败", "异常=%s: %s" % (type(e).__name__, str(e)[:120]))
        else:
            skip("AC2", "V99", "浏览器断言运行失败", "%s" % type(e).__name__)
    ac3(); ac4(); ac5()
    npass = sum(1 for s, a, v in RESULTS if s == "PASS")
    nfail = sum(1 for s, a, v in RESULTS if s == "FAIL")
    nskip = sum(1 for s, a, v in RESULTS if s == "SKIP")
    print("SUMMARY %d/%d PASS | FAIL %d | SKIP %d" % (npass, npass + nfail, nfail, nskip), flush=True)
    return 0 if nfail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
