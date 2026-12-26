"""Test brighter calibrated exposure with restored occluding crowns."""

from __future__ import annotations

import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/set_exposure_crown_scene_v014.py")
    recipe = json.loads((RUN / "derived/recipe_v010.json").read_text())
    recipe["exposure_offset"] = 1.5
    recipe["notes"] = "v014: restored measured crowns with measured overcast light and +1.5 stop exposure calibration."
    out = RUN / "derived/recipe_v014.json"
    write_new_json(out, recipe)
    log("specs", "crown_scene_exposure_applied", output=str(out), exposure_offset=1.5)
    print(json.dumps({"out": str(out.relative_to(RUN))}, indent=2))


if __name__ == "__main__":
    main()
