"""Extend the v001 right-building composites to every distinct visible building."""

from __future__ import annotations

import copy
import json
import math
from pathlib import Path

import numpy as np

from toolkit.ground import Ground
from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def box(ident: str, size: list[float], at: list[float], color: list[float], *, roughness: float = 0.65,
        repeat: dict | None = None, texture: dict | None = None) -> dict:
    part = {"id": ident, "shape": "box", "size_m": size, "at_m": at, "color": color, "roughness": roughness}
    if repeat:
        part["repeat"] = repeat
    if texture:
        part["texture"] = texture
    return part


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/expand_all_building_composites_v002.py")
    world = json.loads((RUN / "derived/geometry/world_v001.json").read_text())
    axis = np.asarray(world["street_axis_xy"], dtype=float)
    lateral = np.asarray(world["street_lateral_xy"], dtype=float)
    ground = Ground.load(RUN, world)

    def xy(s: float, t: float) -> list[float]:
        point = axis * s + lateral * t
        return [float(point[0]), float(point[1])]

    axis_heading = math.degrees(math.atan2(float(axis[1]), float(axis[0])))
    lateral_heading = math.degrees(math.atan2(float(lateral[1]), float(lateral[0])))

    objects = json.loads((RUN / "derived/composites/composites_v001.json").read_text())["objects"]
    right_facade = next(item for item in objects if item["id"] == "Building_RightAtriumFacade")
    # Correct the right foreground facade after restoring ego-local scan coordinates.
    facade_origin = xy(13.1, -9.05)
    bay = 18.4 / 6.0
    right_facade["origin_xy"] = facade_origin
    right_facade["base_z"] = float(ground.z(*facade_origin))
    parts = {part["id"]: part for part in right_facade["parts"]}
    parts["panel_grid"].update({"size_m": [bay - 0.07, 0.16, 8.85], "at_m": [bay / 2, 0.10, 0.0],
                                "repeat": {"along": 6, "step_m": [bay, 0.0, 0.0]}})
    parts["lower_glazing"].update({"size_m": [2.08, 0.08, 2.45], "at_m": [bay / 2, 0.24, 1.95],
                                   "repeat": {"along": 6, "step_m": [bay, 0.0, 0.0]}})
    parts["upper_glazing"].update({"size_m": [2.08, 0.08, 2.40], "at_m": [bay / 2, 0.24, 5.40],
                                   "repeat": {"along": 6, "step_m": [bay, 0.0, 0.0]}})
    parts["panel_joints"].update({"repeat": {"along": 7, "step_m": [bay, 0.0, 0.0]}})
    parts["horizontal_joint_low"]["size_m"][0] = 18.4
    parts["horizontal_joint_high"]["size_m"][0] = 18.4
    parts["louver_back"]["at_m"][0] = bay * 3.5
    parts["louver_slats"]["at_m"][0] = bay * 3.5
    parts["pink_mid_lower"]["at_m"][0] = 7.85
    parts["pink_mid_upper"]["at_m"][0] = 7.85

    panel = [0.55, 0.56, 0.55]
    seam = [0.31, 0.32, 0.31]
    left_items = [
        box("left_panel_grid", [3.125 - 0.05, 0.16, 5.60], [1.5625, -0.09, 0.0], [0.55, 0.56, 0.55], roughness=0.46,
            repeat={"along": 8, "step_m": [3.125, 0.0, 0.0]}, texture={"variation": 0.10, "bump": 0.05, "scale_m": 1.6}),
        box("left_panel_seams", [0.035, 0.045, 5.52], [0.0, -0.18, 0.04], seam, roughness=0.58,
            repeat={"along": 9, "step_m": [3.125, 0.0, 0.0]}),
        box("left_dark_slot_0", [0.42, 0.08, 1.48], [1.70, -0.19, 1.25], [0.12, 0.14, 0.13], roughness=0.58),
        box("left_dark_slot_1", [0.42, 0.08, 1.48], [7.05, -0.19, 1.25], [0.12, 0.14, 0.13], roughness=0.58),
        box("left_dark_slot_2", [0.42, 0.08, 1.48], [15.30, -0.19, 1.25], [0.12, 0.14, 0.13], roughness=0.58),
        box("left_plinth", [25.0, 0.12, 0.22], [0.0, -0.17, 0.0], [0.23, 0.24, 0.23], roughness=0.84),
        box("left_top_band", [25.0, 0.38, 0.18], [0.0, -0.12, 5.38], [0.37, 0.38, 0.36], roughness=0.68),
    ]
    left_origin = xy(13.0, 6.92)
    left_facade = {
        "id": "Building_LeftPavilionFacade",
        "category": "buildings", "kind": "composite", "origin_xy": left_origin,
        "base_z": float(ground.z(*left_origin)), "heading_deg": axis_heading, "parts": left_items,
        "evidence": {
            "shape": {"source": "corrected building_03 world points and frames 0-8: long smooth off-white wall with vertical panel seams, narrow dark recesses and a continuous top band", "confidence": "lidar"},
            "position": {"source": "t about 7 m, s 13-38 m after ego translation was restored", "confidence": "lidar"},
        },
    }

    gate_origin = xy(27.8, 7.12)
    gate_body_parts = [
        box("gate_body_panels", [4.08, 0.16, 4.82], [2.10, -0.09, 0.0], [0.60, 0.61, 0.60], roughness=0.42,
            texture={"variation": 0.08, "bump": 0.04, "scale_m": 1.2}),
        box("gate_body_upper_dark", [0.72, 0.07, 0.78], [1.35, -0.20, 3.15], [0.055, 0.065, 0.065], roughness=0.48),
        box("gate_body_glazed_door", [0.92, 0.08, 2.18], [2.92, -0.20, 0.25], [0.10, 0.15, 0.16], roughness=0.24),
        box("gate_body_blue_notice", [0.48, 0.06, 0.58], [3.45, -0.25, 1.82], [0.04, 0.14, 0.40], roughness=0.5),
        box("gate_body_base_band", [4.10, 0.12, 0.20], [2.10, -0.18, 0.0], [0.28, 0.29, 0.28], roughness=0.8),
    ]
    gate_details = {
        "id": "Building_GatehouseBodyDetails",
        "category": "buildings", "kind": "composite", "origin_xy": gate_origin,
        "base_z": float(ground.z(*gate_origin)), "heading_deg": axis_heading, "parts": gate_body_parts,
        "evidence": {
            "shape": {"source": "frames 10-14 show a tall white panel booth with an upper dark square, glazed door and blue notice plate", "confidence": "image-review"},
            "position": {"source": "corrected building_03 points at s about 28-32 m and the gate-side body", "confidence": "triangulated"},
        },
    }

    canopy_origin = xy(30.3, 7.05)
    canopy_parts = [
        box("canopy_white_roof", [5.35, 5.30, 0.22], [0.0, -2.72, 4.82], [0.63, 0.64, 0.63], roughness=0.38,
            texture={"variation": 0.06, "bump": 0.03, "scale_m": 1.5}),
        box("canopy_dark_soffit", [5.10, 5.05, 0.075], [0.0, -2.68, 4.74], [0.22, 0.23, 0.22], roughness=0.66),
        box("canopy_column_road", [0.26, 0.26, 4.74], [2.25, -4.92, 0.0], [0.59, 0.60, 0.59], roughness=0.44),
        box("canopy_column_inner", [0.26, 0.26, 4.74], [2.25, -0.62, 0.0], [0.59, 0.60, 0.59], roughness=0.44),
        box("canopy_front_fascia", [5.35, 0.10, 0.30], [0.0, -5.30, 4.78], [0.58, 0.59, 0.58], roughness=0.4),
    ]
    canopy = {
        "id": "LeftGatehouse_Canopy",
        "category": "buildings", "kind": "composite", "origin_xy": canopy_origin,
        "base_z": float(ground.z(*canopy_origin)), "heading_deg": axis_heading, "parts": canopy_parts,
        "evidence": {
            "shape": {"source": "frames 10-14: broad white cantilevered canopy with dark soffit and road-side column over the gatehouse", "confidence": "image-review"},
            "position": {"source": "corrected building_03 gate-quarter points and canopy silhouette over the left gate edge", "confidence": "triangulated"},
        },
    }

    forward_origin = xy(42.58, -13.0)
    bw = 11.0 / 5.0
    base = [0.58, 0.57, 0.53]
    glass = [0.055, 0.085, 0.09]
    teal = [0.075, 0.19, 0.18]
    frame_color = [0.37, 0.37, 0.34]
    forward_parts = [
        box("forward_panel_grid", [bw - 0.08, 0.16, 15.35], [bw / 2, 0.10, 0.0], base, roughness=0.44,
            repeat={"along": 5, "step_m": [bw, 0.0, 0.0]}, texture={"variation": 0.12, "bump": 0.05, "scale_m": 1.5}),
        box("forward_vertical_frames", [0.11, 0.10, 15.35], [0.0, 0.22, 0.0], frame_color, roughness=0.58,
            repeat={"along": 6, "step_m": [bw, 0.0, 0.0]}),
        box("forward_floor_1_frame", [11.0, 0.11, 0.12], [0.0, 0.22, 3.05], frame_color, roughness=0.58),
        box("forward_floor_2_frame", [11.0, 0.11, 0.12], [0.0, 0.22, 6.10], frame_color, roughness=0.58),
        box("forward_floor_3_frame", [11.0, 0.11, 0.12], [0.0, 0.22, 9.15], frame_color, roughness=0.58),
        box("forward_floor_4_frame", [11.0, 0.11, 0.12], [0.0, 0.22, 12.20], frame_color, roughness=0.58),
        box("forward_glass_row_0", [1.48, 0.075, 2.20], [bw / 2, 0.27, 1.25], glass, roughness=0.24,
            repeat={"along": 5, "step_m": [bw, 0.0, 0.0]}),
        box("forward_glass_row_1", [1.48, 0.075, 2.20], [bw / 2, 0.27, 4.35], glass, roughness=0.24,
            repeat={"along": 5, "step_m": [bw, 0.0, 0.0]}),
        box("forward_glass_row_2", [1.48, 0.075, 2.20], [bw / 2, 0.27, 7.45], glass, roughness=0.24,
            repeat={"along": 5, "step_m": [bw, 0.0, 0.0]}),
        box("forward_glass_row_3", [1.48, 0.075, 2.20], [bw / 2, 0.27, 10.55], glass, roughness=0.24,
            repeat={"along": 5, "step_m": [bw, 0.0, 0.0]}),
        # Solid infill panels break the repeated window rhythm like the source facade.
        box("forward_solid_infill_0", [1.52, 0.05, 2.24], [bw * 1.5, 0.32, 10.53], base, roughness=0.48),
        box("forward_solid_infill_1", [1.52, 0.05, 2.24], [bw * 3.5, 0.32, 7.43], base, roughness=0.48),
        box("forward_solid_infill_2", [1.52, 0.05, 2.24], [bw * 0.5, 0.32, 4.33], base, roughness=0.48),
        # Turquoise glazing panels are conspicuous in the forward building.
        box("forward_teal_0", [1.20, 0.055, 1.22], [bw * 2.82, 0.34, 7.70], teal, roughness=0.25),
        box("forward_teal_1", [1.20, 0.055, 1.22], [bw * 4.30, 0.34, 4.55], teal, roughness=0.25),
        box("forward_teal_2", [1.20, 0.055, 1.22], [bw * 0.35, 0.34, 10.70], teal, roughness=0.25),
        box("forward_roof_band", [11.0, 0.38, 0.22], [0.0, 0.04, 15.28], [0.34, 0.35, 0.33], roughness=0.66),
    ]
    forward_facade = {
        "id": "Building_ForwardMainFacade",
        "category": "buildings", "kind": "composite", "origin_xy": forward_origin,
        "base_z": float(ground.z(*forward_origin)), "heading_deg": lateral_heading, "parts": forward_parts,
        "evidence": {
            "shape": {"source": "corrected building_04/01/06 points and frames 0-12: beige-gray rectangular panel facade with broad dark glazing, turquoise infill panes and strong floor/vertical frames", "confidence": "lidar"},
            "position": {"source": "front plane s about 42.7 m, t -13 to -2 m", "confidence": "lidar"},
            "scale": {"source": "five-bay facade is 11 m wide; four glazing rows occupy the visible 15 m and a sixth storey continues above", "confidence": "triangulated"},
        },
    }

    objects.extend([left_facade, gate_details, canopy, forward_facade])
    out = RUN / "derived/composites/composites_v002.json"
    write_new_json(out, {"objects": objects})
    log("specs", "all_building_composites_written", output=str(out), objects=len(objects),
        buildings=[obj["id"] for obj in objects])
    print(json.dumps({"out": str(out.relative_to(RUN)), "objects": len(objects)}, indent=2))


if __name__ == "__main__":
    main()
