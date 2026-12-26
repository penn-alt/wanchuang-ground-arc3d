"""Build the right foreground building's smooth facade panels, terrace, wall plates and railing."""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from toolkit.ground import Ground
from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def box(ident: str, size: list[float], at: list[float], color: list[float], *, roughness: float = 0.65,
        rotation: list[float] | None = None, repeat: dict | None = None, texture: dict | None = None) -> dict:
    part = {
        "id": ident, "shape": "box", "size_m": size, "at_m": at, "color": color, "roughness": roughness,
    }
    if rotation is not None:
        part["rotation_deg"] = rotation
    if repeat is not None:
        part["repeat"] = repeat
    if texture is not None:
        part["texture"] = texture
    return part


def extrude(ident: str, footprint: list[list[float]], height: float, color: list[float], *, at: list[float] | None = None,
            roughness: float = 0.82, texture: dict | None = None) -> dict:
    part = {
        "id": ident, "shape": "extrude", "footprint_m": footprint, "height_m": height,
        "at_m": at or [0.0, 0.0, 0.0], "color": color, "roughness": roughness,
    }
    if texture is not None:
        part["texture"] = texture
    return part


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/make_right_building_composites_v001.py")
    world = json.loads((RUN / "derived/geometry/world_v001.json").read_text())
    axis = np.asarray(world["street_axis_xy"], dtype=float)
    lateral = np.asarray(world["street_lateral_xy"], dtype=float)
    ground = Ground.load(RUN, world)
    heading = math.degrees(math.atan2(float(axis[1]), float(axis[0])))

    def xy(s: float, t: float) -> list[float]:
        point = axis * s + lateral * t
        return [float(point[0]), float(point[1])]

    # Composite local axes: +x follows +s, +y points toward the road (+t).
    facade_origin = xy(10.0, -9.05)
    bay_width = 21.5 / 7.0
    base_panel = [0.58, 0.57, 0.53]
    trim = [0.29, 0.30, 0.28]
    glass = [0.055, 0.085, 0.09]
    teal_glass = [0.08, 0.17, 0.16]
    pink = [0.74, 0.20, 0.34]

    facade_parts = [
        box("panel_grid", [bay_width - 0.07, 0.16, 8.85], [bay_width / 2, 0.10, 0.0], base_panel, roughness=0.42,
            repeat={"along": 7, "step_m": [bay_width, 0.0, 0.0]},
            texture={"variation": 0.12, "bump": 0.06, "scale_m": 1.4}),
        box("lower_glazing", [2.22, 0.08, 2.45], [bay_width / 2, 0.24, 1.95], glass, roughness=0.22,
            repeat={"along": 7, "step_m": [bay_width, 0.0, 0.0]}),
        box("upper_glazing", [2.22, 0.08, 2.40], [bay_width / 2, 0.24, 5.40], glass, roughness=0.22,
            repeat={"along": 7, "step_m": [bay_width, 0.0, 0.0]}),
        box("panel_joints", [0.045, 0.04, 8.85], [0.0, 0.29, 0.0], trim, roughness=0.55,
            repeat={"along": 8, "step_m": [bay_width, 0.0, 0.0]}),
        box("horizontal_joint_low", [21.5, 0.04, 0.055], [0.0, 0.29, 3.82], trim, roughness=0.55),
        box("horizontal_joint_high", [21.5, 0.04, 0.055], [0.0, 0.29, 7.82], trim, roughness=0.55),
        # Three pink infill panels visible in the frames 3-9 camera sequence.
        box("pink_near_upper", [1.42, 0.055, 1.85], [1.55, 0.31, 5.42], pink, roughness=0.45),
        box("pink_mid_lower", [1.18, 0.055, 1.60], [8.93, 0.31, 2.35], pink, roughness=0.45),
        box("pink_mid_upper", [1.18, 0.055, 1.72], [8.93, 0.31, 5.18], pink, roughness=0.45),
        # A cool teal pane beside a solid louver bank.
        box("teal_pane", [1.48, 0.055, 2.15], [4.80, 0.31, 5.55], teal_glass, roughness=0.25),
        box("louver_back", [1.32, 0.07, 1.62], [bay_width * 4.5, 0.31, 5.45], [0.39, 0.40, 0.37], roughness=0.58),
        box("louver_slats", [1.30, 0.08, 0.055], [bay_width * 4.5, 0.37, 5.48], [0.19, 0.20, 0.18], roughness=0.52,
            repeat={"along": 11, "step_m": [0.0, 0.0, 0.14]}),
        # Small notice plates visible below the glazing; no invented lettering.
        box("notice_blue", [0.72, 0.05, 0.38], [6.95, 0.33, 1.45], [0.05, 0.16, 0.42], roughness=0.5),
        box("notice_yellow", [0.56, 0.05, 0.38], [7.78, 0.33, 1.45], [0.73, 0.62, 0.08], roughness=0.5),
    ]
    facade = {
        "id": "Building_RightAtriumFacade",
        "category": "buildings",
        "kind": "composite",
        "origin_xy": facade_origin,
        "base_z": float(ground.z(*facade_origin)),
        "heading_deg": heading,
        "parts": facade_parts,
        "evidence": {
            "shape": {"source": "building_00 masks in frames 3-9 and projected depth points: smooth panel grid, broad lower/upper glazing, three pink infill panels, teal pane, louver and notice plates", "confidence": "image-review"},
            "position": {"source": "LiDAR facade plane at t=-9.05 m, s=10-31.5 m", "confidence": "lidar"},
            "scale": {"source": "panel height is about 3 m and bay pitch is 21.5/7 m from the frame 5 facade review", "confidence": "triangulated"},
        },
    }

    terrace_origin = xy(8.8, -4.4)
    heights = [1.65, 1.42, 1.15, 0.86, 0.54, 0.22]
    xs = [0.0, 3.0, 7.0, 11.0, 15.0, 19.0, 21.5]
    concrete = [0.215, 0.22, 0.205]
    wall_texture = {"variation": 0.54, "bump": 0.48, "scale_m": 0.85}
    terrace_parts = []
    for i, height in enumerate(heights):
        x0, x1 = xs[i], xs[i + 1]
        terrace_parts.append(extrude(
            f"terrace_step_{i:02d}", [[x0, 0.0], [x1, 0.0], [x1, -4.75], [x0, -4.75]],
            height, concrete, roughness=0.88, texture=wall_texture,
        ))
        terrace_parts.append(box(
            f"terrace_cap_{i:02d}", [x1 - x0 + 0.04, 0.18, 0.07], [x0 - 0.02, 0.05, height - 0.055],
            [0.29, 0.30, 0.28], roughness=0.72, texture={"variation": 0.35, "bump": 0.2, "scale_m": 0.7},
        ))
    # Near end return and two rusted corrugated plates attached to the roadway face.
    terrace_parts.extend([
        extrude("terrace_end_wall", [[-0.24, 0.0], [0.0, 0.0], [0.0, -4.75], [-0.24, -4.75]], 1.68, concrete,
                roughness=0.9, texture=wall_texture),
        box("rust_plate_near", [4.20, 0.10, 0.64], [3.05, 0.09, 0.47], [0.245, 0.075, 0.032], roughness=0.92,
            texture={"variation": 0.68, "bump": 0.45, "scale_m": 0.16}),
        box("rust_ribs_near", [0.045, 0.045, 0.59], [3.18, 0.14, 0.495], [0.12, 0.035, 0.018], roughness=0.96,
            repeat={"along": 27, "step_m": [0.145, 0.0, 0.0]}),
        box("rust_plate_mid", [2.35, 0.10, 0.54], [9.10, 0.09, 0.46], [0.195, 0.065, 0.032], roughness=0.92,
            texture={"variation": 0.72, "bump": 0.45, "scale_m": 0.14}),
        box("rust_ribs_mid", [0.040, 0.045, 0.49], [9.22, 0.14, 0.485], [0.105, 0.035, 0.018], roughness=0.96,
            repeat={"along": 15, "step_m": [0.145, 0.0, 0.0]}),
    ])
    terrace = {
        "id": "RightBuilding_Terrace",
        "category": "static",
        "kind": "composite",
        "origin_xy": terrace_origin,
        "base_z": float(ground.z(*terrace_origin)),
        "heading_deg": heading,
        "parts": terrace_parts,
        "evidence": {
            "shape": {"source": "fence_00 and static fused depth points: right retaining wall runs from s 8.8-30.3 at t about -4 m with top falling from about 1.65 m to road level", "confidence": "lidar"},
            "position": {"source": "mask-to-depth projection over frames 3-9 and right curb geometry", "confidence": "triangulated"},
            "plates": {"source": "frames 5-9 show two rust-brown corrugated wall plates on the driveway face", "confidence": "image-review"},
        },
    }

    railing_origin = xy(8.85, -4.25)
    rail_color = [0.055, 0.050, 0.043]
    silver = [0.31, 0.32, 0.30]
    drop = 1.31
    length = 20.25
    pitch = math.degrees(math.atan2(drop, length))
    railing_parts = [
        box("road_top_rail", [length, 0.085, 0.085], [0.0, 0.015, 2.62], rail_color, roughness=0.55, rotation=[0.0, pitch, 0.0]),
        box("road_bottom_rail", [length, 0.065, 0.065], [0.0, 0.015, 1.76], rail_color, roughness=0.58, rotation=[0.0, pitch, 0.0]),
        box("road_bars", [0.045, 0.045, 0.86], [0.26, 0.020, 1.78], [0.070, 0.060, 0.048], roughness=0.62,
            repeat={"along": 64, "step_m": [0.315, 0.0, -0.0204]}),
        box("road_posts", [0.13, 0.13, 1.08], [0.04, 0.020, 1.67], rail_color, roughness=0.52,
            repeat={"along": 9, "step_m": [2.50, 0.0, -0.162]}),
        # Glazed/steel return across the near end of the terrace, as seen close in frames 3-7.
        box("return_top_rail", [0.085, 4.60, 0.085], [0.0, -2.30, 2.61], silver, roughness=0.34),
        box("return_bottom_rail", [0.065, 4.60, 0.065], [0.0, -2.30, 1.77], silver, roughness=0.38),
        box("return_bars", [0.055, 0.055, 0.82], [0.0, -0.25, 1.80], [0.27, 0.28, 0.27], roughness=0.42,
            repeat={"along": 18, "step_m": [0.0, -0.25, 0.0]}),
        box("return_posts", [0.12, 0.12, 1.04], [0.0, -0.05, 1.66], silver, roughness=0.34,
            repeat={"along": 4, "step_m": [0.0, -1.48, 0.0]}),
        box("return_end_panel", [0.07, 0.88, 1.02], [0.0, -0.54, 1.60], silver, roughness=0.38),
    ]
    # A six-segment chain spans from the building side toward the return post.
    chain_points = [[0.0, -4.70, 3.02], [0.0, -3.70, 2.82], [0.0, -2.65, 2.63], [0.0, -1.60, 2.55],
                    [0.0, -0.75, 2.61], [0.0, -0.10, 2.73]]
    for i, (a, b) in enumerate(zip(chain_points, chain_points[1:])):
        dy, dz = b[1] - a[1], b[2] - a[2]
        length = math.hypot(dy, dz)
        railing_parts.append(box(
            f"chain_link_{i:02d}", [0.025, length, 0.025], a, silver, roughness=0.34,
            rotation=[math.degrees(math.atan2(dz, dy)), 0.0, 0.0],
        ))
    railing = {
        "id": "RightBuilding_Railing",
        "category": "static",
        "kind": "composite",
        "origin_xy": railing_origin,
        "base_z": float(ground.z(*railing_origin)),
        "heading_deg": heading,
        "parts": railing_parts,
        "evidence": {
            "shape": {"source": "fence_00 mask projected to depth points: top and bottom rails at t about -4.0 m, vertical bars between z about 1.1-2.1 m; return railing and drooping chain visible close in frames 3-7", "confidence": "lidar"},
            "position": {"source": "t=-4.25 m follows the measured railing plane; s=8.85 m start follows the return post", "confidence": "triangulated"},
            "height": {"source": "slopes with the retaining wall from terrace plus about 0.95 m to the far end", "confidence": "triangulated"},
        },
    }

    out = RUN / "derived/composites/composites_v001.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    write_new_json(out, {"objects": [facade, terrace, railing]})
    log("specs", "right_building_composites_written", output=str(out), objects=3,
        facade_parts=len(facade_parts), terrace_parts=len(terrace_parts), railing_parts=len(railing_parts),
        railing_length_m=length, railing_drop_m=drop)
    print(json.dumps({"out": str(out.relative_to(RUN)), "objects": 3,
                      "facade_parts": len(facade_parts), "terrace_parts": len(terrace_parts),
                      "railing_parts": len(railing_parts)}, indent=2))


if __name__ == "__main__":
    main()
