"""Trim the left pavilion facade and gate canopy to match the frames 8-15 approach."""

from __future__ import annotations

import copy
import json
import math
from pathlib import Path

import numpy as np

from toolkit.ground import Ground
from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/refine_front_and_gate_composites_v003.py")
    world = json.loads((RUN / "derived/geometry/world_v001.json").read_text())
    axis = np.asarray(world["street_axis_xy"], float)
    lateral = np.asarray(world["street_lateral_xy"], float)
    ground = Ground.load(RUN, world)

    def xy(s: float, t: float) -> list[float]:
        p = axis * s + lateral * t
        return [float(p[0]), float(p[1])]

    objects = json.loads((RUN / "derived/composites/composites_v002.json").read_text())["objects"]
    left = next(item for item in objects if item["id"] == "Building_LeftPavilionFacade")
    origin = xy(13.0, 6.92)
    left["origin_xy"] = origin
    left["base_z"] = float(ground.z(*origin))
    left_parts = {part["id"]: part for part in left["parts"]}
    bay = 15.0 / 5.0
    left_parts["left_panel_grid"].update({
        "size_m": [bay - 0.05, 0.16, 5.35], "at_m": [bay / 2, -0.09, 0.0],
        "repeat": {"along": 5, "step_m": [bay, 0.0, 0.0]},
    })
    left_parts["left_panel_seams"].update({"repeat": {"along": 6, "step_m": [bay, 0.0, 0.0]}, "size_m": [0.035, 0.045, 5.27]})
    left_parts["left_dark_slot_0"]["at_m"][0] = 1.55
    left_parts["left_dark_slot_1"]["at_m"][0] = 6.35
    left_parts["left_dark_slot_2"]["at_m"][0] = 12.15
    left_parts["left_plinth"]["size_m"][0] = 15.0
    left_parts["left_top_band"].update({"size_m": [15.0, 0.38, 0.18], "at_m": [0.0, -0.12, 5.17]})
    left["evidence"]["shape"]["source"] = (
        "Frames 0-8: 15 m smooth off-white panel wall ending before the gatehouse, with vertical seams, narrow dark recesses and top band."
    )

    canopy = next(item for item in objects if item["id"] == "LeftGatehouse_Canopy")
    canopy_origin = xy(30.0, 7.05)
    canopy["origin_xy"] = canopy_origin
    canopy["base_z"] = float(ground.z(*canopy_origin))
    parts = {part["id"]: part for part in canopy["parts"]}
    parts["canopy_white_roof"].update({"size_m": [4.70, 4.55, 0.18], "at_m": [0.0, -2.35, 4.52]})
    parts["canopy_dark_soffit"].update({"size_m": [4.45, 4.30, 0.065], "at_m": [0.0, -2.30, 4.46]})
    parts["canopy_column_road"].update({"size_m": [0.22, 0.22, 4.46], "at_m": [1.95, -4.30, 0.0]})
    parts["canopy_column_inner"].update({"size_m": [0.22, 0.22, 4.46], "at_m": [1.95, -0.48, 0.0]})
    parts["canopy_front_fascia"].update({"size_m": [4.70, 0.08, 0.22], "at_m": [0.0, -4.62, 4.48]})
    canopy["evidence"]["shape"]["source"] = (
        "Frames 8-15: compact white cantilever canopy over the gatehouse body, with a dark soffit and one visible road-side support."
    )

    out = RUN / "derived/composites/composites_v003.json"
    write_new_json(out, {"objects": objects})
    log("specs", "front_and_gate_composites_refined", output=str(out), left_pavilion_width_m=15.0,
        canopy_size_m=[4.70, 4.55], canopy_base_z=4.46)
    print(json.dumps({"out": str(out.relative_to(RUN))}, indent=2))


if __name__ == "__main__":
    main()
