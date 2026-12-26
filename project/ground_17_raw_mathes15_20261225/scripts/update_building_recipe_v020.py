"""Create recipe v020 for the targeted right-railing/building/forward-building refinement."""

from __future__ import annotations

import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/update_building_recipe_v020.py")
    recipe = json.loads((RUN / "derived/recipe_v019.json").read_text())
    recipe["buildings"] = "derived/buildings/building_inventory_v007.json"
    recipe["tiles"] = "derived/materials/surface_tiles_v008.json"
    recipe["composites"] = "derived/composites/composites_v005.json"
    recipe["notes"] = (
        "Targeted building iteration v020: 128 thin weathered railing bars, dark wet terrace and muted rust plates, five-bay lighter right atrium, and beige-gray irregular forward main facade."
    )
    out = RUN / "derived/recipe_v020.json"
    write_new_json(out, recipe)
    log("specs", "building_recipe_v020_written", output=str(out))
    print(json.dumps({"out": str(out.relative_to(RUN))}, indent=2))


if __name__ == "__main__":
    main()
