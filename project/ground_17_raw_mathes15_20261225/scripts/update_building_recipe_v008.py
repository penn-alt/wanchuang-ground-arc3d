"""Create v008 with restored measured foliage and calibrated road brightness."""

from __future__ import annotations

import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/update_building_recipe_v008.py")
    recipe = json.loads((RUN / "derived/recipe_v007.json").read_text())
    recipe["street"] = "derived/static/street_specs_v006.json"
    recipe["tiles"] = "derived/materials/surface_tiles_v007.json"
    recipe["objects"] = "derived/objects_v006.json"
    recipe["notes"] = (
        "Building refinement v008: v007 buildings plus seven restored measured occluding tree crowns and calibrated road luminance."
    )
    out = RUN / "derived/recipe_v008.json"
    write_new_json(out, recipe)
    log("specs", "building_recipe_v008_written", output=str(out))
    print(json.dumps({"out": str(out.relative_to(RUN))}, indent=2))


if __name__ == "__main__":
    main()
