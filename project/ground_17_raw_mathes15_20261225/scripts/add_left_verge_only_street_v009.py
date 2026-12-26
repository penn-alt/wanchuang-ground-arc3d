"""Add only the measured left ground-cover strip without changing tree crowns."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import numpy as np

from toolkit.ground import Ground
from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/add_left_verge_only_street_v009.py")
    spec = copy.deepcopy(json.loads((RUN / "derived/static/street_specs_v007.json").read_text()))
    world = json.loads((RUN / "derived/geometry/world_v001.json").read_text())
    axis, lateral = np.asarray(world["street_axis_xy"], float), np.asarray(world["street_lateral_xy"], float)
    ground = Ground.load(RUN, world)

    def xy(s: float, t: float) -> list[float]:
        p = axis * s + lateral * t
        return [float(p[0]), float(p[1])]

    outline = [xy(-5.0, 4.85), xy(10.0, 4.85), xy(25.0, 5.05), xy(25.0, 6.78), xy(-5.0, 6.78)]
    location = xy(8.0, 5.8)
    grass = {
        "id": "LeftVerge_Grass", "kind": "grass",
        "location": [location[0], location[1], float(ground.z(*location))],
        "outline_xy": outline, "height": 0.32, "density": 75,
        "color": [0.055, 0.15, 0.032],
        "shades": {"light": [0.10, 0.24, 0.055], "dark": [0.025, 0.07, 0.018]},
        "evidence": "Frames 0-10 show dense low planting between the left curb and the long pavilion wall; outline follows the measured strip at t about 4.9-6.8 m over s -5 to 25 m.",
        "confidence": "image-review",
    }
    spec["objects"].append(grass)
    out = RUN / "derived/static/street_specs_v009.json"
    write_new_json(out, spec)
    log("specs", "left_verge_only_added", output=str(out), object="LeftVerge_Grass")
    print(json.dumps({"out": str(out.relative_to(RUN))}, indent=2))


if __name__ == "__main__":
    main()
