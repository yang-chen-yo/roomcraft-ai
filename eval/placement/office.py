"""The office (a second room; placement was never tuned on it, but the fix for repeated chairs in room recognition was), marked by hand from its scanned points and not
from the system's own recognition: desk tops (points 0.62-0.80 m high between the partitions), chairs
(seats and backs) and the walls. Where the camera saw nothing (x > 9.6) the walls are drawn straight on."""
SCAN = "scene/r20261214-145824-a5a8/r20261214-145824-a5a8.ply"
ROWS = [1.97, 3.34, 4.66, 6.03, 7.33]  # partitions along y
DESKS = [(x0, x1, a, b) for x0, x1 in ((.38, 1.03), (1.05, 1.72), (3.38, 4.08), (7.28, 7.95)) for a, b in zip(ROWS, ROWS[1:])] + [(4.15, 4.87, 1.97, 3.34)]
CHAIRS = [(.08, 5.6), (.1, 4.0), (-.05, 3.5), (.1, 2.65), (.35, 6.7), (1.85, 7.0), (1.65, 5.5), (1.65, 3.95), (1.65, 2.25), (3.3, 7.0), (3.4, 5.45),
          (3.45, 3.95), (3.3, 2.85), (7.15, 6.75), (7.2, 5.1), (7.25, 4.0), (7.2, 2.8)]
WALLS = [(-1.6, -.5), (2.17, -.5), (2.17, -.03), (12.75, -.03), (12.75, 7.35), (6.65, 7.35), (6.65, 6.05), (5.93, 6.05), (5.93, 7.38), (-.15, 7.38),
         (-.15, 8.25), (-1.13, 8.25), (-1.13, 6.05), (-1.6, 6.05)]


def layout():
    objects = [{"id": i, "category": "desk", "center": [(a + b) / 2, (c + d) / 2, .375], "size": [b - a, d - c, .75], "rotation": [0, 0, 0]} for i, (a, b, c, d) in enumerate(DESKS)]
    objects += [{"id": 100 + i, "category": "chair", "center": [x, y, .5], "size": [.62, .62, 1.], "rotation": [0, 0, 0]} for i, (x, y) in enumerate(CHAIRS)]
    return {"objects": objects, "walls": WALLS, "windows": []}
