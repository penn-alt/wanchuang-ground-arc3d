"""Apply an exposure calibration to the measured overcast light."""

from __future__ import annotations

import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/set_exposure_offset_v012.py")
    recipe = json.loads((RUN / "derived/recipe_v011.json").read_text())
    recipe["exposure_offset"] = 0.8
    recipe["notes"] = "v012 exposure calibration: +0.8 stop on the measured overcast v007 scene to match photo brightness."
    out = RUN / "derived/recipe_v012.json"
    write_new_json(out, recipe)
    log("specs", "exposure_offset_applied", output=str(out), exposure_offset=0.8)
    print(json.dumps({"out": str(out.relative_to(RUN)), "exposure_offset": 0.8}, indent=2))


if __name__ == "__main__":
    main()
