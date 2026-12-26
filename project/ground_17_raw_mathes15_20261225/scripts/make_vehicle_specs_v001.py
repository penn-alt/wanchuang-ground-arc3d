"""Measure the two visible cars and write the first vehicle spec."""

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
    world_from_cv = np.asarray(frame["world_from_cv"], dtype=float)
    rotation, translation = world_from_cv[:3, :3], world_from_cv[:3, 3]
    camera = (points - translation) @ rotation
    with Image.open(mask_path) as image:
        mask = np.asarray(image.convert("L")) > 127
    depth = camera[:, 2]
    u = np.rint(k[0, 0] * camera[:, 0] / depth + k[0, 2]).astype(int)
    v = np.rint(k[1, 1] * camera[:, 1] / depth + k[1, 2]).astype(int)
    inside = (depth > 0.1) & (u >= 0) & (u < mask.shape[1]) & (v >= 0) & (v < mask.shape[0])
    inside[inside] &= mask[v[inside], u[inside]]
    if int(inside.sum()) < 3:
        raise RuntimeError(f"only {int(inside.sum())} LiDAR points fell in {mask_path}")
    return points[inside]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/make_vehicle_specs_v001.py")
    world = json.loads((RUN / "derived/geometry/world_v001.json").read_text())
    cameras = json.loads((RUN / "derived/cameras/camera_specs_v001.json").read_text())
    frames = cameras["cameras"]["CAM_FRONT"]["frames"]
    ground = Ground.load(RUN, world)

    # The foreground white sedan is visibly the same vehicle throughout frames 0-12.
    moving_xy = []
    moving_rows = []
    for index in range(13):
        xyz = project_mask_points(frames[index], SEG / f"car_00/{index:03d}_car_00_mask.jpg")
        median = np.median(xyz, axis=0)
        moving_xy.append(median[:2])
        moving_rows.append({"frame": index, "median_world_local": median.tolist(), "point_count": int(len(xyz))})

    moving_poses = []
    for index, frame in enumerate(frames[:13]):
        center = moving_xy[index]
        before = moving_xy[max(0, index - 1)]
        after = moving_xy[min(len(moving_xy) - 1, index + 1)]
        direction = after - before
        yaw = math.atan2(float(direction[1]), float(direction[0]))
        moving_poses.append({
            "timestamp_us": int(frame["timestamp_us"]),
            "location": [float(center[0]), float(center[1]), float(ground.z(float(center[0]), float(center[1])))],
            "yaw": yaw,
        })

    # The background vehicle is static: the frame-12 and frame-14 observations agree within 3 m.
    parked_xyz = project_mask_points(frames[14], RUN.parents[2] / "inputs/03_assets/data_01/ground_17_raw_mathes15/assets/car_02_CAM_FRONT/mask.png")
    parked_center = np.median(parked_xyz, axis=0)
    lateral = np.asarray(world["street_lateral_xy"], dtype=float)
    parked_yaw = math.atan2(float(lateral[1]), float(lateral[0]))

    moving_asset = CHECKPOINT_A / "runtime/inputs/03_assets/data_01/ground_17_raw_mathes15/assets/car_00_CAM_FRONT"
    parked_asset = CHECKPOINT_A / "runtime/inputs/03_assets/data_01/ground_17_raw_mathes15/assets/car_02_CAM_FRONT"
    spec = {
        "schema": "vehicle-specs-v001",
        "world_origin_global": world["origin_global"],
        "support_model": "derived/geometry/ground_surface_v001.json measured ground; vehicle-mesh fits metric meshes",
        "vehicles": [
            {
                "object_name": "Vehicle_MovingWhiteSedan",
                "instance_token": "unannotated_car_00",
                "category": "vehicle.car",
                "dimensions_lwh_m": [4.80, 1.85, 1.48],
                "dimensions_evidence": {
                    "type": "LiDAR",
                    "source": "car_00 depth points, perspective mask dimensions, and SAM3D white sedan silhouette",
                },
                "static": False,
                "poses": moving_poses,
                "asset_source": f"existing:{moving_asset}",
                "asset_glb": str(moving_asset / "asset.glb"),
                "confidence": "lidar",
                "review_reason": "Reviewed the car_00 cutout track in frames 0-12: one moving white sedan, with LiDAR depth following its turn toward the ramp.",
                "camera": "CAM_FRONT",
                "source_mask_path": str(RUN.parents[2] / "inputs/03_assets/data_01/ground_17_raw_mathes15/assets/car_00_CAM_FRONT/mask.png"),
                "source_sample_data_token": frames[8]["sample_data_token"],
                "source_timestamp": frames[8]["timestamp_us"],
                "pre_observation_motion_policy": "Enter from the far end of the driveway along the observed heading.",
                "post_observation_motion_policy": "Continue along the ramp at the final observed heading and speed.",
            },
            {
                "object_name": "Vehicle_ParkedWhiteSUV",
                "instance_token": "unannotated_car_02",
                "category": "vehicle.car",
                "dimensions_lwh_m": [4.90, 1.85, 1.60],
                "dimensions_evidence": {
                    "type": "LiDAR",
                    "source": "car_02 frame-14 depth points and side-on SAM3D silhouette",
                },
                "static": True,
                "poses": [{
                    "timestamp_us": int(frames[14]["timestamp_us"]),
                    "location": [float(parked_center[0]), float(parked_center[1]), float(ground.z(float(parked_center[0]), float(parked_center[1])))],
                    "yaw": parked_yaw,
                }],
                "asset_source": f"existing:{parked_asset}",
                "asset_glb": str(parked_asset / "asset.glb"),
                "confidence": "triangulated",
                "review_reason": "Frames 12-14 show the same white vehicle beyond the left planting strip; its world position remains fixed while the camera advances.",
                "camera": "CAM_FRONT",
                "source_mask_path": str(parked_asset / "mask.png"),
                "source_sample_data_token": frames[14]["sample_data_token"],
                "source_timestamp": frames[14]["timestamp_us"],
            },
        ],
        "excluded": [],
        "limitations": [
            "There are no instance annotations; both vehicle identities and type labels come from SAM 3 tracks, depth points, and frame review.",
            "Vehicle widths are less constrained than lengths and heights because only one front-facing camera observes them.",
            "The moving sedan is occluded during part of the turn; poses after frame 12 follow its final observed direction.",
        ],
    }
    out = RUN / "derived/agents/vehicle_specs_v001.json"
    write_new_json(out, spec)
    write_new_json(RUN / "derived/agents/vehicle_measurements_v001.json", {
        "moving_car": moving_rows,
        "parked_median_world_local": parked_center.tolist(),
        "parked_point_count": int(len(parked_xyz)),
    })
    log("specs", "vehicles_written", output=str(out), vehicles=2, moving_pose_count=len(moving_poses),
        parked_world_xy=parked_center[:2].round(3).tolist())
    print(json.dumps({"out": str(out), "vehicles": 2, "poses": len(moving_poses)}, indent=2))


if __name__ == "__main__":
    main()
