"""Add measured overcast sun, sky and sky HDRI to the building-focused recipe."""

from __future__ import annotations

import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/enable_measured_overcast_light_v010.py")
    recipe = json.loads((RUN / "derived/recipe_v009.json").read_text())
    recipe["sun"] = "derived/light/sun_v001.json"
    recipe["sky"] = "derived/light/sky_v001.json"
    recipe["sky_hdri"] = "derived/light/sky_hdri_v002.json"
    recipe["exposure_offset"] = 0.0
    recipe["notes"] = (
        "Building refinement v010: v009 geometry with measured overcast sun/sky light and reconstructed sky HDRI background, avoiding neutral-light hard shadows."
    )
    out = RUN / "derived/recipe_v010.json"
    write_new_json(out, recipe)
    log("specs", "measured_overcast_light_enabled", output=str(out),
        sun=recipe["sun"], sky=recipe["sky"], sky_hdri=recipe["sky_hdri"])
    print(json.dumps({"out": str(out.relative_to(RUN))}, indent=2))


if __name__ == "__main__":
    main()
