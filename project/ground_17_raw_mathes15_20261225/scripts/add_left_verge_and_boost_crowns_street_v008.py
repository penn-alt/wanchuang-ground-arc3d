"""Add the visible left planted verge and correct the underestimated foreground tree crowns."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import numpy as np

from toolkit.ground import Ground
from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/add_left_verge_and_boost_crowns_street_v008.py")
    spec = copy.deepcopy(json.loads((RUN / "derived/static/street_specs_v007.json").read_text()))
    world = json.loads((RUN / "derived/geometry/world_v001.json").read_text())
    axis, lateral = np.asarray(world["street_axis_xy"], float), np.asarray(world["street_lateral_xy"], float)
    ground = Ground.load(RUN, world)

    def xy(s: float, t: float) -> list[float]:
        p = axis * s + lateral * t
        return [float(p[0]), float(p[1])]

    crowd = []
    for item in spec["objects"]:
        if item.get("id") not in {"Tree_L15", "Tree_L16", "Tree_L17", "Tree_L18"}:
            continue
        old = item["radius"]
        factor = 2.15
        item["radius"] = min(3.35, old * factor)
        item["crown_profile"] = [[z, min(3.35, r * factor)] for z, r in item["crown_profile"]]
        item["foliage"]["leaf_count"] = max(item["foliage"]["leaf_count"], 5200)
        item["foliage"]["branch_count"] = max(item["foliage"]["branch_count"], 18)
        item["evidence"] += "; crown radius scaled from the LiDAR core by 2.15 to include the photographed leaf envelope over the drive"
        crowd.append({"id": item["id"], "old_radius_m": old, "new_radius_m": item["radius"], "leaf_count": item["foliage"]["leaf_count"]})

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
    spec["objects"] = [item for item in spec["objects"] if item.get("id") != "LeftVerge_Grass"] + [grass]
    spec["limitations"].append(
        "The left foreground grass strip is represented procedurally from its measured footprint and colour; leaf enclosure radii are scaled to match the photographed crown envelope rather than the sparse LiDAR core."
    )
    out = RUN / "derived/static/street_specs_v008.json"
    write_new_json(out, spec)

    objects = json.loads((RUN / "derived/objects_v006.json").read_text())
    if not any(row["id"] == "left_verge_grass" for row in objects["objects"]):
        objects["objects"].append({
            "id": "left_verge_grass", "kind": "planted verge",
            "where": "dense low planting between the left curb and the long pavilion wall",
            "seen_in": ["CAM_FRONT/000", "CAM_FRONT/004", "CAM_FRONT/008"],
            "built_as": ["LeftVerge_Grass"],
        })
    write_new_json(RUN / "derived/objects_v007.json", objects)
    log("specs", "left_verge_and_crowns_added", street=str(out), grass="LeftVerge_Grass", boosted=crowd)
    print(json.dumps({"street": str(out.relative_to(RUN)), "boosted": crowd}, indent=2))


if __name__ == "__main__":
    main()
