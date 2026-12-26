"""Point recipe v006 at the refined building inventory and composites."""

from __future__ import annotations

import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/update_building_recipe_v006.py")
    recipe = json.loads((RUN / "derived/recipe_v005.json").read_text())
    recipe["buildings"] = "derived/buildings/building_inventory_v005.json"
    recipe["tiles"] = "derived/materials/surface_tiles_v005.json"
    recipe["composites"] = "derived/composites/composites_v003.json"
    recipe["notes"] = (
        "Building refinement v006: vehicle-free; shortened left pavilion, refined gatehouse canopy, one dominant forward main block and subdued distant towers."
    )
    out = RUN / "derived/recipe_v006.json"
    write_new_json(out, recipe)
    log("specs", "building_recipe_v006_written", output=str(out))
    print(json.dumps({"out": str(out.relative_to(RUN))}, indent=2))


if __name__ == "__main__":
    main()
