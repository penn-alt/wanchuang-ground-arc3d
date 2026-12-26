"""Refine the left pavilion/gatehouse approach and reduce incorrect forward tower duplication."""

from __future__ import annotations

import copy
import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/refine_front_and_gate_buildings_v006.py")
    old = json.loads((RUN / "derived/buildings/building_inventory_v004.json").read_text())
    by_id = {row["id"]: json.loads((RUN / row["path"]).read_text()) for row in old["objects"]}

    near = copy.deepcopy(by_id["Building_NearLeftLow"])
    near["width_m"] = 15.0
    near["height_m"] = 5.35
    near["evidence"]["width"]["source"] = (
        "Frames 0-8 and wall front F1 show the long smooth pavilion ending at s about 28 m; the gatehouse/canopy continues separately beyond it."
    )
    near["evidence"]["height"]["source"] = "Upper parapet and corrected LiDAR points bound the wall at about 5.35 m."

    axis_tower = copy.deepcopy(by_id["Building_DistantAxisTower"])
    axis_tower.update({"height_m": 18.0, "width_m": 7.0, "depth_m": 7.0, "bay_count": 3,
                       "brick_color": [0.57, 0.58, 0.57]})
    axis_tower["front_start_xy"] = by_id["Building_DistantAxisTower"]["front_start_xy"]

    left_tower = copy.deepcopy(by_id["Building_DistantLeftTower"])
    left_tower.update({"height_m": 12.0, "width_m": 8.0, "depth_m": 7.0, "floors": 4,
                       "brick_color": [0.56, 0.57, 0.56]})

    pink = copy.deepcopy(by_id["Building_DistantPinkTower"])
    pink.update({"height_m": 22.0, "width_m": 7.0, "depth_m": 7.0, "floors": 6,
                 "brick_color": [0.47, 0.39, 0.41]})
    # Push the faint pink tower farther to the left beyond the tree line; it must not dominate the forward skyline.
    lateral = json.loads((RUN / "derived/geometry/world_v001.json").read_text())["street_lateral_xy"]
    axis = json.loads((RUN / "derived/geometry/world_v001.json").read_text())["street_axis_xy"]
    import numpy as np
    p = np.asarray(axis, float) * 96.0 + np.asarray(lateral, float) * 27.0
    pink["front_start_xy"] = p.tolist()
    pink["evidence"]["position"]["source"] = (
        "Only a narrow pink high-rise fragment appears far beyond the left tree line; s=96 m and t=27 m keep it as background context rather than a forward landmark."
    )

    versions = {
        "Building_NearLeftLow": (near, "derived/buildings/Building_NearLeftLow/spec_v004.json"),
        "Building_DistantAxisTower": (axis_tower, "derived/buildings/Building_DistantAxisTower/spec_v002.json"),
        "Building_DistantLeftTower": (left_tower, "derived/buildings/Building_DistantLeftTower/spec_v002.json"),
        "Building_DistantPinkTower": (pink, "derived/buildings/Building_DistantPinkTower/spec_v002.json"),
    }
    inventory = {"objects": []}
    for row in old["objects"]:
        path = row["path"]
        if row["id"] in versions:
            building, path = versions[row["id"]]
            write_new_json(RUN / path, building)
        inventory["objects"].append({"id": row["id"], "path": path})
    write_new_json(RUN / "derived/buildings/building_inventory_v005.json", inventory)
    log("specs", "front_and_gate_buildings_refined", inventory="derived/buildings/building_inventory_v005.json",
        near_left_width_m=15.0, forward_main_kept=True, distant_heights={"axis": 18, "left": 12, "pink": 22})
    print(json.dumps({"inventory": "derived/buildings/building_inventory_v005.json", "updated": list(versions)}, indent=2))


if __name__ == "__main__":
    main()
