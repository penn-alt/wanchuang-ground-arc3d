"""Rebuild the left gatehouse orientation and dimensions from semantic multi-view consistency."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import numpy as np

from toolkit.ground import Ground
from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/rebuild_left_gatehouse_spec_v022.py")
    consistency = json.loads((RUN / "derived/geometry/gatehouse_semantic_consistency_v001.json").read_text())
    world = json.loads((RUN / "derived/geometry/world_v001.json").read_text())
    axis, lateral = np.asarray(world["street_axis_xy"], float), np.asarray(world["street_lateral_xy"], float)
    ground = Ground.load(RUN, world)

    def xy(s: float, t: float) -> list[float]:
        p = axis * s + lateral * t
        return [float(p[0]), float(p[1])]

    inventory = json.loads((RUN / "derived/buildings/building_inventory_v007.json").read_text())
    gate = copy.deepcopy(next(json.loads((RUN / row["path"]).read_text()) for row in inventory["objects"]
                              if row["id"] == "Building_Gatehouse"))
    start = xy(29.30, 7.60)
    gate.update({
        "front_start_xy": start,
        "front_tangent_xy": lateral.tolist(),
        "inward_xy": axis.tolist(),
        "width_m": 2.30,
        "depth_m": 3.95,
        "height_m": 5.00,
        "base_z": float(ground.z(*start)),
        "floors": 1,
        "bay_count": 2,
        "brick_color": [0.64, 0.65, 0.64],
        "side_colors": {"front": [0.64, 0.65, 0.64], "start": [0.63, 0.64, 0.63],
                        "end": [0.62, 0.63, 0.62], "back": [0.60, 0.61, 0.60]},
    })
    gate["evidence"] = {
        "position": {
            "source": "15-frame SAM entrance/pillar masks projected to ego-corrected depth: front wall at s=29.3 m, entrance at t=8.8 m; body corner stable over frames 11,13,14",
            "confidence": "triangulated",
        },
        "width": {"source": "pillar/column world points span t about 7.6-9.9 m across three views", "confidence": "lidar"},
        "depth": {"source": "road-side body wall in pillar masks runs s about 29.3-33.2 m", "confidence": "lidar"},
        "height": {"source": "vertical body/corner points reach 4.7 m beneath the stable z=5.17 m canopy plane", "confidence": "lidar"},
        "facade": {"source": "entrance, pillar and column masks plus source frames 11-15: white panel kiosk, dark upper panel, glazed door and blue notice, completed by composites_v006", "confidence": "image-review"},
    }
    path = "derived/buildings/Building_Gatehouse/spec_v004.json"
    write_new_json(RUN / path, gate)
    paths = {row["id"]: row["path"] for row in inventory["objects"]}
    paths["Building_Gatehouse"] = path
    inventory["objects"] = [{"id": row["id"], "path": paths[row["id"]]} for row in inventory["objects"]]
    write_new_json(RUN / "derived/buildings/building_inventory_v008.json", inventory)
    log("specs", "left_gatehouse_rebuilt", inventory="derived/buildings/building_inventory_v008.json",
        front_s_t=[29.30, 7.60], width_m=2.30, depth_m=3.95, height_m=5.00,
        consistency="derived/geometry/gatehouse_semantic_consistency_v001.json")
    print(json.dumps({"inventory": "derived/buildings/building_inventory_v008.json", "front_st": [29.3, 7.6],
                      "width_depth_height": [2.3, 3.95, 5.0]}, indent=2))


if __name__ == "__main__":
    main()
