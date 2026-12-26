"""Create the v007 building-focused recipe after skyline pruning."""

from __future__ import annotations

import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/update_building_recipe_v007.py")
    recipe = json.loads((RUN / "derived/recipe_v006.json").read_text())
    recipe["buildings"] = "derived/buildings/building_inventory_v006.json"
    recipe["tiles"] = "derived/materials/surface_tiles_v006.json"
    recipe["composites"] = "derived/composites/composites_v004.json"
    recipe["objects"] = "derived/objects_v005.json"
    recipe["notes"] = (
        "Building refinement v007: vehicle-free; shortened left pavilion, gatehouse-first late-frame sequence, one forward main block and curated distant skyline."
    )
    out = RUN / "derived/recipe_v007.json"
    write_new_json(out, recipe)
    log("specs", "building_recipe_v007_written", output=str(out))
    print(json.dumps({"out": str(out.relative_to(RUN))}, indent=2))


if __name__ == "__main__":
    main()
