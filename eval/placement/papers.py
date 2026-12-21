"""The same answers of both exams by the definitions of published metrics -> results_parts/papers.json
Support (SUP): SceneEval, arXiv 2503.14756, App. B.2.2: contact points under the object, their convex
hull, and the centroid projected into it; contact within 1 cm there, swept here (a scan is not a mesh).
Out of bounds (OOB): SceneEval 3.3: fewer than 99% of the object's surface points over the floor plan."""
import json
from pathlib import Path
from shapely import contains_xy
import sys
import judge as rules
from judge import Judge
from layout import load
import numpy as np

HERE = Path(__file__).resolve().parent
LIMITS = (.01, .02, .03, .05)
j = Judge(load())
out = {}
ROUND1 = "round1" in sys.argv  # by question: the first run only -> papers_round1.json
for folder in ("results", "results2", "results3", "results4"):
    for who in ("system", "unchecked"):
        n = oob = col = 0
        sup = dict.fromkeys(LIMITS, 0)
        for run in json.loads((HERE / folder / f"{who}.json").read_text())[:1 if ROUND1 else None]:
            for r in run:
                a = r["answer"]
                if not a:
                    continue
                n += 1
                x, y, z, yaw = a["pose"]
                p = j.grid(a["asset"], yaw)[2][:, :2] + [x, y]
                oob += contains_xy(j.room, p[:, 0], p[:, 1]).mean() < .99
                for t in LIMITS:
                    rules.TOUCH = t
                    seen = j.judge(a["asset"], a["pose"])
                    sup[t] += seen["balanced"]
                col += seen["collision"]
        out[f"{folder}/{who}"] = {"placed": n, "oob": int(oob), "collision": col, "supported": sup}
        print(folder, who, out[f"{folder}/{who}"], flush=True)
(HERE / ("results_parts/papers_round1.json" if ROUND1 else "results_parts/papers.json")).write_text(json.dumps(out, indent=1))
