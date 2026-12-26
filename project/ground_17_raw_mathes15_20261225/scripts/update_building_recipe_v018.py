"""Create a clean v012 build with only the measured left ground-cover strip added."""

from __future__ import annotations

import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/update_building_recipe_v018.py")
    recipe = json.loads((RUN / "derived/recipe_v012.json").read_text())
    recipe["street"] = "derived/static/street_specs_v009.json"
    recipe["objects"] = "derived/objects_v007.json"
    recipe["notes"] = "Building refinement v018: best v007/v012 geometry and calibrated overcast light, plus only the measured left ground-cover strip."
    out = RUN / "derived/recipe_v018.json"
    write_new_json(out, recipe)
    log("specs", "building_recipe_v018_written", output=str(out))
    print(json.dumps({"out": str(out.relative_to(RUN))}, indent=2))


if __name__ == "__main__":
    main()
