"""Test measured overcast light on the lean v007 scene without the large crown experiment."""

from __future__ import annotations

import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/test_measured_light_on_v007_v011.py")
    recipe = json.loads((RUN / "derived/recipe_v007.json").read_text())
    recipe["sun"] = "derived/light/sun_v001.json"
    recipe["sky"] = "derived/light/sky_v001.json"
    recipe["sky_hdri"] = "derived/light/sky_hdri_v002.json"
    recipe["exposure_offset"] = 0.0
    recipe["notes"] = "Controlled test for v011: v007 lean building geometry with measured overcast sun, sky and reconstructed sky HDRI."
    out = RUN / "derived/recipe_v011.json"
    write_new_json(out, recipe)
    log("specs", "v007_measured_light_test_written", output=str(out))
    print(json.dumps({"out": str(out.relative_to(RUN))}, indent=2))


if __name__ == "__main__":
    main()
