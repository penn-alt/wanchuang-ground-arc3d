"""Replace the generic right tower with the measured foreground atrium building."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from toolkit.ground import Ground
from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/rebuild_right_building_spec_v003.py")
    world = json.loads((RUN / "derived/geometry/world_v001.json").read_text())
    axis = np.asarray(world["street_axis_xy"], dtype=float)
    lateral = np.asarray(world["street_lateral_xy"], dtype=float)
    ground = Ground.load(RUN, world)

    def xy(s: float, t: float) -> list[float]:
        point = axis * s + lateral * t
        return [float(point[0]), float(point[1])]

    # building_00's projected depth points put the long visible facade at t=-9 m over s=10-31 m.
    start = xy(31.5, -9.0)
    tangent = -axis
    inward = -lateral
    spec = {
        "id": "Building_RightTower",
        "kind": "building",
        "front_start_xy": start,
        "front_tangent_xy": tangent.tolist(),
        "inward_xy": inward.tolist(),
        "width_m": 21.5,
        "depth_m": 11.0,
        "height_m": 17.5,
        "base_z": float(ground.z(start[0], start[1])),
        "floors": 4,
        "bay_count": 7,
        "style": "plain",
        "arched_windows": False,
        "brick_color": [0.60, 0.59, 0.56],
        "side_colors": {
            "front": [0.60, 0.59, 0.56],
            "start": [0.58, 0.58, 0.55],
            "end": [0.56, 0.57, 0.55],
            "back": [0.55, 0.56, 0.54],
        },
        "signs": [],
        "roof_observations": [],
        "evidence": {
            "position": {
                "source": "building_00 masks projected onto frames 3-9 depth points place the visible facade on t about -9 m; facade plane F2 gives s 13.1-31.3 m",
                "confidence": "triangulated",
            },
            "width": {
                "source": "building_00 depth-point s range 10.4-30.2 m extended to the visible end return at s 31.5 m",
                "confidence": "triangulated",
            },
            "depth": {
                "source": "rear wall is occluded; 11 m preserves room behind the visible long facade",
                "confidence": "assumed",
            },
            "height": {
                "source": "roof is cropped in frames 3-9; four storeys and 17.5 m follow the window scale and neighbouring block",
                "confidence": "assumed",
            },
            "facade": {
                "source": "frames 3-9 show smooth off-white metal/stone panels, broad dark glazing and three pink infill panels; the lower facade is completed by composite Building_RightAtriumFacade",
                "confidence": "image-review",
            },
        },
    }
    spec_rel = "derived/buildings/Building_RightTower/spec_v003.json"
    write_new_json(RUN / spec_rel, spec)

    inventory = json.loads((RUN / "derived/buildings/building_inventory_v002.json").read_text())
    inventory["objects"] = [row for row in inventory["objects"] if row["id"] != "Building_RightTower"]
    inventory["objects"].append({"id": "Building_RightTower", "path": spec_rel})
    inventory["objects"].sort(key=lambda row: next((i for i, keep in enumerate([
        "Building_NearLeftLow", "Building_RightTower", "Building_FarLeftTower", "Building_FarRightTower", "Building_Gatehouse"
    ]) if keep == row["id"]), 999))
    out = RUN / "derived/buildings/building_inventory_v003.json"
    write_new_json(out, inventory)
    log("specs", "right_building_rebuilt", spec=spec_rel, inventory="derived/buildings/building_inventory_v003.json",
        front_st=[31.5, -9.0], facade_span_s=[10.0, 31.5], width_m=21.5, depth_m=11.0, height_m=17.5)
    print(json.dumps({"spec": spec_rel, "inventory": str(out.relative_to(RUN)), "facade_span_s": [10.0, 31.5]}, indent=2))


if __name__ == "__main__":
    main()
