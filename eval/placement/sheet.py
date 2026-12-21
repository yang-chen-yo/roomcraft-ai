"""Every question with its answer key and what the system did in each run -> questions.csv, and the
scores by question (runs of one question are not independent), with 95% Wilson intervals."""
import csv, json
from collections import Counter
from math import sqrt
from pathlib import Path
import instructions, instructions2, instructions3
from layout import load
HERE = Path(__file__).resolve().parent
ITEM = dict(dog="狗", shark="鯊魚", single_chair="單椅", office_chair="辦公椅", table_set="一桌四椅", white_bed="白色床", wood_bed="木床", white_wardrobe="白色衣櫃", wood_wardrobe="木衣櫃")
REL = dict(next_to="旁邊", on="上面", under="底下")
REF = dict(bed="床", desk="書桌", wall="牆", window="窗戶", bookcase="書櫃", nightstand="床頭櫃", chair="椅子", carpet="地毯", curtain="窗簾", painting="掛畫")
cat = {o["id"]: o["category"] for o in load()["objects"]}


def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = p + z * z / 2 / n; h = z * sqrt(p * (1 - p) / n + z * z / 4 / n / n)
    return f"{k}/{n} = {100 * k / n:.0f}% [{100 * (c - h) / d:.0f}, {100 * (c + h) / d:.0f}]"


rows, seen = [], []
for no, (m, d) in enumerate(((instructions, "results"), (instructions2, "results2"), (instructions3, "results3")), 1):
    doable = json.loads((HERE / d / "feasible.json").read_text())
    table = list(csv.DictReader((HERE / d / "table.csv").open(encoding="utf-8-sig")))
    runs = json.loads((HERE / d / "system.json").read_text())
    n = {}
    for i, (text, items, rel, refs) in enumerate(m.EXAM, 1):
        mine = {c: [r for r in table if r["condition"] == c and r["text"] == text] for c in ("system", "unchecked")}
        understood = 0
        for run in runs:
            a = run[i - 1].get("action")
            understood += bool(a and a["asset"] in items and a["relation"] == rel and {cat[k["id"]] if k["kind"] == "object" else k["kind"] for k in a["targets"]} <= set(refs))
        def good(c):
            return sum((r["usable"] == "True") if doable[text] else r["placed"] != "True" for r in mine[c])
        r = {"考卷": no, "題號": i, "指令": text, "答案：家具": "或".join(ITEM[x] for x in items), "答案：關係": REL[rel], "答案：參照物": "或".join(REF[x] for x in refs),
             "放得下嗎": "放得下" if doable[text] else "放不下（應拒絕）", "系統聽懂（3 輪）": understood, "系統通過（3 輪）": good("system"), "純語言模型通過（3 輪）": good("unchecked")}
        rows.append(r)
    part = [r for r in rows if r["考卷"] == no]
    can = [r for r in part if r["放得下嗎"] == "放得下"]
    print(d, "rounds that differ:", sum(r["系統通過（3 輪）"] in (1, 2) for r in part))
    print("  understood in all 3:", wilson(sum(r["系統聽懂（3 輪）"] == 3 for r in part), len(part)))
    print("  usable in all 3:    ", wilson(sum(r["系統通過（3 輪）"] == 3 for r in can), len(can)))
    print("  control all 3:      ", wilson(sum(r["純語言模型通過（3 輪）"] == 3 for r in can), len(can)))
with (HERE / "questions.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
key = lambda e: (tuple(e[1]), e[2], tuple(e[3]))
first = {key(e) for e in instructions.EXAM}
print("exam 2 tasks also in exam 1:", sum(key(e) in first for e in instructions2.EXAM), "of", len(instructions2.EXAM))
earlier = {(i, e[2], f) for e in instructions.EXAM + instructions2.EXAM for i in e[1] for f in e[3]}
print("exam 3 tasks also in exams 1 and 2:", sum((i, e[2], f) in earlier for e in instructions3.EXAM for i in e[1] for f in e[3]), "of", len(instructions3.EXAM))
