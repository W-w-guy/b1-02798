# -*- coding: utf-8 -*-
"""mutate.py — 6 处变异：改坏引擎后 verify 必须变红（临时副本，不动交付树）
用法: python tools/mutate.py
"""
import os, sys, json, shutil, tempfile, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MUT = [
    ("M01", "reference/app.js",
     "    for (var i = 0; i < g.length; i++) { if (v >= g[i][0] && v <= g[i][1]) { return g[i]; } }",
     "    for (var i = 0; i < g.length; i++) { if (v >= g[i][0] && v <= g[i][1]) { return g[0]; } }",
     "所有格子都按第一档着色 -> V12 必红"),
    ("M02", "reference/app.js",
     '      r.values.forEach(function (v, mi) {',
     '      r.values.slice(0, 11).forEach(function (v, mi) {',
     "分级格每行只画 11 个月（66 格）-> V11 必红"),
    ("M03", "reference/app.js",
     "      return rows.reduce(function (s, r) { return s + r.values[mi]; }, 0) / rows.length;",
     "      return rows.reduce(function (s, r) { return s + r.values[mi]; }, 0) / 12;",
     "月均折线用了固定除数 12 而不是可见行数 -> V15 必红"),
    ("M04", "reference/app.js",
     '    var out = ["对象," + DATA.months.join(",")];',
     '    var out = ["对象," + DATA.months.slice(0, 11).join(",")];',
     "导出 CSV 表头少一列 -> V20 必红"),
    ("M05", "reference/app.js",
     '      rows.sort(function (a, b) { return avg(b) - avg(a); });',
     '      rows.sort(function (a, b) { return avg(a) - avg(b); });',
     "年均降序写反 -> V18 必红"),
    ("M06", "reference/app.js",
     "        if (this.checked) { delete state.hidden[r.name]; } else { state.hidden[r.name] = true; }",
     "        if (this.checked) { delete state.hidden[r.name]; } else { }",
     "取消勾选不生效 -> V17 必红"),
]


def run_verify(dst):
    r = subprocess.run([sys.executable, os.path.join(dst, "tools", "verify.py")], cwd=dst,
                       capture_output=True, text=True, encoding="utf-8", timeout=600)
    return r.returncode, r.stdout


def main():
    caught = missed = invalid = 0
    for mid, rel, old, new, desc in MUT:
        tmp = tempfile.mkdtemp(prefix="b1_mut_")
        dst = os.path.join(tmp, "pkg")
        shutil.copytree(ROOT, dst, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", "dist", "*.zip", "_*"))
        p = os.path.join(dst, rel)
        src = open(p, encoding="utf-8").read()
        if old not in src:
            invalid += 1
            print("[INVALID] %s 锚点没命中: %s" % (mid, rel), flush=True)
            continue
        src = src.replace(old, new, 1)
        open(p, "w", encoding="utf-8", newline="\n").write(src)
        rc, out = run_verify(dst)
        fails = [l for l in out.splitlines() if l.startswith("[FAIL]")]
        if rc != 0 and fails:
            caught += 1
            print("[CAUGHT ] %s %s | %s | %d 条 FAIL: %s" % (mid, desc, rel, len(fails), fails[0][:120]), flush=True)
        else:
            missed += 1
            print("[MISSED ] %s %s | rc=%s" % (mid, desc, rc), flush=True)
    print("MUTATION 抓到 %d/%d（每条 [CAUGHT] = 故意改坏后 verify 正确地变红；看的是 MISSED 与 INVALID 是否为 0）" % (caught, len(MUT)), flush=True)
    print("CAUGHT %d / MISSED %d / INVALID %d" % (caught, missed, invalid), flush=True)
    return 0 if (caught == len(MUT) and invalid == 0) else 1


if __name__ == "__main__":
    sys.exit(main())
