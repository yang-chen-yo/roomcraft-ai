"""The fifth exam: the office. Every one of its 45 tasks (nine pieces x beside a desk, beside a chair, by the
wall, on a desk, under a desk), so nothing was picked; the wording is drawn by lot. Written before any run.
The office has many desks: when the system asks which one, the first option is taken (PICK=0)."""
import random
from instructions4 import NAMES, REFS, SAY, WHERE

TASKS = [(i, r, f) for r, f in (("next_to", "desk"), ("next_to", "chair"), ("next_to", "wall"), ("on", "desk"), ("under", "desk")) for i in NAMES]


def draw(seed=20261217):
    rng = random.Random(seed)
    out = [(rng.choice(SAY).format(i=rng.choice(NAMES[i]), r=REFS[f], w=rng.choice(WHERE[r])), [i], r, [f]) for i, r, f in TASKS]
    rng.shuffle(out)
    return out


EXAM = draw()
