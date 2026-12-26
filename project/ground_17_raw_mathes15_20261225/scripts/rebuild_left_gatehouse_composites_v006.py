"""Rebuild the gatehouse body details and large canopy from multi-view semantic measurements."""

from __future__ import annotations

import copy
import json
import math
from pathlib import Path

import numpy as np

from toolkit.ground import Ground
from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def box(ident: str, size: list[float], at: list[float], color: list[float], roughness: float = 0.5,
        texture: dict | None = None) -> dict:
    part = {"id": ident, "shape": "box", "size_m": size, "at_m": at, "color": color, "roughness": roughness}
    if texture:
        part["texture"] = texture
    return part


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/rebuild_left_gatehouse_composites_v006.py")
    data = copy.deepcopy(json.loads((RUN / "derived/composites/composites_v005.json").read_text()))
    objects = {obj["id"]: obj for obj in data["objects"]}
    world = json.loads((RUN / "derived/geometry/world_v001.json").read_text())
    axis, lateral = np.asarray(world["street_axis_xy"], float), np.asarray(world["street_lateral_xy"], float)
    ground = Ground.load(RUN, world)

    def xy(s: float, t: float) -> list[float]:
        p = axis * s + lateral * t
        return [float(p[0]), float(p[1])]

    axis_heading = math.degrees(math.atan2(float(axis[1]), float(axis[0])))
    lateral_heading = math.degrees(math.atan2(float(lateral[1]), float(lateral[0])))

    # Gatehouse details: composite +x follows +t across the front; +y points toward the camera.
    body = objects["Building_GatehouseBodyDetails"]
    body_origin = xy(29.28, 7.62)
    white = [0.65, 0.66, 0.65]
    seam = [0.40, 0.41, 0.40]
    body_parts = [
        box("gate_front_panel", [2.28, 0.16, 4.96], [1.15, 0.08, 0.0], white, 0.42,
            {"variation": 0.10, "bump": 0.05, "scale_m": 1.35}),
        box("gate_front_vertical_seam", [0.035, 0.04, 4.88], [0.58, 0.18, 0.04], seam, 0.58),
        box("gate_front_upper_band", [2.28, 0.08, 0.14], [1.15, 0.20, 2.91], seam, 0.55),
        box("gate_upper_dark_panel", [0.72, 0.07, 0.78], [0.72, 0.20, 3.15], [0.045, 0.055, 0.055], 0.48),
        box("gate_door_recess", [0.98, 0.07, 2.22], [1.15, 0.20, 0.20], [0.26, 0.27, 0.26], 0.58),
        box("gate_door_glazing", [0.82, 0.08, 2.04], [1.15, 0.25, 0.29], [0.085, 0.14, 0.15], 0.20),
        box("gate_door_mullion", [0.045, 0.07, 2.04], [1.15, 0.30, 0.29], [0.32, 0.33, 0.32], 0.42),
        box("gate_blue_notice", [0.50, 0.06, 0.60], [1.65, 0.27, 1.82], [0.04, 0.14, 0.40], 0.5),
        box("gate_white_notice", [0.34, 0.055, 0.44], [1.63, 0.27, 2.32], [0.58, 0.59, 0.58], 0.52),
        box("gate_base_band", [2.30, 0.12, 0.18], [1.15, 0.18, 0.0], [0.30, 0.31, 0.30], 0.8),
        # Road-facing side wall, extending 3.95 m away from the camera-facing front.
        box("gate_side_panel", [0.14, 3.95, 4.96], [0.0, -1.92, 0.0], white, 0.46,
            {"variation": 0.10, "bump": 0.05, "scale_m": 1.35}),
        box("gate_side_base", [0.16, 3.96, 0.18], [-0.02, -1.92, 0.0], [0.29, 0.30, 0.29], 0.8),
    ]
    body["origin_xy"] = body_origin
    body["base_z"] = float(ground.z(*body_origin))
    body["heading_deg"] = lateral_heading
    body["parts"] = body_parts
    body["evidence"] = {
        "shape": {"source": "SAM entrance/pillar masks: camera-facing front at s=29.3 m with centered glazed door, dark upper panel and blue notice; road-facing wall extends to s=33.2 m", "confidence": "lidar"},
        "position": {"source": "gatehouse-semantic-consistency-v001 (5 entrance views, 3 pillar views)", "confidence": "triangulated"},
    }

    # The canopy is one 15 x 4.4 m roof plane at z=5.17 m, not a small booth-sized awning.
    canopy = objects["LeftGatehouse_Canopy"]
    canopy_origin = xy(22.0, 4.80)
    roof_color = [0.66, 0.67, 0.66]
    soffit_color = [0.47, 0.48, 0.47]
    beam_color = [0.34, 0.35, 0.34]
    canopy_parts = [
        box("canopy_roof_slab", [15.0, 4.40, 0.22], [7.50, 2.20, 5.02], roof_color, 0.38,
            {"variation": 0.08, "bump": 0.04, "scale_m": 1.8}),
        box("canopy_light_soffit", [14.72, 4.12, 0.065], [7.50, 2.20, 4.955], soffit_color, 0.58),
        box("canopy_fascia_front", [15.0, 0.10, 0.24], [7.50, 0.05, 5.00], [0.59, 0.60, 0.59], 0.42),
        box("canopy_fascia_side", [0.10, 4.40, 0.24], [0.05, 2.20, 5.00], [0.59, 0.60, 0.59], 0.42),
        box("canopy_cross_beam_0", [0.12, 4.18, 0.15], [2.50, 2.20, 4.81], beam_color, 0.60),
        box("canopy_cross_beam_1", [0.12, 4.18, 0.15], [7.50, 2.20, 4.81], beam_color, 0.60),
        box("canopy_cross_beam_2", [0.12, 4.18, 0.15], [12.50, 2.20, 4.81], beam_color, 0.60),
        box("canopy_long_beam_0", [14.72, 0.12, 0.15], [7.50, 0.95, 4.81], beam_color, 0.60),
        box("canopy_long_beam_1", [14.72, 0.12, 0.15], [7.50, 3.45, 4.81], beam_color, 0.60),
        # Stable measured large support at s=22.2 m, t=6.68 m.
        box("canopy_left_pier", [0.46, 0.46, 5.02], [0.25, 1.88, 0.0], [0.65, 0.66, 0.65], 0.42,
            {"variation": 0.10, "bump": 0.05, "scale_m": 1.2}),
        box("canopy_left_pier_base", [0.52, 0.52, 0.20], [0.25, 1.88, 0.0], [0.30, 0.31, 0.30], 0.78),
    ]
    canopy["origin_xy"] = canopy_origin
    canopy["base_z"] = float(ground.z(*canopy_origin))
    canopy["heading_deg"] = axis_heading
    canopy["parts"] = canopy_parts
    canopy["evidence"] = {
        "shape": {"source": "roof/awning masks over 8 views: stable z=5.17 m plane (spread 0.041 m), s about 22-37 m, t about 4.8-9.2 m; white top, light soffit and visible beam grid", "confidence": "lidar"},
        "position": {"source": "gatehouse-semantic-consistency-v001; large left support at s=22.2 m, t=6.68 m", "confidence": "lidar"},
    }

    out = RUN / "derived/composites/composites_v006.json"
    write_new_json(out, data)
    log("specs", "left_gatehouse_composites_rebuilt", output=str(out), body_parts=len(body_parts),
        canopy_parts=len(canopy_parts), canopy_size_m=[15.0, 4.4], canopy_z=[5.02, 5.24],
        left_pier_st=[22.2, 6.68], gate_front_s=29.3)
    print(json.dumps({"out": str(out.relative_to(RUN)), "body_parts": len(body_parts),
                      "canopy_parts": len(canopy_parts)}, indent=2))


if __name__ == "__main__":
    main()
