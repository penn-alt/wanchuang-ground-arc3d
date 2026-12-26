"""Write the first street, ground, road and street-object spec."""

from __future__ import annotations

import json
import os
import math
from pathlib import Path

import numpy as np
from PIL import Image

from toolkit.ground import Ground
from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]
CHECKPOINT_A = Path(os.environ.get("WANCHUANG_CHECKPOINT_A", "/root/autodl-tmp/mzf/wanchuang/checkpoint_a_input"))
DATASET = CHECKPOINT_A / "datasets/ground_17_raw_mathes15"
SEG = CHECKPOINT_A / "runtime/inputs/01_image_seg/data_01/ground_17_raw_mathes15/segmentation/CAM_FRONT"


def project_mask_points(frame: dict, mask_path: Path) -> np.ndarray:
    index = int(frame["index"])
    points = np.fromfile(DATASET / f"samples/LIDAR_TOP/{index:06d}.bin", dtype="<f4").reshape(-1, 5)[:, :3]
    k = np.asarray(frame["K"], dtype=float)
    w = np.asarray(frame["world_from_cv"], dtype=float)
    camera = (points - w[:3, 3]) @ w[:3, :3]
    with Image.open(mask_path) as image:
        mask = np.asarray(image.convert("L")) > 127
    u = np.rint(k[0, 0] * camera[:, 0] / camera[:, 2] + k[0, 2]).astype(int)
    v = np.rint(k[1, 1] * camera[:, 1] / camera[:, 2] + k[1, 2]).astype(int)
    inside = (camera[:, 2] > 0.1) & (u >= 0) & (u < mask.shape[1]) & (v >= 0) & (v < mask.shape[0])
    inside[inside] &= mask[v[inside], u[inside]]
    return points[inside]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/make_street_spec_v001.py")
    world = json.loads((RUN / "derived/geometry/world_v001.json").read_text())
    cameras = json.loads((RUN / "derived/cameras/camera_specs_v001.json").read_text())
    frames = cameras["cameras"]["CAM_FRONT"]["frames"]
    axis = np.asarray(world["street_axis_xy"], dtype=float)
    lateral = np.asarray(world["street_lateral_xy"], dtype=float)
    ground = Ground.load(RUN, world)

    def st_xy(s: float, t: float) -> list[float]:
        point = axis * s + lateral * t
        return [float(point[0]), float(point[1])]

    # Copy 15 individually located, round/conical trees from the LiDAR crown measurement.
    tree_data = json.loads((RUN / "derived/static/trees_v001.json").read_text())
    keep_tree_ids = {"Tree_L02", "Tree_L03", "Tree_L04", "Tree_L05", "Tree_L06", "Tree_L07", "Tree_L08",
                     "Tree_L09", "Tree_L12", "Tree_L15", "Tree_L16", "Tree_L17", "Tree_L18", "Tree_L21", "Tree_L24"}
    objects = []
    for tree in tree_data["trees"]:
        if tree["id"] in keep_tree_ids:
            tree = dict(tree)
            tree["location"][2] = ground.z(float(tree["location"][0]), float(tree["location"][1]))
            objects.append(tree)

    # The six cone tracks are measured by projecting their full-resolution masks onto each frame's depth points.
    cone_frames = {
        "traffic_cone_00": 11,
        "traffic_cone_01": 9,
        "traffic_cone_02": 14,
        "traffic_cone_03": 11,
        "traffic_cone_04": 10,
        "traffic_cone_05": 13,
    }
    cone_measurements = []
    for track, index in cone_frames.items():
        points = project_mask_points(frames[index], SEG / f"{track}/{index:03d}_{track}_mask.jpg")
        center = np.median(points, axis=0)
        z = ground.z(float(center[0]), float(center[1]))
        objects.append({
            "id": f"TrafficCone_{track.rsplit('_', 1)[-1]}",
            "kind": "cone",
            "type": "cone",
            "location": [float(center[0]), float(center[1]), float(z)],
            "height": 0.75,
            "evidence": f"RGB mask {track} frame {index}, projected onto metric pseudo-LiDAR; {len(points)} supporting points",
            "confidence": "lidar" if len(points) >= 8 else "triangulated",
        })
        cone_measurements.append({"track": track, "frame": index, "point_count": int(len(points)), "median": center.tolist()})

    # Two lamp poles correspond to persistent vertical LiDAR candidates visible beside the ramp and gate.
    candidates = {row["id"]: row for row in json.loads((RUN / "derived/static/street_candidates_v001.json").read_text())}
    for object_id, candidate_id, height in (("Lamp_Ramp", "vertical_004", 8.2), ("Lamp_Gate", "vertical_010", 7.5)):
        candidate = candidates[candidate_id]
        x, y = candidate["xy"]
        objects.append({
            "id": object_id,
            "kind": "lamp",
            "location": [float(x), float(y), float(ground.z(float(x), float(y)))],
            "height": height,
            "lamp_profile": {"foot_radius_m": 0.18, "shaft_radius_m": 0.07, "lantern_radius_m": 0.24, "head_length_m": 0.65},
            "evidence": f"{candidate_id} vertical LiDAR candidate plus frame 11/14 photo review",
            "confidence": "lidar",
        })

    spec = {
        "world": world,
        "road": {
            "curb_fits": {
                "left": {"intercept": 4.5, "slope": 0.0, "sidewalk_width_m": 2.0,
                         "evidence": "Initial driveway images and LiDAR ground edge: planted left strip begins about 2 m beyond curb.", "confidence": "triangulated"},
                "right": {"intercept": -4.5, "slope": 0.0, "sidewalk_width_m": 2.0,
                          "evidence": "Retaining ramp wall and road-edge LiDAR on the right side of the driveway.", "confidence": "lidar"},
            },
            "extent_s": [-5.0, 50.0],
            "slab": {"thickness_m": 0.18},
            "slabs": [
                {"s_start": -5.0, "s_end": 50.0, "corridor_from_curbs": True},
                {"s_start": 37.0, "s_end": 45.0, "t_min": -14.0, "t_max": 14.0},
            ],
            "sidewalk_s_range": [-5.0, 50.0],
            "sidewalk_gaps": {"left": [[37.0, 45.0]], "right": [[37.0, 45.0]]},
            "parking_dashes": {"s_range": [1.0, 7.0], "step_m": 3.0, "offset_m": 3.15},
            "centerline_points": [st_xy(-5.0, 0.0), st_xy(50.0, 0.0)],
            "crosswalk": {"street_st": []},
            "lane_lines": [{
                "points_st": [[-4.0, -0.20], [13.0, -0.20]],
                "color": "white", "style": "dashed", "width_m": 0.12, "dash_m": 1.2, "gap_m": 2.0,
                "evidence": "Frames 0-8 show a broken white alignment line approaching the arrow marking.",
            }],
            "paint": {
                "white_border_m": 0.10,
                "white_dash_width_m": 0.12,
                "width_double_yellow_m": 0.10,
                "centerline_exclusion_intervals": [{"s_start": -5.0, "s_end": 50.0}],
            },
        },
        "style": {
            "road_color": [0.16, 0.17, 0.18, 1.0],
            "concrete_color": [0.48, 0.49, 0.48, 1.0],
            "metal_color": [0.10, 0.11, 0.12, 1.0],
            "leaf_color": [0.12, 0.25, 0.07, 1.0],
            "curb_height": 0.14,
        },
        "objects": objects,
        "ground": {
            "domain_s": [-15.0, 95.0],
            "domain_t": [-25.0, 25.0],
            "cell_m": 1.0,
            "lidar_radius_m": 2.0,
            "percentile": 40,
            "min_returns": 8,
            "fallback_below_plane_m": 0.03,
            "clip_below_support_m": 0.04,
            "road_plane_regions": [
                {"s": [-15.0, 95.0], "t": [-5.0, 5.0]},
                {"s": [36.0, 46.0], "t": [-25.0, 25.0]},
            ],
            "extensions": [],
        },
        "excluded": [],
        "limitations": [
            "The source contains one front-facing camera and no map, so the driveway continuation and cross street are constrained mainly by the first and final frames.",
            "The pseudo-LiDAR becomes sparse and view dependent beyond about 35 m; distant curbs and planting beds are approximate.",
            "Unlabelled railings, retaining walls, planters, signs, the guard booth canopy, fence and gate are left for explicit scene-object handling rather than given false street kinds.",
        ],
    }
    out = RUN / "derived/static/street_specs_v001.json"
    write_new_json(out, spec)
    write_new_json(RUN / "derived/static/cone_measurements_v001.json", {"cones": cone_measurements})
    log("specs", "street_written", output=str(out), objects=len(objects), trees=len(keep_tree_ids), cones=6,
        lamps=2, road_extent_m=[-5.0, 50.0])
    print(json.dumps({"out": str(out), "objects": len(objects), "trees": len(keep_tree_ids), "cones": 6, "lamps": 2}, indent=2))


if __name__ == "__main__":
    main()
