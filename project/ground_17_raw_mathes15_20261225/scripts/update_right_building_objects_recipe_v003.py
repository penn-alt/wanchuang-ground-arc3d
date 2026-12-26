"""Register the rebuilt right foreground building, terrace and railing in the next recipe."""

from __future__ import annotations

import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/update_right_building_objects_recipe_v003.py")
    objects_data = json.loads((RUN / "derived/objects_v001.json").read_text())
    for row in objects_data["objects"]:
        if row["id"] == "right_retaining_wall":
            row.pop("omitted", None)
            row["where"] = "right side of the driveway, s about 8.8-30.3 m, sloping retaining terrace under the building"
            row["seen_in"] = ["CAM_FRONT/003", "CAM_FRONT/005", "CAM_FRONT/007", "CAM_FRONT/009"]
            row["built_as"] = ["RightBuilding_Terrace"]
        elif row["id"] == "ramp_metal_railing":
            row.pop("omitted", None)
            row["where"] = "top edge of the right side retaining terrace, plus return railing and chain at the near end"
            row["seen_in"] = ["CAM_FRONT/003", "CAM_FRONT/005", "CAM_FRONT/007", "CAM_FRONT/009"]
            row["built_as"] = ["RightBuilding_Railing"]
    if not any(row["id"] == "right_building_panel_facade" for row in objects_data["objects"]):
        objects_data["objects"].append({
            "id": "right_building_panel_facade",
            "kind": "panel facade",
            "where": "right foreground building front: smooth light panels, broad glazing, pink infill panels, louver and notice plates",
            "seen_in": ["CAM_FRONT/003", "CAM_FRONT/005", "CAM_FRONT/007", "CAM_FRONT/009"],
            "built_as": ["Building_RightAtriumFacade"],
        })
    write_new_json(RUN / "derived/objects_v002.json", objects_data)

    recipe = json.loads((RUN / "derived/recipe_v002.json").read_text())
    recipe["buildings"] = "derived/buildings/building_inventory_v003.json"
    recipe["tiles"] = "derived/materials/surface_tiles_v003.json"
    recipe["composites"] = "derived/composites/composites_v001.json"
    recipe["objects"] = "derived/objects_v002.json"
    recipe["notes"] = "Right foreground building iteration: measured facade plane, smooth panel/facade composite, sloped concrete terrace, rust plates and complete terrace/return railing."
    write_new_json(RUN / "derived/recipe_v003.json", recipe)
    log("specs", "right_building_registered", objects="derived/objects_v002.json", recipe="derived/recipe_v003.json",
        built=["Building_RightAtriumFacade", "RightBuilding_Terrace", "RightBuilding_Railing"])
    print(json.dumps({"objects": "derived/objects_v002.json", "recipe": "derived/recipe_v003.json"}, indent=2))


if __name__ == "__main__":
    main()
