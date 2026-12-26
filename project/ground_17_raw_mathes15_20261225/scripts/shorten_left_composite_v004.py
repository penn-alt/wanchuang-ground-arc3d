"""Trim the left pavilion facade to the final 11 m visible wall."""

from __future__ import annotations

import json
from pathlib import Path

from toolkit.ground import Ground
from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/shorten_left_composite_v004.py")
    data = json.loads((RUN / "derived/composites/composites_v003.json").read_text())
    left = next(item for item in data["objects"] if item["id"] == "Building_LeftPavilionFacade")
    parts = {part["id"]: part for part in left["parts"]}
    bay = 11.0 / 4.0
    parts["left_panel_grid"].update({"size_m": [bay - 0.05, 0.16, 5.35], "at_m": [bay / 2, -0.09, 0.0],
                                     "repeat": {"along": 4, "step_m": [bay, 0.0, 0.0]}})
    parts["left_panel_seams"].update({"repeat": {"along": 5, "step_m": [bay, 0.0, 0.0]}})
    parts["left_dark_slot_0"]["at_m"][0] = 1.35
    parts["left_dark_slot_1"]["at_m"][0] = 5.55
    parts["left_dark_slot_2"]["at_m"][0] = 9.35
    parts["left_plinth"]["size_m"][0] = 11.0
    parts["left_top_band"]["size_m"][0] = 11.0
    left["evidence"]["shape"]["source"] = (
        "Frames 0-8 show the visible uninterrupted pale wall ending before the gatehouse; its 11 m facade is split into four smooth panels."
    )
    out = RUN / "derived/composites/composites_v004.json"
    write_new_json(out, data)
    log("specs", "left_facade_shortened", output=str(out), width_m=11.0, bays=4)
    print(json.dumps({"out": str(out.relative_to(RUN))}, indent=2))


if __name__ == "__main__":
    main()
