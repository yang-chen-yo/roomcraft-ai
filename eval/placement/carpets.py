"""Exam 3 has nine "on the carpet" requests and the room has two carpets, so the system asks which one.
Scores it when that question is answered, for each carpet, against what fits on that very carpet.
EXAM=instructions3; after PICK=0/1 OUT=results3/pick0/1.json node run_system.mjs 3 -> results3/carpets.json"""
import json
from multiprocessing import Pool
from exam import EXAM, R
from feasible import spots
from judge import Judge
from layout import load

if __name__ == "__main__":
    out = []
    for k in (0, 1):
        runs = json.loads((R / f"pick{k}.json").read_text())
        items = [(i, e) for i, e in enumerate(EXAM) if e[3] == ["carpet"]]
        chosen = {t["id"] for run in runs for i, _ in items for t in run[i]["action"]["targets"]}
        assert len(chosen) == 1
        layout = load()
        layout["objects"] = [o for o in layout["objects"] if o["category"] != "carpet" or o["id"] in chosen]
        j = Judge(layout)
        with Pool(4) as pool:
            fits = pool.starmap(spots, [(j, e) for _, e in items], chunksize=1)
        for (i, e), f in zip(items, fits):
            s = [j.score(e, run[i]["answer"]) for run in runs]
            out.append({"text": e[0], "pick": k, "carpet": chosen.copy().pop(), "asked": runs[0][i]["asked"], "fits": bool(f),
                        "placed": [x["placed"] for x in s], "usable": [x.get("usable", False) for x in s], "collision": [x.get("collision") for x in s]})
            print(k, out[-1]["carpet"], e[0], "fits" if f else "NO SPOT", out[-1]["placed"], out[-1]["usable"], out[-1]["collision"], flush=True)
    (R / "carpets.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
