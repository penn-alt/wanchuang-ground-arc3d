"""Point the building-focused recipe at the corrected carriageway-only gate geometry."""

from __future__ import annotations

import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/update_building_focus_recipe_v005.py")
    recipe = json.loads((RUN / "derived/recipe_v004.json").read_text())
    recipe["street"] = "derived/static/street_specs_v005.json"
    out = RUN / "derived/recipe_v005.json"
    write_new_json(out, recipe)
    log("specs", "building_focus_recipe_updated", output=str(out), street=recipe["street"])
    print(json.dumps({"out": str(out.relative_to(RUN))}, indent=2))


if __name__ == "__main__":
    main()
