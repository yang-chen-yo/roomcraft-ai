"""The fourth exam: 100 tasks drawn by lot (fixed seed) from all 180 the bedroom allows: 80 that the judge
finds possible, 20 that it finds impossible. The wording is drawn by lot too. Nothing was hand-picked, and
the system was not changed before or after. The two carpets are told apart by size in the sentence."""
import json, random
from pathlib import Path

NAMES = dict(dog=["狗", "小狗"], shark=["鯊魚"], single_chair=["單椅"], office_chair=["辦公椅", "電腦椅"], table_set=["一桌四椅"], white_bed=["白色床", "白色的床"],
             wood_bed=["木床"], white_wardrobe=["白色衣櫃", "白衣櫃"], wood_wardrobe=["木衣櫃", "木頭衣櫃"])
REFS = dict(bed="床", desk="書桌", wall="牆", window="窗戶", bookcase="書櫃", nightstand="床頭櫃", chair="椅子", curtain="窗簾", painting="掛畫",
            carpet_big="大地毯", carpet_small="小地毯")
WHERE = dict(next_to=["旁邊"], on=["上面", "上"], under=["底下", "下面"])
SAY = ["把{i}放在{r}{w}", "{r}{w}放{i}", "幫我把{i}擺到{r}{w}", "我想在{r}{w}放{i}", "{i}放{r}{w}好了", "可以把{i}放在{r}{w}嗎"]


def draw(seed=20261217):
    path = Path(__file__).parent / "results4/pool.json"
    if not path.exists():  # pool4.py is making it
        return []
    pool, rng = json.loads(path.read_text()), random.Random(seed)
    yes, no = [t[:3] for t in pool if t[3]], [t[:3] for t in pool if not t[3]]
    tasks = rng.sample(yes, min(80, len(yes)))
    tasks += rng.sample(no, 100 - len(tasks))
    rng.shuffle(tasks)
    return [(rng.choice(SAY).format(i=rng.choice(NAMES[i]), r=REFS[f], w=rng.choice(WHERE[r])), [i], r, [f]) for i, r, f in tasks]


EXAM = draw()
