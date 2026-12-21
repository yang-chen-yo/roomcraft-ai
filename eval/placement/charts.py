"""scores.json, system.json, unchecked.json of an exam -> chart_scores.png, chart_rooms.png"""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch
from plyfile import PlyData
from judge import Judge, ROOT
from exam import EXAM, NAME, R
from layout import load

plt.rcParams.update({"font.family": "Noto Sans CJK TC", "axes.unicode_minus": False, "svg.fonttype": "none"})
INK, SOFT, BLUE, ORANGE, GOOD, BAD = "#191919", "#666666", "#257de0", "#f47230", "#0aac23", "#dc3c3d"
S = json.loads((R / "scores.json").read_text())
first = {c: S[c][0] for c in ("system", "unchecked")}  # by question: run 1 (runs of one question are not independent)
n, impossible = first["system"]["feasible"], first["system"]["impossible"]
asked = sum("asked" in r for r in json.loads((R / "system.json").read_text())[0])
MID, PALE = "#c3c2b7", "#e9e9e4"

# One bar = every possible question, split by what came of it, so all bars share one denominator.
fig, ax = plt.subplots(figsize=(11, 4.6))
for y, (c, name) in enumerate((("system", "完整系統"), ("unchecked", "純語言模型定位\n（對照組）"))):
    ok, placed = first[c]["usable"], first[c]["placed"]
    left = 0
    for k, colour, ink in ((ok, BLUE, "white"), (placed - ok, MID, INK), (n - placed, PALE, INK)):
        if k:
            ax.barh(y, k, .62, left=left, color=colour, edgecolor="white", lw=2)
            ax.text(left + k / 2, y, str(k), ha="center", va="center", color=ink, fontsize=15, fontweight="bold")
        left += k
    ax.text(n * 1.015, y, f"成功 {100 * ok / n:.0f}%", va="center", color=INK, fontsize=14, fontweight="bold")
    ax.text(-n * .015, y, name, ha="right", va="center", color=INK, fontsize=13.5, linespacing=1.3)
ax.set_xlim(0, n * 1.15); ax.set_ylim(1.5, -.5); ax.axis("off")
place = "掃描辦公室" if NAME == "instructions5" else "掃描臥室"
fig.text(.02, .91, f"{n} 題可行指令：完整系統成功 {first['system']['usable']} 題，純語言模型定位成功 {first['unchecked']['usable']} 題", fontsize=19, fontweight="bold", color=INK)
fig.text(.02, .835, f"{place}，每題都從原本的房間開始，" + (f"下一句指令（prompt）；{len(EXAM)} 題中有 {asked} 題系統反問，再回答一次（選第一個選項）" if asked else "只下一句指令（prompt）"), fontsize=12.5, color=SOFT)
fig.legend(handles=[Patch(color=BLUE, label="成功"), Patch(color=MID, label="放了，但位置不合格"), Patch(color=PALE, label="沒有放")],
           loc="upper left", bbox_to_anchor=(.012, .81), ncol=3, frameon=False, fontsize=12.5, handlelength=1, handleheight=1)
fig.text(.02, .035, f"共 {len(EXAM)} 題，另外 {impossible} 題本來就放不下，不在圖中：完整系統 {first['system']['refused']} 題沒有放，純語言模型定位 {first['unchecked']['refused']} 題沒有放。\n"
         "成功：家具與位置都對、沒有碰撞、站得穩。以第 1 輪計算，由另外寫的評分程式以掃描點雲判定。", fontsize=10.5, color=SOFT, linespacing=1.5)
fig.subplots_adjust(left=.17, right=.99, top=.70, bottom=.17)
fig.savefig(R / "chart_scores.png", dpi=180)

# The same sentence, with and without the check, from above.
j = Judge(load())
v = PlyData.read(ROOT / "scene/room_filled/room_filled.ply")["vertex"].data
keep = v["z"] < 1.9
p, c = np.column_stack([v["x"], v["y"], v["z"]])[keep], np.column_stack([v["red"], v["green"], v["blue"]])[keep] / 255
order = np.argsort(p[:, 2])
p, c = p[order], c[order] * .55 + .45
system, control = (json.loads((R / f"{n}.json").read_text())[0] for n in ("system", "unchecked"))
SHOW = {"instructions": ["把辦公椅放在書桌旁邊", "把白色衣櫃放在床旁邊", "把狗放在床頭櫃旁邊"],
        "instructions2": ["把辦公椅放在床旁邊", "把白色衣櫃放在書桌旁邊", "牆邊給我一個白色衣櫃"]}.get(NAME)
if not SHOW:
    raise SystemExit
fig, axes = plt.subplots(2, 3, figsize=(11.5, 11))
for col, text in enumerate(SHOW):
    for row, (rows, name) in enumerate(((control, "關掉檢查"), (system, "完整系統"))):
        ax = axes[row, col]
        a = next(r["answer"] for r in rows if r["text"] == text)
        seen = j.judge(a["asset"], a["pose"])
        ok = not (seen["collision"] or seen["floating"] or seen["sunk"])
        ax.scatter(p[:, 0], p[:, 1], s=1.2, c=c, linewidths=0, rasterized=True)
        ax.plot(*j.room.exterior.xy, color=SOFT, lw=1.5)
        ax.fill(*seen["hull"].exterior.xy, facecolor=(GOOD if ok else BAD) + "66", edgecolor=GOOD if ok else BAD, lw=3)
        why = "沒有碰撞" if ok else "穿牆" if seen["through_wall"] else "撞到家具"
        ax.set_title((f"「{text}」\n" if row == 0 else "") + f"{name}：{'✓' if ok else '✕'} {why}", fontsize=13, color=INK, pad=8, linespacing=1.4, fontfamily=["Noto Sans CJK TC", "DejaVu Sans"])
        ax.set_aspect("equal"); ax.axis("off")
        ax.set_xlim(-3.1, 1.35); ax.set_ylim(-.95, 4.95)
fig.suptitle("同一句話，有沒有檢查差在哪（俯視圖）", x=.02, ha="left", fontsize=20, fontweight="bold", color=INK)
fig.text(.02, .012, "色塊是新家具佔的範圍，灰線是牆。第 1 輪的實際結果，挑選三句作為示例。", fontsize=10.5, color=SOFT)
fig.tight_layout(rect=(0, .03, 1, .97))
fig.savefig(R / "chart_rooms.png", dpi=150)
