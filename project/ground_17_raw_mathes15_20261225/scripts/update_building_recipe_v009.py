"""Update v009 to the valid large-crown street spec."""

from __future__ import annotations

import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/update_building_recipe_v009.py")
    recipe = json.loads((RUN / "derived/recipe_v008.json").read_text())
    recipe["street"] = "derived/static/street_specs_v007.json"
    out = RUN / "derived/recipe_v009.json"
    write_new_json(out, recipe)
    log("specs", "building_recipe_v009_written", output=str(out))
    print(json.dumps({"out": str(out.relative_to(RUN))}, indent=2))


if __name__ == "__main__":
    main()
