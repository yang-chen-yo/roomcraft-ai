"""The room as every system gets it, from the running Module C service."""
import json, math, os, urllib.request


def load(url="http://127.0.0.1:8110"):
    if os.environ.get("EXAM") == "instructions5":
        import office
        return office.layout()
    d = json.load(urllib.request.urlopen(url + "/rooms/room_filled"))
    r = d.get("room") or d
    import re
    walls = {k: list(map(float, v.split(",")[:6])) for k, v in re.findall(r"(wall_\d+)=Wall\(([^)]*)\)", r["layout"])}
    # corners in order around the room
    segs = [((w[0], w[1]), (w[3], w[4])) for w in walls.values()]
    ring = list(segs.pop(0))
    while segs:
        i, nxt = min(((i, b if math.dist(a, ring[-1]) < .01 else a) for i, (a, b) in enumerate(segs)
                      if min(math.dist(a, ring[-1]), math.dist(b, ring[-1])) < .01), key=lambda t: t[0])
        segs.pop(i); ring.append(nxt)
    windows = []
    for wall, rest in re.findall(r"Window\((wall_\d+),([^)]*)\)", r["layout"]):
        x, y, _, w, _ = map(float, rest.split(","))
        a = walls[wall]; t = math.atan2(a[4] - a[1], a[3] - a[0])
        windows.append(((x - w / 2 * math.cos(t), y - w / 2 * math.sin(t)), (x + w / 2 * math.cos(t), y + w / 2 * math.sin(t))))
    if os.environ.get("EXAM") == "instructions4":  # says which of the two carpets
        carpets = sorted((o for o in r["objects"] if o["category"] == "carpet"), key=lambda o: o["size"][0])
        for o, name in zip(carpets, ("carpet_small", "carpet_big")):
            o["category"] = name
    return {"objects": r["objects"], "walls": ring[:-1], "windows": windows}
