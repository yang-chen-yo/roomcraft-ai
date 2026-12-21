"""Exam 4 by question (run 1): scores with 95% Wilson intervals, by relation, size and novelty, and why it failed. -> results4/summary.json"""
import csv, json
from collections import Counter, defaultdict
from math import sqrt
from pathlib import Path
import instructions, instructions2, instructions3
from instructions4 import EXAM
from layout import load
H = Path(__file__).parent
def w(k, n, z=1.96):
    p = k/n; d = 1+z*z/n; c = p+z*z/2/n; h = z*sqrt(p*(1-p)/n+z*z/4/n/n)
    return f"{k}/{n} = {100*k/n:.0f}% [{100*(c-h)/d:.0f}, {100*(c+h)/d:.0f}]"


def main():
    cat = {o["id"]: o["category"] for o in load()["objects"]}
    T = [r for r in csv.DictReader((H/"results4/table.csv").open(encoding="utf-8-sig")) if r["run"] == "1"]
    S = {c: {r["text"]: r for r in T if r["condition"] == c} for c in ("system", "unchecked")}
    run = {r["text"]: r for r in json.loads((H/"results4/system.json").read_text())[0]}
    t = lambda r, k: r[k] == "True"
    dev = {(i, e[2], f) for e in instructions.EXAM for i in e[1] for f in e[3]}
    old = dev | {(i, e[2], f) for m in (instructions2, instructions3) for e in m.EXAM for i in e[1] for f in e[3]}
    keys = {e[0]: (e[1][0], e[2], e[3][0]) for e in EXAM}
    out = {}
    for c, rows in S.items():
        can = [r for r in rows.values() if t(r, "feasible")]; put = [r for r in rows.values() if t(r, "placed")]; no = [r for r in rows.values() if not t(r, "feasible")]
        out[c] = dict(usable=w(sum(t(r, "usable") for r in can), len(can)), collision=w(sum(t(r, "collision") for r in put), len(put)), unstable=w(sum(t(r, "floating") or t(r, "sunk") for r in put), len(put)),
                      wall=w(sum(t(r, "through_wall") for r in put), len(put)), placed_impossible=sum(t(r, "placed") for r in no), impossible=len(no), usable_of_placed=f'{sum(t(r,"usable") for r in put)}/{len(put)}')
        for name, g in (("relation", lambda k: k[1]), ("furniture", lambda k: k[0]), ("reference", lambda k: k[2]), ("in_dev", lambda k: k in dev), ("seen_before", lambda k: k in old)):
            d = defaultdict(lambda: [0, 0])
            for r in can: d[str(g(keys[r["text"]]))][1] += 1; d[str(g(keys[r["text"]]))][0] += t(r, "usable")
            out[c][name] = dict(d)
    fail = []
    for text, r in S["system"].items():
        if t(r, "feasible") and not t(r, "usable"):
            a = run[text].get("action"); fail.append([text, *keys[text], "collision" if t(r, "placed") else "no spot" if r["why"] == "no_verified_pose" else "not placed: " + r["why"]])
    def got(text):
        a = run[text].get("action"); i, rel, f = keys[text]
        return bool(a and a["asset"] == i and a["relation"] == rel and {cat[x["id"]] if x["kind"] == "object" else x["kind"] for x in a["targets"]} == {f})
    out["understood"] = w(sum(map(got, run)), 100); out["misunderstood"] = [(x, run[x].get("action"), run[x].get("why")) for x in run if not got(x)]
    out["failures"] = fail; out["why"] = Counter(f[4] if f[4] in ("collision", "no spot") else "not understood/asked" for f in fail)
    (H/"results4/summary.json").write_text(json.dumps(out, ensure_ascii=False, indent=1)); print(json.dumps(out, ensure_ascii=False, indent=0))


if __name__ == "__main__":
    main()
