# -*- coding: utf-8 -*-
"""gen.py — 从 spec.json 生成 data.json（幂等）"""
import os, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    sp = json.load(open(os.path.join(ROOT, "spec.json"), encoding="utf-8"))
    rows = []
    for i, name in enumerate(sp["rows"]):
        rows.append({"name": name, "code": sp["prefix"] + str(101 + i), "values": sp["values"][i]})
    data = {"unit": sp["unit"], "months": sp["months"], "grades": sp["grades"], "rows": rows}
    with open(os.path.join(ROOT, "data.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    print("gen: data.json rows=%d months=%d cells=%d" % (len(rows), len(sp["months"]), sum(len(r["values"]) for r in rows)))


if __name__ == "__main__":
    main()
