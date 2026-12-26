"""Create recipe v022 for the semantically rebuilt left gatehouse and canopy."""

from __future__ import annotations

import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/update_left_gatehouse_recipe_v022.py")
    recipe = json.loads((RUN / "derived/recipe_v021.json").read_text())
    recipe["buildings"] = "derived/buildings/building_inventory_v008.json"
    recipe["tiles"] = "derived/materials/surface_tiles_v009.json"
    recipe["composites"] = "derived/composites/composites_v006.json"
    recipe["notes"] = (
        "Left gatehouse rebuild v022 from SAM roof/awning/entrance/pillar masks and multi-view ego-corrected depth consistency: rotated body, measured 15x4.4 m canopy at z=5.17 m, and stable left pier."
    )
    out = RUN / "derived/recipe_v022.json"
    write_new_json(out, recipe)
    log("specs", "left_gatehouse_recipe_v022_written", output=str(out))
    print(json.dumps({"out": str(out.relative_to(RUN))}, indent=2))


if __name__ == "__main__":
    main()
