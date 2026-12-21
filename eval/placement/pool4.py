"""Every (furniture, relation, reference) task the bedroom allows, 180 of them, and whether any spot exists
by the judge alone -> results4/pool.json. The fourth exam is drawn from it (instructions4.py)."""
import json, os
os.environ["EXAM"] = "instructions4"
from multiprocessing import Pool
from pathlib import Path

ITEMS = ["dog", "shark", "single_chair", "office_chair", "table_set", "white_bed", "wood_bed", "white_wardrobe", "wood_wardrobe"]
REFS = {"next_to": ["bed", "desk", "wall", "window", "bookcase", "nightstand", "chair", "curtain", "painting"],
        "on": ["bed", "desk", "nightstand", "chair", "bookcase", "carpet_big", "carpet_small"],
        "under": ["desk", "bed", "chair", "nightstand"]}
TASKS = [(i, r, f) for r, refs in REFS.items() for f in refs for i in ITEMS]

if __name__ == "__main__":
    from feasible import spots
    from judge import Judge
    from layout import load
    j = Judge(load())
    with Pool(max(4, os.cpu_count() - 4)) as pool:
        found = pool.starmap(spots, [(j, ("", [i], r, [f])) for i, r, f in TASKS], chunksize=1)
    (Path(__file__).parent / "results4/pool.json").write_text(json.dumps([[*t, s] for t, s in zip(TASKS, found)], indent=0))
    print(len(TASKS), "tasks,", sum(map(bool, found)), "possible")
