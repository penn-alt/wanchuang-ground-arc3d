"""Add the required LiDAR wall/opening file to recipe v001."""

from __future__ import annotations

import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/make_recipe_v002.py")
    recipe = json.loads((RUN / "derived/recipe_v001.json").read_text())
    recipe["walls"] = "derived/buildings/walls_v001.json"
    recipe["notes"] = "First complete spec set from checkpoint A; block masses follow the measured facade fronts and leave the cross-street opening clear."
    out = RUN / "derived/recipe_v002.json"
    write_new_json(out, recipe)
    log("specs", "recipe_updated", output=str(out), walls=recipe["walls"])
    print(json.dumps({"out": str(out)}, indent=2))


if __name__ == "__main__":
    main()
