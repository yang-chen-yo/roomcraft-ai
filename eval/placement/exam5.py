"""Exam 5 (office) by question, run 1 -> results5/summary.json. EXAM=instructions5"""
import csv, json
from collections import defaultdict
from exam4 import w
from instructions5 import EXAM
from exam import R
from judge import Judge
from layout import load
from shapely import contains_xy
import judge as rules
j = Judge(load()); doable = json.loads((R / "feasible.json").read_text())
T = [r for r in csv.DictReader((R / "table.csv").open(encoding="utf-8-sig")) if r["run"] == "1"]
keys = {e[0]: f"{e[2]} {e[3][0]}" for e in EXAM}; t = lambda r, k: r[k] == "True"; out = {}
one = json.loads((R / "one_sentence.json").read_text())[0]
out["one_sentence"] = w(sum(bool(doable[e[0]]) and bool(j.score(e, r["answer"]).get("usable")) for e, r in zip(EXAM, one)), sum(map(bool, doable.values())))
for c in ("system", "unchecked"):
    rows = [r for r in T if r["condition"] == c]; can = [r for r in rows if t(r, "feasible")]; put = [r for r in rows if t(r, "placed")]; no = [r for r in rows if not t(r, "feasible")]
    oob = sup = 0
    for r in json.loads((R / f"{c}.json").read_text())[0]:
        if a := r["answer"]:
            x, y, z, yaw = a["pose"]; p = j.grid(a["asset"], yaw)[2][:, :2] + [x, y]; oob += contains_xy(j.room, p[:, 0], p[:, 1]).mean() < .99
            rules.TOUCH = .01; sup += j.judge(a["asset"], a["pose"])["balanced"]; rules.TOUCH = .05
    d = defaultdict(lambda: [0, 0])
    for r in can: d[keys[r["text"]]][1] += 1; d[keys[r["text"]]][0] += t(r, "usable")
    out[c] = dict(usable=w(sum(t(r, "usable") for r in can), len(can)), collision=w(sum(t(r, "collision") for r in put), len(put)), oob=w(oob, len(put)), sup=w(sup, len(put)),
                  unstable=sum(t(r, "floating") or t(r, "sunk") for r in put), not_placed_impossible=f'{sum(not t(r, "placed") for r in no)}/{len(no)}', by_task=dict(d),
                  failures=[(r["text"], "collision" if t(r, "collision") else r["why"] or "wrong place/support", r["through_wall"], r["hit_voxels"]) for r in can if not t(r, "usable")] if c == "system" else None)
(R / "summary.json").write_text(json.dumps(out, ensure_ascii=False, indent=1)); print(json.dumps(out, ensure_ascii=False, indent=0))
