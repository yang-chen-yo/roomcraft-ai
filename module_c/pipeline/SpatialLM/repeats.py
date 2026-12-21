"""What to do when SpatialLM gets stuck: in large rooms with many alike pieces (an office) it can write
the same box over and over until its output runs out, and everything it had not named yet is lost.
Plain numpy; boxes are anything with class_name, position_x/y/z, angle_z and scale_x/y/z (metres)."""
import re

import numpy as np

SAME_PLACE = .30     # metres between the centres of two boxes of a class that are one piece
MAX_REPEATS = 8      # this many boxes said again: it is stuck
TILE, MARGIN = (4., 5.), 1.   # the room is then asked about in parts: two cuts, with some surroundings
ASK = ("desk", "chair")       # one class at a time; asked about a class that isn't there, the model invents it
MIN_COVERAGE = .5    # of a box's footprint that has to have scanned points
BOX = re.compile(r"Bbox\((\w[\w-]*),([-\d.]+),([-\d.]+),")


def count_repeats(text, same):
    """Boxes in the model's own text that repeat an earlier one; same: how close, in its own units."""
    seen, repeats = {}, 0
    for name, x, y in BOX.findall(text):
        at = np.array([float(x), float(y)])
        if any(np.hypot(*(at - b)) < same for b in seen.get(name, ())):
            repeats += 1
        else:
            seen.setdefault(name, []).append(at)
    return repeats


def unique(boxes):
    """One box for each place and class: the first."""
    kept = []
    for b in boxes:
        if not any(b.class_name == k.class_name and abs(b.position_z - k.position_z) < SAME_PLACE
                   and np.hypot(b.position_x - k.position_x, b.position_y - k.position_y) < SAME_PLACE for k in kept):
            kept.append(b)
    return kept


def tiles(low, high, size):
    """Equal parts of at most `size` metres: (lower corner, upper corner)."""
    low, high = np.asarray(low[:2], float), np.asarray(high[:2], float)
    n = np.maximum(1, np.ceil((high - low) / size).astype(int))
    step = (high - low) / n
    return [(low + step * [i, j], low + step * [i + 1, j + 1]) for i in range(n[0]) for j in range(n[1])]


def footprint(b, cell=.1):
    """Centres of the cells of a box's footprint."""
    u, v = (np.arange(-s / 2 + cell / 2, s / 2, cell) if s > cell else np.zeros(1) for s in (b.scale_x, b.scale_y))
    u, v = (a.ravel() for a in np.meshgrid(u, v))
    c, s = np.cos(b.angle_z), np.sin(b.angle_z)
    return np.column_stack([b.position_x + u * c - v * s, b.position_y + u * s + v * c])


def coverage(b, points, cell=.1):
    """Share of a box's footprint with scanned points above the floor and inside its height."""
    z0, z1 = b.position_z - b.scale_z / 2, b.position_z + b.scale_z / 2
    near = points[(points[:, 2] > z0 + .25 * b.scale_z) & (points[:, 2] < z1 + .10)]
    have = {tuple(c) for c in np.floor(near[:, :2] / cell).astype(int)}
    return float(np.mean([tuple(c) in have for c in np.floor(footprint(b, cell) / cell).astype(int)]))


def overlap(a, b):
    """Shared part of the smaller footprint."""
    if a.scale_x * a.scale_y > b.scale_x * b.scale_y:
        a, b = b, a
    p = footprint(a) - [b.position_x, b.position_y]
    c, s = np.cos(b.angle_z), np.sin(b.angle_z)
    return float(np.mean((np.abs(p @ [c, s]) <= b.scale_x / 2) & (np.abs(p @ [-s, c]) <= b.scale_y / 2)))


def supported(boxes, points):
    """The boxes with scanned points under most of them, the best fitting one where a class overlaps."""
    scored = sorted(((coverage(b, points), i) for i, b in enumerate(boxes)), reverse=True)
    kept = []
    for share, i in scored:
        if share >= MIN_COVERAGE and not any(k.class_name == boxes[i].class_name and overlap(k, boxes[i]) > .3 for k in kept):
            kept.append(boxes[i])
    return kept
