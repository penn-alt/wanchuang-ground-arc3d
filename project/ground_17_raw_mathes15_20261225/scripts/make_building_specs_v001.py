"""Write the first building inventory and complete building specs."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from toolkit.ground import Ground
from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/make_building_specs_v001.py")
    world = json.loads((RUN / "derived/geometry/world_v001.json").read_text())
    axis = np.asarray(world["street_axis_xy"], dtype=float)
    lateral = np.asarray(world["street_lateral_xy"], dtype=float)
    ground = Ground.load(RUN, world)

    def xy(s: float, t: float) -> list[float]:
        point = axis * s + lateral * t
        return [float(point[0]), float(point[1])]

    rows = [
        {
            "id": "Building_NearLeftLow", "start_st": [8.0, 7.0], "side": "left", "width": 31.0, "depth": 12.0,
            "height": 7.2, "floors": 2, "bays": 16, "style": "plain", "color": [0.50, 0.52, 0.53],
            "evidence": "Frames 0-8 and facade planes plane_03/plane_16: the long low pale wall and planted retaining strip on the left.",
        },
        {
            "id": "Building_RightTower", "start_st": [40.0, -7.0], "side": "right", "width": 24.0, "depth": 12.0,
            "height": 21.5, "floors": 6, "bays": 12, "style": "tower_grid", "color": [0.56, 0.58, 0.59],
            "evidence": "Frames 6-11 and SAM masks building_00/building_04: multi-storey pale tower beside the ramp.",
        },
        {
            "id": "Building_FarLeftTower", "start_st": [53.0, 10.5], "side": "left", "width": 22.0, "depth": 12.0,
            "height": 27.0, "floors": 7, "bays": 10, "style": "tower_grid", "color": [0.54, 0.56, 0.58],
            "evidence": "Frames 0-8 and SAM masks building_01/building_02/building_05/building_06: distant pale towers beyond the left tree row.",
        },
        {
            "id": "Building_FarRightTower", "start_st": [84.0, -12.0], "side": "right", "width": 26.0, "depth": 12.0,
            "height": 24.0, "floors": 6, "bays": 11, "style": "tower_grid", "color": [0.58, 0.60, 0.61],
            "evidence": "Frames 0-5 show a pale multi-storey block beyond the right driveway trees; facade planes plane_05/plane_07/plane_13 place the far front.",
        },
        {
            "id": "Building_Gatehouse", "start_st": [50.0, -8.0], "side": "right", "width": 4.0, "depth": 4.0,
            "height": 3.2, "floors": 1, "bays": 2, "style": "plain", "color": [0.62, 0.64, 0.63],
            "evidence": "Frames 10-14 and the barrier/guard-booth depth points at the driveway gate.",
        },
    ]

    inventory = {"objects": []}
    summary = []
    for row in rows:
        s, t = row["start_st"]
        start = xy(s, t)
        sign = 1.0 if row["side"] == "left" else -1.0
        tangent = axis * sign
        inward = lateral * sign
        b = {
            "id": row["id"], "kind": "building",
            "front_start_xy": start,
            "front_tangent_xy": tangent.tolist(),
            "inward_xy": inward.tolist(),
            "width_m": row["width"], "depth_m": row["depth"], "height_m": row["height"],
            "base_z": float(ground.z(start[0], start[1])),
            "floors": row["floors"], "bay_count": row["bays"], "style": row["style"],
            "arched_windows": False, "brick_color": row["color"], "signs": [], "roof_observations": [],
            "evidence": {
                "position": {"source": row["evidence"], "confidence": "triangulated"},
                "width": {"source": "SAM mask projected spans and nearby LiDAR facade endpoints", "confidence": "triangulated"},
                "depth": {"source": "occluded side walls assumed from the street-wall offset and neighbouring towers", "confidence": "assumed"},
                "height": {"source": "frame roofline comparison and upper LiDAR percentile", "confidence": "triangulated"},
                "facade": {"source": "frame review against the single visible front", "confidence": "image-review"},
            },
        }
        path = f"derived/buildings/{row['id']}/spec_v001.json"
        (RUN / f"derived/buildings/{row['id']}").mkdir(parents=True, exist_ok=True)
        write_new_json(RUN / path, b)
        inventory["objects"].append({"id": row["id"], "path": path})
        summary.append({"id": row["id"], "footprint_center_xy": (np.asarray(start) + tangent * row["width"] / 2 + inward * row["depth"] / 2).tolist(),
                        "width_m": row["width"], "depth_m": row["depth"], "height_m": row["height"]})

    out = RUN / "derived/buildings/building_inventory_v001.json"
    write_new_json(out, inventory)
    write_new_json(RUN / "derived/buildings/building_measurements_v001.json", {"buildings": summary})
    log("specs", "buildings_written", output=str(out), buildings=len(rows))
    print(json.dumps({"out": str(out), "buildings": len(rows)}, indent=2))


if __name__ == "__main__":
    main()
