#!/usr/bin/env python3
"""Start the official SF3D run.py with its model built straight on the GPU.

run.py builds the model (4 GB) in main memory and then moves it. On a computer with 16 GB that also runs
the other services, that is what runs out first. Usage: run_sf3d.py <run.py> <arguments of run.py>
"""
import runpy
import sys
from functools import partial
from pathlib import Path

import torch


def main() -> None:
    runner = Path(sys.argv[1]).resolve()
    sys.path.insert(0, str(runner.parent))  # as if run.py had been started itself
    from sf3d import system

    build = system.SF3D.from_pretrained.__func__
    system.load_model = partial(system.load_model, device="cuda")

    def on_gpu(cls, *args, **kwargs):
        with torch.device("cuda"):
            return build(cls, *args, **kwargs)

    system.SF3D.from_pretrained = classmethod(on_gpu)
    sys.argv = sys.argv[1:]
    runpy.run_path(str(runner), run_name="__main__")


if __name__ == "__main__":
    main()
