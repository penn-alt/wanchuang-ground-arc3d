"""Remove vehicles and assemble the complete building-focused spec set and recipe."""

from __future__ import annotations

import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/make_building_focus_scene_recipe_v004.py")
    world = json.loads((RUN / "derived/geometry/world_v001.json").read_text())
    vehicles = {
        "schema": "vehicle-specs-v001",
        "world_origin_global": world["origin_global"],
        "support_model": "No vehicles in the building-focused scene.",
        "vehicles": [],
        "excluded": [
            {"instance_token": "unannotated_car_00", "reason": "Vehicle intentionally removed for the building-focused reconstruction iteration."},
            {"instance_token": "unannotated_car_02", "reason": "Vehicle intentionally removed for the building-focused reconstruction iteration."},
        ],
        "limitations": [
            "Both observed cars are intentionally omitted. The ARC3D agents module accepts an empty list, while astra specs check normally requires at least one vehicle; this is recorded as a target-scope bypass for this iteration."
        ],
    }
    write_new_json(RUN / "derived/agents/vehicle_specs_v005.json", vehicles)

    objects = json.loads((RUN / "derived/objects_v002.json").read_text())["objects"]
    for row in objects:
        if row["id"] in ("moving_white_sedan", "parked_white_suv"):
            row.pop("built_as", None)
            row["omitted"] = "Vehicle intentionally removed for the building-focused iteration; cars will be restored later."
        elif row["id"] == "gate_booth_canopy":
            row.pop("omitted", None)
            row["seen_in"] = ["CAM_FRONT/010", "CAM_FRONT/011", "CAM_FRONT/012", "CAM_FRONT/014"]
            row["built_as"] = ["LeftGatehouse_Canopy"]
    objects = [row for row in objects if row.get("kind") != "building"]
    building_rows = [
        ("building_right_atrium", "right foreground atrium", ["CAM_FRONT/000", "CAM_FRONT/003", "CAM_FRONT/005", "CAM_FRONT/007", "CAM_FRONT/009"], "Building_RightTower"),
        ("building_left_pavilion", "long low pavilion behind the left tree row", ["CAM_FRONT/000", "CAM_FRONT/002", "CAM_FRONT/005", "CAM_FRONT/008"], "Building_NearLeftLow"),
        ("building_gatehouse", "white gatehouse body at the left side of the gate", ["CAM_FRONT/010", "CAM_FRONT/011", "CAM_FRONT/012", "CAM_FRONT/014"], "Building_Gatehouse"),
        ("building_forward_main", "large multi-storey block straight ahead beyond the gate, on the right", ["CAM_FRONT/000", "CAM_FRONT/005", "CAM_FRONT/008", "CAM_FRONT/011", "CAM_FRONT/012"], "Building_ForwardMain"),
        ("building_distant_axis_tower", "distant pale tower on the road axis beyond the gate", ["CAM_FRONT/008", "CAM_FRONT/011", "CAM_FRONT/012", "CAM_FRONT/014"], "Building_DistantAxisTower"),
        ("building_distant_left_tower", "distant tower behind the left-side trees", ["CAM_FRONT/005", "CAM_FRONT/011", "CAM_FRONT/012", "CAM_FRONT/014"], "Building_DistantLeftTower"),
        ("building_distant_pink_tower", "pink high-rise glimpsed beyond the far-left trees", ["CAM_FRONT/005", "CAM_FRONT/008", "CAM_FRONT/011", "CAM_FRONT/012"], "Building_DistantPinkTower"),
    ]
    for ident, kind, seen, built in building_rows:
        objects.append({"id": ident, "kind": "building", "where": kind, "seen_in": seen, "built_as": [built]})
    objects.extend([
        {"id": "left_pavilion_panel_wall", "kind": "panel facade", "where": "smooth off-white panel wall with narrow dark recesses behind the left trees", "seen_in": ["CAM_FRONT/000", "CAM_FRONT/002", "CAM_FRONT/005", "CAM_FRONT/008"], "built_as": ["Building_LeftPavilionFacade"]},
        {"id": "gatehouse_body_details", "kind": "building details", "where": "upper dark panel, glazed door and notice on the white gatehouse body", "seen_in": ["CAM_FRONT/011", "CAM_FRONT/012", "CAM_FRONT/014"], "built_as": ["Building_GatehouseBodyDetails"]},
        {"id": "forward_main_panel_facade", "kind": "panel facade", "where": "beige-gray framed panel grid, dark glazing and turquoise infill on the forward block", "seen_in": ["CAM_FRONT/000", "CAM_FRONT/005", "CAM_FRONT/008", "CAM_FRONT/011", "CAM_FRONT/012"], "built_as": ["Building_ForwardMainFacade"]},
    ])
    write_new_json(RUN / "derived/objects_v003.json", {"objects": objects})
    write_new_json(RUN / "derived/cameras/outline_jobs_v002.json", [])

    recipe = {
        "vehicles": "derived/agents/vehicle_specs_v005.json",
        "street": "derived/static/street_specs_v004.json",
        "rear_road": None,
        "buildings": "derived/buildings/building_inventory_v004.json",
        "tiles": "derived/materials/surface_tiles_v004.json",
        "outline_jobs": ["derived/cameras/outline_jobs_v002.json"],
        "overrides": None,
        "composites": "derived/composites/composites_v002.json",
        "objects": "derived/objects_v003.json",
        "walls": "derived/buildings/walls_v001.json",
        "notes": "Building-focused iteration: no vehicles; all distinct left, forward, gatehouse, right foreground and distant buildings rebuilt with ego-corrected world measurements and composite facades.",
    }
    write_new_json(RUN / "derived/recipe_v004.json", recipe)
    log("specs", "building_focus_scene_assembled", vehicles=0, buildings=len(building_rows),
        objects=len(objects), recipe="derived/recipe_v004.json")
    print(json.dumps({"vehicles": 0, "buildings": len(building_rows), "objects": len(objects)}, indent=2))


if __name__ == "__main__":
    main()
