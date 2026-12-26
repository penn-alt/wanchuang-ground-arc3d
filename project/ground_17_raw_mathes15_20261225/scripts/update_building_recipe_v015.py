"""Create v015 from the v012 light/exposure baseline with added foreground vegetation."""

from __future__ import annotations

import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/update_building_recipe_v015.py")
    recipe = json.loads((RUN / "derived/recipe_v012.json").read_text())
    recipe["street"] = "derived/static/street_specs_v008.json"
    recipe["objects"] = "derived/objects_v007.json"
    recipe["notes"] = "Building refinement v015: measured-light/exposure v012 geometry plus left planted verge and corrected foreground crown envelopes."
    out = RUN / "derived/recipe_v015.json"
    write_new_json(out, recipe)
    log("specs", "building_recipe_v015_written", output=str(out))
    print(json.dumps({"out": str(out.relative_to(RUN))}, indent=2))


if __name__ == "__main__":
    main()
