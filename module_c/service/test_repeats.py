"""SpatialLM stuck on one box (pipeline/SpatialLM/repeats.py). CPU only."""
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline/SpatialLM"))
from repeats import MAX_REPEATS, count_repeats, coverage, supported, tiles, unique  # noqa: E402


def box(name, x, y, w=.7, d=.7, h=1., z=.5, angle=0.):
    return SimpleNamespace(class_name=name, position_x=x, position_y=y, position_z=z, angle_z=angle, scale_x=w, scale_y=d, scale_z=h)


def surface(x0, x1, y0, y1, z):
    x, y = np.meshgrid(np.arange(x0, x1, .03), np.arange(y0, y1, .03))
    return np.column_stack([x.ravel(), y.ravel(), np.full(x.size, z)])


def test_a_stuck_output_is_told_from_a_row_of_chairs():
    row = "\n".join(f"bbox_{i}=Bbox(chair,{100 + 40 * i},50,20,0,27,29,43)" for i in range(20))
    assert count_repeats(row, 12) == 0
    stuck = "\n".join(f"bbox_{i}=Bbox(chair,100,50,20,0,27,29,43)" for i in range(20))
    assert count_repeats(stuck, 12) == 19 >= MAX_REPEATS
    assert count_repeats("bbox_0=Bbox(chair,100,50,20,0,27,29,43)\nbbox_1=Bbox(desk,100,50,20,0,27,29,43)", 12) == 0


def test_one_box_for_each_place():
    boxes = [box("chair", 1, 1), box("chair", 1.1, 1), box("desk", 1, 1), box("chair", 2, 1), box("chair", 1, 1, z=2)]
    assert unique(boxes) == [boxes[0], boxes[2], boxes[3], boxes[4]]


def test_parts_cover_the_room():
    parts = tiles((-1, 0), (12, 7), 4)
    assert len(parts) == 4 * 2
    assert np.allclose(parts[0][0], (-1, 0)) and np.allclose(parts[-1][1], (12, 7))


def test_invented_and_loose_boxes_go():
    scan = np.vstack([surface(0, 2, 0, .8, .74), surface(0, 8, -2, 3, 0)])
    good, loose, invented = box("desk", 1, .4, 2, .8, .76, .38), box("desk", 1, .6, 2.2, 1.4, .76, .38), box("desk", 6, 1, 1.4, .7, .76, .38)
    assert coverage(good, scan) > .9 and coverage(invented, scan) == 0
    assert supported([loose, invented, good], scan) == [good]
