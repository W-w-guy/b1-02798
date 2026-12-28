# -*- coding: utf-8 -*-
"""pytest — 交付件自检（读包内文件，不 import 引擎）"""
import os, sys, json, re, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEATS = ["F%02d" % i for i in range(1, 15)]


def rd(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def jd(rel):
    return json.loads(rd(rel))


def sp():
    return jd("spec.json")


def test_brief_three_rounds_and_features():
    t = rd("brief.md")
    assert "R1" in t and "R2" in t and "R3" in t
    for f in FEATS:
        assert f in t, "缺功能点 %s" % f
    assert len(re.sub(r"\s+", "", t)) >= 800


def test_data_schema():
    s = sp(); d = jd("data.json")
    assert len(d["rows"]) == 6
    assert len(d["months"]) == 12
    assert len(d["grades"]) == 5 and all(len(g) == 4 for g in d["grades"])
    assert all(len(r["values"]) == 12 for r in d["rows"])
    cells = [v for r in d["rows"] for v in r["values"]]
    assert len(cells) == 72
    assert all(isinstance(v, int) for v in cells)
    # 每一档至少有一格落在区间内（否则图例有死档）
    for g in d["grades"]:
        assert sum(1 for v in cells if g[0] <= v <= g[1]) >= 1, g
    assert len(set(r["name"] for r in d["rows"])) == 6


def test_rubric():
    rows = []
    for line in rd("rubric.md").splitlines():
        t = line.strip()
        if t.startswith("| Q-"):
            rows.append([c.strip() for c in t.strip("|").split("|")])
    assert len(rows) == 24
    kinds = {}
    for r in rows:
        kinds[r[1]] = kinds.get(r[1], 0) + 1
    assert kinds == {"视觉": 6, "功能": 12, "定量": 6}
    for r in rows:
        assert r[4] in ("是", "否"), r
        assert re.search(r"\d", r[2]), r
        assert r[3].strip(), r


def test_reference_files_present():
    for f in ["index.html", "styles.css", "app.js"]:
        assert os.path.getsize(os.path.join(ROOT, "reference", f)) > 0, f


def test_wireframes_present():
    for f in ["wf_heat.png", "wf_stack.png", "wf_line.png"]:
        assert os.path.getsize(os.path.join(ROOT, "wireframes", f)) >= 5000, f


def test_sources_sha_matches_disk():
    src = rd("SOURCES.md")
    rels = [r for r in re.findall(r"^\|\s*([\w./-]+)\s*\|", src, re.M) if r not in ("文件", "---")]
    assert sorted(rels) == sorted(["data.json", "wireframes/wf_heat.png", "wireframes/wf_stack.png", "wireframes/wf_line.png"])
    for rel in rels:
        h = hashlib.sha256(open(os.path.join(ROOT, rel), "rb").read()).hexdigest()
        assert h in src, rel
    assert src.count("训练") >= 4 and src.count("改写") >= 4


def test_no_crlf_in_checked_text_files():
    bad = []
    for dp, dns, fns in os.walk(ROOT):
        dns[:] = [x for x in dns if x not in ("__pycache__", ".pytest_cache", "dist", ".git", "docs")]
        for fn in fns:
            if fn.endswith((".py", ".md", ".json", ".js", ".html", ".css", ".txt")):
                b = open(os.path.join(dp, fn), "rb").read()
                if b"\r\n" in b:
                    bad.append(fn)
    assert bad == [], bad


def test_metadata_and_neighbors():
    md = jd("metadata.json"); s = sp(); nb = jd("neighbors.json")
    assert md["code"] == s["code"] and len(md["code"]) == 5
    assert md["scene"] == "info" and md["type"] == "Visual Coding SVG 与动画" and md["rubric_count"] == 24
    assert len(s["keywords"]) >= 3
    for k, v in nb.items():
        assert not (set(s["keywords"]) & set(v)), (k, set(s["keywords"]) & set(v))


def test_gen_is_idempotent():
    import subprocess
    p = os.path.join(ROOT, "data.json")
    before = hashlib.sha256(open(p, "rb").read()).hexdigest()
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "gen.py")], cwd=ROOT,
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    after = hashlib.sha256(open(p, "rb").read()).hexdigest()
    assert before == after, "gen.py 重跑后 data.json 字节变了"


def test_reduced_motion_rule_present():
    css = rd("reference/styles.css")
    assert "prefers-reduced-motion" in css
    assert "transition" in css


def test_pack_skips_private_and_docs_in_sums():
    pk = rd("tools/pack.py")
    assert '"docs"' in pk and 'startswith("_")' in pk
    assert "SHA256SUMS" in pk
