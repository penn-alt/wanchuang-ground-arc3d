"""Remove false forward tower duplicates and end the left pavilion before the gatehouse."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import numpy as np

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/shorten_left_and_prune_skyline_v007.py")
    inventory = json.loads((RUN / "derived/buildings/building_inventory_v005.json").read_text())
    by_id = {row["id"]: json.loads((RUN / row["path"]).read_text()) for row in inventory["objects"]}

    near = copy.deepcopy(by_id["Building_NearLeftLow"])
    near["width_m"] = 11.0
    near["evidence"]["width"]["source"] = (
        "Frames 0-8 show the trees hiding the pavilion's continuation; the visible uninterrupted wall ends by s about 24 m, before the separate gatehouse and canopy."
    )

    pink = copy.deepcopy(by_id["Building_DistantPinkTower"])
    world = json.loads((RUN / "derived/geometry/world_v001.json").read_text())
    axis = np.asarray(world["street_axis_xy"], float)
    lateral = np.asarray(world["street_lateral_xy"], float)
    point = axis * 100.0 + lateral * 31.0
    pink.update({"width_m": 6.0, "depth_m": 6.0, "height_m": 14.0, "floors": 4, "brick_color": [0.47, 0.43, 0.44]})
    pink["front_start_xy"] = point.tolist()
    pink["evidence"]["position"]["source"] = (
        "Only a faint upper pink fragment is seen beyond the far-left trees; it is kept as a low distant background block at s=100 m, t=31 m."
    )

    kept = ["Building_RightTower", "Building_NearLeftLow", "Building_Gatehouse", "Building_ForwardMain", "Building_DistantPinkTower"]
    paths = {row["id"]: row["path"] for row in inventory["objects"]}
    paths["Building_NearLeftLow"] = "derived/buildings/Building_NearLeftLow/spec_v005.json"
    paths["Building_DistantPinkTower"] = "derived/buildings/Building_DistantPinkTower/spec_v003.json"
    write_new_json(RUN / paths["Building_NearLeftLow"], near)
    write_new_json(RUN / paths["Building_DistantPinkTower"], pink)
    new_inventory = {"objects": [{"id": ident, "path": paths[ident]} for ident in kept]}
    write_new_json(RUN / "derived/buildings/building_inventory_v006.json", new_inventory)

    # Keep explicit accounting for the two distant SAM fragments that do not justify separate towers.
    objects = json.loads((RUN / "derived/objects_v003.json").read_text())["objects"]
    omitted = {
        "building_distant_axis_tower": "Distant segmentation fragments do not support a separate full tower; the dominant forward block carries this view.",
        "building_distant_left_tower": "Distant left segmentation is an occluded fragment behind trees, not a second full tower at this range.",
    }
    for row in objects:
        if row["id"] in omitted:
            row.pop("built_as", None)
            row["omitted"] = omitted[row["id"]]
    write_new_json(RUN / "derived/objects_v005.json", {"objects": objects})
    log("specs", "skyline_pruned_and_left_wall_shortened", inventory="derived/buildings/building_inventory_v006.json",
        buildings=len(kept), removed=["Building_DistantAxisTower", "Building_DistantLeftTower"], left_wall_width_m=11.0)
    print(json.dumps({"inventory": "derived/buildings/building_inventory_v006.json", "kept_buildings": kept}, indent=2))


if __name__ == "__main__":
    main()
