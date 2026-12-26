#!/usr/bin/env python3
"""Convert the supplied ground capture into ARC3D's nuScenes-style input layout.

The source capture contains registered cameras, per-pixel depths, world-space
points, and images.  ARC3D's toolkit and scene-input stages read nuScenes tables,
so this script creates the small subset those stages use:

* one CAM_FRONT sequence and one LIDAR_TOP sequence;
* exact camera poses, intrinsics, and timestamps;
* pseudo-LiDAR scans back-projected from the supplied depth maps.

The point coordinates are already metric and Z-up (the road is near Z=0), so no
scale or axis guess is applied.  Camera matrices are camera-to-world transforms.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import pathlib
import shutil
import uuid

import numpy as np
from PIL import Image
from scipy.spatial.transform import Rotation


VERSION = "v1.0-trainval"
PRODUCER = "scripts/prepare_ground_scene.py"
MARKER = "ground_conversion.json"
TOKEN_NAMESPACE = uuid.UUID("7b512c82-4e11-4a56-9f25-a096c69c1700")


def token(label: str) -> str:
    return uuid.uuid5(TOKEN_NAMESPACE, label).hex


def sha256_file(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def locate_source(root: pathlib.Path) -> tuple[pathlib.Path, pathlib.Path]:
    root = root.resolve()
    geometry = next(
        (p.parent for p in root.rglob("geometry.npz") if (p.parent / "points.npy").is_file()),
        None,
    )
    images = next((p.parent for p in root.rglob("frames.json") if (p.parent / "000000.png").is_file()), None)
    if geometry is None:
        raise FileNotFoundError(f"{root}: no geometry.npz next to points.npy")
    if images is None:
        raise FileNotFoundError(f"{root}: no frames.json with image frames")
    return geometry, images


def verify_checksums(root: pathlib.Path) -> int:
    manifest = root / "SHA256SUMS"
    if not manifest.is_file():
        return 0
    checked = 0
    for line_no, raw in enumerate(manifest.read_text().splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        parts = line.split(None, 1)
        if len(parts) != 2 or len(parts[0]) != 64:
            raise ValueError(f"{manifest}:{line_no}: malformed checksum line")
        expected, relative = parts[0], parts[1].strip()
        if relative.startswith("./"):
            relative = relative[2:]
        path = root / relative
        if not path.is_file():
            raise FileNotFoundError(f"{manifest}:{line_no}: missing {path}")
        actual = sha256_file(path)
        if actual != expected:
            raise ValueError(f"{path}: sha256 {actual}, expected {expected}")
        checked += 1
    return checked


def rotation_wxyz(matrix: np.ndarray) -> list[float]:
    u, _, vt = np.linalg.svd(np.asarray(matrix, dtype=np.float64))
    proper = u @ vt
    if np.linalg.det(proper) < 0:
        u[:, -1] *= -1
        proper = u @ vt
    x, y, z, w = Rotation.from_matrix(proper).as_quat()
    return [float(w), float(x), float(y), float(z)]


def write_json(path: pathlib.Path, value: object) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def frame_links(index: int, count: int, base: str) -> dict[str, str]:
    return {
        "prev": token(f"{base}:{index - 1}") if index else "",
        "next": token(f"{base}:{index + 1}") if index + 1 < count else "",
    }


def resolved_scene_name(value: str | None, source: pathlib.Path) -> str:
    if value:
        name = value
    else:
        text = source.name
        aliases = {"17_raw_mathes15帧": "ground_17_raw_mathes15"}
        name = aliases.get(text, text)
    clean = "".join(ch if ch.isalnum() or ch in "-_." else "_" for ch in name).strip("._")
    if not clean:
        raise ValueError("scene name is empty after normalization")
    return clean


def convert(
    source: pathlib.Path,
    output: pathlib.Path,
    scene_name: str | None = None,
    point_stride: int = 2,
    max_range_m: float = 80.0,
    checksums: bool = True,
    overwrite: bool = False,
) -> dict:
    source = source.resolve()
    output = output.resolve()
    geometry_dir, image_dir = locate_source(source)
    scene = resolved_scene_name(scene_name, source)
    expected = {
        "schema": "arc3d-ground-conversion-v001",
        "producer": PRODUCER,
        "source": str(source),
        "scene": scene,
        "point_stride": int(point_stride),
        "max_range_m": float(max_range_m),
    }

    if output.exists():
        marker_path = output / MARKER
        if marker_path.is_file() and not overwrite:
            prior = json.loads(marker_path.read_text())
            comparable = {key: prior.get(key) for key in expected}
            if comparable == expected:
                print(f"[prepare_ground] already converted: {output}")
                return prior
            raise FileExistsError(f"{output} is a conversion with different settings; pass --overwrite to replace it")
        if not overwrite:
            raise FileExistsError(f"{output} exists; choose a new output or pass --overwrite")
        if not marker_path.is_file():
            raise FileExistsError(f"refusing to overwrite an unrecognized directory: {output}")
        shutil.rmtree(output)

    if point_stride < 1:
        raise ValueError("--point-stride must be at least 1")
    if not math.isfinite(max_range_m) or max_range_m <= 0:
        raise ValueError("--max-range-m must be positive")

    checked = verify_checksums(source) if checksums else 0
    geometry = np.load(geometry_dir / "geometry.npz")
    points = np.load(geometry_dir / "points.npy", mmap_mode="r")
    frames_meta = json.loads((image_dir / "frames.json").read_text())

    ids = np.asarray(geometry["ids"], dtype=np.int64)
    timestamps = np.asarray(geometry["us"], dtype=np.int64)
    camera_to_world = np.asarray(geometry["T"], dtype=np.float64)
    intrinsics = np.asarray(geometry["K"], dtype=np.float64)
    depth = np.asarray(geometry["depth"], dtype=np.float32)

    count = len(timestamps)
    if not (count >= 2 and ids.shape == (count,) and camera_to_world.shape == (count, 4, 4)):
        raise ValueError(f"unexpected geometry shapes: ids={ids.shape}, T={camera_to_world.shape}, us={timestamps.shape}")
    if intrinsics.shape != (count, 3, 3) or depth.shape != points.shape[:3]:
        raise ValueError(
            f"inconsistent shapes: K={intrinsics.shape}, depth={depth.shape}, points={points.shape}"
        )
    if points.shape[0] != count:
        raise ValueError(f"points has {points.shape[0]} frames, geometry has {count}")
    if not np.all(np.diff(timestamps) > 0):
        raise ValueError("camera timestamps are not strictly increasing")
    listed_frames = frames_meta.get("frames", [])
    if len(listed_frames) != count:
        raise ValueError(f"frames.json lists {len(listed_frames)} frames, geometry has {count}")
    listed_us = np.asarray([int(frame["us"]) for frame in listed_frames], dtype=np.int64)
    if not np.array_equal(listed_us, timestamps):
        raise ValueError("frames.json timestamps differ from geometry.npz")
    image_size = tuple(int(value) for value in frames_meta["size"])
    if image_size != (1280, 720):
        raise ValueError(f"unexpected image size {image_size}, expected (1280, 720)")
    depth_height, depth_width = depth.shape[1:]
    scale_x, scale_y = image_size[0] / depth_width, image_size[1] / depth_height
    scaled_intrinsics = intrinsics.copy()
    scaled_intrinsics[:, 0, :] *= scale_x
    scaled_intrinsics[:, 1, :] *= scale_y

    image_paths: list[pathlib.Path] = []
    for index, frame in enumerate(listed_frames):
        frame_id = int(frame["frame"])
        if frame_id != index:
            raise ValueError(f"frames.json frame {frame_id} is out of order at index {index}")
        path = image_dir / f"{frame_id:06d}.png"
        with Image.open(path) as image:
            if image.size != image_size:
                raise ValueError(f"{path}: size {image.size}, expected {image_size}")
        wanted_hash = frame.get("sha256")
        if wanted_hash and sha256_file(path) != wanted_hash:
            raise ValueError(f"{path}: checksum differs from frames.json")
        image_paths.append(path)

    output.parent.mkdir(parents=True, exist_ok=True)
    temp = output.with_name(f".{output.name}.tmp-{os.getpid()}")
    if temp.exists():
        shutil.rmtree(temp)
    (temp / VERSION).mkdir(parents=True)
    (temp / "samples" / "CAM_FRONT").mkdir(parents=True)
    (temp / "samples" / "LIDAR_TOP").mkdir(parents=True)

    scene_token = token(f"scene:{scene}")
    log_token = token(f"log:{scene}")
    map_token = token(f"map:{scene}")
    camera_sensor = token("sensor:CAM_FRONT")
    lidar_sensor = token("sensor:LIDAR_TOP")
    fixed_lidar_calibration = token("calibration:LIDAR_TOP")

    tables: dict[str, list[dict]] = {
        "attribute": [],
        "calibrated_sensor": [],
        "category": [],
        "ego_pose": [],
        "instance": [],
        "log": [],
        "map": [],
        "sample": [],
        "sample_annotation": [],
        "sample_data": [],
        "scene": [],
        "sensor": [],
        "visibility": [],
    }
    tables["log"] = [{
        "token": log_token,
        "logfile": source.name,
        "vehicle": "ground",
        "location": "unknown",
        "date_captured": "",
    }]
    tables["sensor"] = [
        {"token": camera_sensor, "channel": "CAM_FRONT", "modality": "camera"},
        {"token": lidar_sensor, "channel": "LIDAR_TOP", "modality": "lidar"},
    ]
    tables["calibrated_sensor"].append({
        "token": fixed_lidar_calibration,
        "timestamp": int(timestamps[0]),
        "sensor_token": lidar_sensor,
        "translation": [0.0, 0.0, 0.0],
        "rotation": [1.0, 0.0, 0.0, 0.0],
        "camera_intrinsic": [],
    })

    point_counts: list[int] = []
    point_total = 0
    ego_positions: list[list[float]] = []
    for index in range(count):
        sample_token = token(f"sample:{scene}:{index}")
        camera_sample_token = token(f"sample_data:CAM_FRONT:{scene}:{index}")
        lidar_sample_token = token(f"sample_data:LIDAR_TOP:{scene}:{index}")
        camera_calibration_token = token(f"calibration:CAM_FRONT:{scene}:{index}")
        ego_token = token(f"ego_pose:{scene}:{index}")
        timestamp = int(timestamps[index])

        camera_center = camera_to_world[index, :3, 3]
        ego_translation = np.array([camera_center[0], camera_center[1], 0.0], dtype=np.float64)
        camera_translation = camera_center - ego_translation
        ego_positions.append(ego_translation.tolist())

        tables["ego_pose"].append({
            "token": ego_token,
            "timestamp": timestamp,
            "translation": ego_translation.tolist(),
            "rotation": [1.0, 0.0, 0.0, 0.0],
        })
        tables["calibrated_sensor"].append({
            "token": camera_calibration_token,
            "timestamp": timestamp,
            "sensor_token": camera_sensor,
            "translation": camera_translation.tolist(),
            "rotation": rotation_wxyz(camera_to_world[index, :3, :3]),
            "camera_intrinsic": scaled_intrinsics[index].tolist(),
        })
        tables["sample"].append({
            "token": sample_token,
            "timestamp": timestamp,
            "scene_token": scene_token,
            "data": {"CAM_FRONT": camera_sample_token, "LIDAR_TOP": lidar_sample_token},
            **frame_links(index, count, f"sample:{scene}"),
        })

        image_name = f"samples/CAM_FRONT/{index:06d}.png"
        shutil.copy2(image_paths[index], temp / image_name)
        tables["sample_data"].append({
            "token": camera_sample_token,
            "sample_token": sample_token,
            "ego_pose_token": ego_token,
            "calibrated_sensor_token": camera_calibration_token,
            "timestamp": timestamp,
            "fileformat": "png",
            "is_key_frame": True,
            "height": image_size[1],
            "width": image_size[0],
            "filename": image_name,
            **frame_links(index, count, f"sample_data:CAM_FRONT:{scene}"),
        })

        point_grid = np.asarray(points[index, ::point_stride, ::point_stride], dtype=np.float64)
        depth_grid = depth[index, ::point_stride, ::point_stride]
        with Image.open(image_paths[index]) as image:
            gray = np.asarray(
                image.convert("L").resize((depth_width, depth_height), Image.Resampling.BOX),
                dtype=np.float32,
            )[::point_stride, ::point_stride]
        distance_from_camera = np.linalg.norm(point_grid - camera_center, axis=-1)
        keep = (
            np.isfinite(point_grid).all(axis=-1)
            & np.isfinite(depth_grid)
            & (depth_grid > 0.1)
            & (distance_from_camera <= max_range_m)
        )
        local_points = point_grid[keep] - ego_translation
        intensity = gray[keep]
        rows, _ = np.nonzero(keep)
        ring = (rows % 32).astype(np.float32)
        scan = np.column_stack([local_points, intensity, ring]).astype("<f4", copy=False)
        lidar_name = f"samples/LIDAR_TOP/{index:06d}.bin"
        scan.tofile(temp / lidar_name)
        point_counts.append(int(len(scan)))
        point_total += int(len(scan))
        tables["sample_data"].append({
            "token": lidar_sample_token,
            "sample_token": sample_token,
            "ego_pose_token": ego_token,
            "calibrated_sensor_token": fixed_lidar_calibration,
            "timestamp": timestamp,
            "fileformat": "bin",
            "is_key_frame": True,
            "height": 0,
            "width": 0,
            "filename": lidar_name,
            **frame_links(index, count, f"sample_data:LIDAR_TOP:{scene}"),
        })

    tables["scene"] = [{
        "token": scene_token,
        "log_token": log_token,
        "nbr_samples": count,
        "first_sample_token": token(f"sample:{scene}:0"),
        "last_sample_token": token(f"sample:{scene}:{count - 1}"),
        "name": scene,
        "description": f"ARC3D conversion of {source.name}; metric camera, depth and world-point input",
    }]
    Image.new("L", (1, 1), 0).save(temp / "no_map.png")
    tables["map"] = [{
        "token": map_token,
        "log_tokens": [log_token],
        "category": "unavailable",
        "filename": "no_map.png",
    }]
    for name, rows in tables.items():
        write_json(temp / VERSION / f"{name}.json", rows)

    marker = {
        **expected,
        "source_resolved": str(source.resolve()),
        "source_checksums_verified": checked,
        "coordinate_convention": "metric world XYZ; Z up; camera matrices are OpenCV camera-to-world; no scale applied",
        "frame_count": count,
        "timestamps_us": timestamps.tolist(),
        "image_size_wh": list(image_size),
        "depth_size_wh": [depth_width, depth_height],
        "camera_intrinsic_source": str(geometry_dir / "geometry.npz"),
        "camera_intrinsic_scaled_xy": [scale_x, scale_y],
        "points_per_frame": point_counts,
        "total_lidar_points": point_total,
        "ego_path_xy_at_ground": ego_positions,
        "lidar_construction": (
            "Pseudo-LiDAR from supplied metric world-space points on the depth grid; "
            f"stride={point_stride}, range<={max_range_m} m; intensity is rendered-image luminance; "
            "the fifth field is a row-derived ring index"
        ),
        "limitations": [
            "No real LiDAR sweep is present; LIDAR_TOP is synthesized from the supplied depth-derived points.",
            "No instance annotations are present; SAM 3 supplies object masks and identities.",
            "Images, camera poses, depths and world points are reused without metric rescaling.",
        ],
    }
    write_json(temp / MARKER, marker)
    write_json(temp / "source_frames.json", frames_meta)
    os.replace(temp, output)
    print(
        f"[prepare_ground] {scene}: {count} frames, {point_total:,} pseudo-LiDAR points "
        f"({point_stride}x{point_stride} depth grid) -> {output}"
    )
    return marker


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--source", required=True, type=pathlib.Path, help="directory containing the ground capture")
    parser.add_argument("--output", required=True, type=pathlib.Path, help="output dataset directory")
    parser.add_argument("--scene-name", help="nuScenes scene name (default: derived from the source directory)")
    parser.add_argument("--point-stride", type=int, default=2, help="stride on both axes of the 288x512 depth grid")
    parser.add_argument("--max-range-m", type=float, default=80.0, help="maximum pseudo-LiDAR range")
    parser.add_argument("--skip-checksums", action="store_true", help="do not verify SHA256SUMS when present")
    parser.add_argument("--overwrite", action="store_true", help="replace an earlier ARC3D conversion")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    convert(
        args.source,
        args.output,
        args.scene_name,
        args.point_stride,
        args.max_range_m,
        not args.skip_checksums,
        args.overwrite,
    )


if __name__ == "__main__":
    main()
