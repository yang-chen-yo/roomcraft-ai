"""The ablation on the 100 random tasks: results4/parts.json -> parts_table.csv, parts_summary.json, chart_parts.png
Run after: EXAM=instructions4 python parts.py <tmp>"""
import csv, json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

R = Path(__file__).resolve().parent / "results4"
plt.rcParams.update({"font.family": ["Noto Sans CJK TC", "DejaVu Sans"]})
INK, SOFT, BLUE, MID, PALE = "#191919", "#666666", "#257de0", "#c3c2b7", "#e9e9e4"
ROWS = [("all", "完整檢查"), ("no_boxes", "關閉家具外框"), ("no_walls", "關閉牆壁"), ("no_support", "關閉支撐與重心"), ("no_points", "關閉掃描點"), ("none", "四項全部關閉")]
P = json.loads((R / "parts.json").read_text())
key = lambda r: (r["asset"], r["relation"], r["ref"])
full = {key(r): bool(r.get("usable")) for r in P["all"]}
C = {}
for name, rows in P.items():
    can, put, no = [r for r in rows if r["doable"]], [r for r in rows if r["placed"]], [r for r in rows if not r["doable"]]
    C[name] = dict(possible=len(can), usable=sum(bool(r.get("usable")) for r in can), placed_possible=sum(r["placed"] for r in can),
                   placed=len(put), collision=sum(bool(r["collision"]) for r in put), through_wall=sum(bool(r["through_wall"]) for r in put),
                   bad_support=sum(bool(r["bad_support"]) for r in put), impossible=len(no), impossible_not_placed=sum(not r["placed"] for r in no),
                   lost=sum(full[key(r)] and not r.get("usable") for r in can), gained=sum(bool(r.get("usable")) and not full[key(r)] for r in can))
(R / "parts_summary.json").write_text(json.dumps(C, indent=1))
with (R / "parts_table.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, ["condition", *next(iter(C.values()))]); w.writeheader()
    w.writerows({"condition": k, **v} for k, v in C.items())
for k, v in C.items():
    print(k, v)
for r in P["all"]:
    if r["doable"] and not r.get("usable"):
        print("failed:", *key(r), "collision" if r.get("collision") else "support" if r.get("bad_support") else "placed wrong" if r["placed"] else "no spot")

n = C["all"]["possible"]
fig, ax = plt.subplots(figsize=(11, 6.2))
for y, (k, name) in enumerate(ROWS):
    c, left = C[k], 0
    for v, colour, ink in ((c["usable"], BLUE, "white"), (c["placed_possible"] - c["usable"], MID, INK), (n - c["placed_possible"], PALE, INK)):
        if v:
            ax.barh(y, v, .62, left=left, color=colour, edgecolor="white", lw=2)
            ax.text(left + v / 2, y, str(v), ha="center", va="center", color=ink, fontsize=14, fontweight="bold")
        left += v
    ax.text(n * 1.015, y, f"成功 {int(100 * c['usable'] / n + .5)}%", va="center", color=INK, fontsize=13, fontweight="bold")
    ax.text(-n * .015, y, name, ha="right", va="center", color=INK, fontsize=13)
ax.set_xlim(0, n * 1.15); ax.set_ylim(len(ROWS) - .5, -.5); ax.axis("off")
fig.text(.02, .935, f"{n} 題可行任務：完整檢查成功 {C['all']['usable']} 題，四項全部關閉成功 {C['none']['usable']} 題", fontsize=19, fontweight="bold", color=INK)
fig.text(.02, .88, "搜尋方法、語言模型、題目都相同，只改變開啟的檢查；直接提供正確的指令意思", fontsize=12.5, color=SOFT)
fig.legend(handles=[Patch(color=BLUE, label="成功"), Patch(color=MID, label="放了，但位置不合格"), Patch(color=PALE, label="沒有放")],
           loc="upper left", bbox_to_anchor=(.012, .865), ncol=3, frameon=False, fontsize=12.5, handlelength=1, handleheight=1)
fig.text(.02, .03, f"隨機測試集 {len(P['all'])} 題，另外 {C['all']['impossible']} 題本來就放不下，不在圖中。同一間臥室，各條件執行 1 次，由另外寫的評分程式判定。", fontsize=10.5, color=SOFT)
fig.subplots_adjust(left=.17, right=.99, top=.78, bottom=.09)
fig.savefig(R / "chart_parts.png", dpi=170)
