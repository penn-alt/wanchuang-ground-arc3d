"""Write the first scene-object accounting and the first executable recipe."""

from __future__ import annotations

import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/make_objects_and_recipe_v001.py")
    street = json.loads((RUN / "derived/static/street_specs_v002.json").read_text())
    buildings = json.loads((RUN / "derived/buildings/building_inventory_v002.json").read_text())

    objects = [
        {"id": "moving_white_sedan", "kind": "moving vehicle", "where": "driveway centre moving toward the right ramp",
         "seen_in": ["CAM_FRONT/000", "CAM_FRONT/008", "CAM_FRONT/012"], "built_as": ["Vehicle_MovingWhiteSedan"]},
        {"id": "parked_white_suv", "kind": "parked vehicle", "where": "left planting strip beyond the fence",
         "seen_in": ["CAM_FRONT/012", "CAM_FRONT/014"], "built_as": ["Vehicle_ParkedWhiteSUV"]},
        {"id": "curbs_and_sidewalks", "kind": "curbs and sidewalks", "where": "both sides of the driveway",
         "seen_in": ["CAM_FRONT/000", "CAM_FRONT/006"], "built_as": ["street:curb_fits", "street:slabs"]},
        {"id": "broken_white_line", "kind": "road paint", "where": "approach lane, first 18 m",
         "seen_in": ["CAM_FRONT/000", "CAM_FRONT/006", "CAM_FRONT/008"], "built_as": ["street:lane_lines"]},
    ]
    for row in buildings["objects"]:
        objects.append({
            "id": row["id"], "kind": "building",
            "where": "street front or visible background massing",
            "seen_in": ["CAM_FRONT/002", "CAM_FRONT/006", "CAM_FRONT/011"],
            "built_as": [row["id"]],
        })
    tree_frames = {
        "Tree_L02": "008", "Tree_L03": "008", "Tree_L04": "008", "Tree_L05": "008", "Tree_L06": "008",
        "Tree_L07": "008", "Tree_L08": "008", "Tree_L09": "008", "Tree_L12": "008", "Tree_L15": "000",
        "Tree_L16": "000", "Tree_L17": "000", "Tree_L18": "000", "Tree_L21": "011", "Tree_L24": "000",
    }
    for item in street["objects"]:
        if item["kind"] == "tree":
            objects.append({
                "id": item["id"].lower().replace("_", "_"), "kind": "tree",
                "where": f"planted roadside position {item['location'][:2]}",
                "seen_in": [f"CAM_FRONT/{tree_frames[item['id']]}"], "built_as": [item["id"]],
            })
        elif item["kind"] in ("cone", "lamp"):
            objects.append({
                "id": item["id"].lower(), "kind": item["kind"],
                "where": f"driveway position {item['location'][:2]}",
                "seen_in": ["CAM_FRONT/008", "CAM_FRONT/011", "CAM_FRONT/014"], "built_as": [item["id"]],
            })
    objects.extend([
        {"id": "right_retaining_wall", "kind": "retaining wall", "where": "right edge of the approach ramp",
         "seen_in": ["CAM_FRONT/000", "CAM_FRONT/006", "CAM_FRONT/011"],
         "omitted": "The first spec has no steel-and-concrete retaining-wall kind; adding a false hedge or fence would misstate its height and geometry."},
        {"id": "ramp_metal_railing", "kind": "railing", "where": "top of the right ramp",
         "seen_in": ["CAM_FRONT/006", "CAM_FRONT/011"],
         "omitted": "This is a terrace handrail, not a bridge; a composite assembly is left for a later revision."},
        {"id": "gate_booth_canopy", "kind": "canopy", "where": "gatehouse above the cross street",
         "seen_in": ["CAM_FRONT/011", "CAM_FRONT/014"],
         "omitted": "The supported building styles do not provide this cantilevered canopy; the gatehouse body is built separately."},
        {"id": "left_planters", "kind": "planter", "where": "guard booth and left planting edge",
         "seen_in": ["CAM_FRONT/012", "CAM_FRONT/014"],
         "omitted": "Planter geometry is recorded as a later composite-object task in this first build."},
        {"id": "vehicle_gate_barrier", "kind": "barrier", "where": "cross-street entrance",
         "seen_in": ["CAM_FRONT/012", "CAM_FRONT/013", "CAM_FRONT/014"],
         "omitted": "No supported street-barrier kind exists in this trial; it is accounted for explicitly rather than substituted."},
        {"id": "unreadable_gate_signs", "kind": "sign assembly", "where": "guard booth and driveway gate",
         "seen_in": ["CAM_FRONT/011", "CAM_FRONT/014"],
         "omitted": "The lettering is not legible in the supplied frames, so no invented text is placed."},
    ])

    write_new_json(RUN / "derived/objects_v001.json", {"objects": objects})
    recipe = {
        "vehicles": "derived/agents/vehicle_specs_v004.json",
        "street": "derived/static/street_specs_v002.json",
        "rear_road": None,
        "buildings": "derived/buildings/building_inventory_v002.json",
        "tiles": "derived/materials/surface_tiles_v002.json",
        "outline_jobs": ["derived/cameras/outline_jobs_v001.json"],
        "overrides": None,
        "objects": "derived/objects_v001.json",
        "notes": "First complete spec set from checkpoint A: measured road/ground, five building masses, two SAM3D vehicles, 15 LiDAR trees, six cones and two lamp poles.",
    }
    write_new_json(RUN / "derived/recipe_v001.json", recipe)
    log("specs", "objects_and_recipe_written", objects=len(objects), recipe="derived/recipe_v001.json")
    print(json.dumps({"objects": len(objects), "recipe": "derived/recipe_v001.json"}, indent=2))


if __name__ == "__main__":
    main()
