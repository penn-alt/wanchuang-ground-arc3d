"""Refine right-atrium and forward-main building massing parameters and base colours."""

from __future__ import annotations

import copy
import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/refine_three_building_specs_v020.py")
    inventory = json.loads((RUN / "derived/buildings/building_inventory_v006.json").read_text())
    by_id = {row["id"]: json.loads((RUN / row["path"]).read_text()) for row in inventory["objects"]}

    right = copy.deepcopy(by_id["Building_RightTower"])
    right["bay_count"] = 5
    right["brick_color"] = [0.61, 0.61, 0.58]
    right["side_colors"] = {
        "front": [0.61, 0.61, 0.58], "start": [0.59, 0.59, 0.56],
        "end": [0.57, 0.58, 0.56], "back": [0.56, 0.57, 0.55],
    }
    right["evidence"]["facade"]["source"] = (
        "Frames 3-9: one broad smooth off-white facade with five large panel bays, light reflective glazing, a louver bank and three soft pink infill panels."
    )

    forward = copy.deepcopy(by_id["Building_ForwardMain"])
    forward["brick_color"] = [0.43, 0.42, 0.37]
    forward["side_colors"] = {
        "front": [0.43, 0.42, 0.37], "start": [0.42, 0.41, 0.36],
        "end": [0.41, 0.40, 0.35], "back": [0.40, 0.39, 0.34],
    }
    forward["evidence"]["facade"]["source"] = (
        "Frames 0-12 corrected depth view: beige-gray concrete panel grid with irregular vertical/horizontal glazing, pale frames and turquoise infill panes."
    )

    paths = {row["id"]: row["path"] for row in inventory["objects"]}
    paths["Building_RightTower"] = "derived/buildings/Building_RightTower/spec_v005.json"
    paths["Building_ForwardMain"] = "derived/buildings/Building_ForwardMain/spec_v002.json"
    write_new_json(RUN / paths["Building_RightTower"], right)
    write_new_json(RUN / paths["Building_ForwardMain"], forward)
    out = {"objects": [{"id": row["id"], "path": paths[row["id"]]} for row in inventory["objects"]]}
    write_new_json(RUN / "derived/buildings/building_inventory_v007.json", out)
    log("specs", "three_building_specs_refined", inventory="derived/buildings/building_inventory_v007.json",
        right_bays=5, right_color=right["brick_color"], forward_color=forward["brick_color"])
    print(json.dumps({"inventory": "derived/buildings/building_inventory_v007.json"}, indent=2))


if __name__ == "__main__":
    main()
