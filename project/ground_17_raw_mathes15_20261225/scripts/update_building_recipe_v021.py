"""Create final recipe v021 with the intersecting right tree removed."""

from __future__ import annotations

import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/update_building_recipe_v021.py")
    recipe = json.loads((RUN / "derived/recipe_v020.json").read_text())
    recipe["street"] = "derived/static/street_specs_v011.json"
    recipe["objects"] = "derived/objects_v008.json"
    recipe["notes"] = (
        "Targeted building iteration v021: final v020 geometry/material refinement with the intersecting right-side tree removed."
    )
    out = RUN / "derived/recipe_v021.json"
    write_new_json(out, recipe)
    log("specs", "building_recipe_v021_written", output=str(out))
    print(json.dumps({"out": str(out.relative_to(RUN))}, indent=2))


if __name__ == "__main__":
    main()
