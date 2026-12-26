"""Combine restored crowns and measured overcast light with calibrated exposure."""

from __future__ import annotations

import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/set_exposure_on_crown_scene_v013.py")
    recipe = json.loads((RUN / "derived/recipe_v010.json").read_text())
    recipe["exposure_offset"] = 0.8
    recipe["notes"] = "v013: restored large measured crowns plus measured overcast light and +0.8 stop exposure calibration."
    out = RUN / "derived/recipe_v013.json"
    write_new_json(out, recipe)
    log("specs", "crown_scene_exposure_applied", output=str(out), exposure_offset=0.8)
    print(json.dumps({"out": str(out.relative_to(RUN))}, indent=2))


if __name__ == "__main__":
    main()
