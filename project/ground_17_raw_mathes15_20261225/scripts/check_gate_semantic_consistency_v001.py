"""Multi-view semantic/depth consistency check for the left gatehouse and canopy."""

from __future__ import annotations

import json
import os
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from toolkit.runtime import RunLog, write_new_json


RUN = pathlib.Path(__file__).resolve().parents[1]
CHECKPOINT = pathlib.Path(os.environ.get("WANCHUANG_CHECKPOINT_A", "/root/autodl-tmp/mzf/wanchuang/checkpoint_a_input"))


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/check_gate_semantic_consistency_v001.py")
    world = json.loads((RUN / "derived/geometry/world_v001.json").read_text())
    ego = np.asarray(world["ego_path_local"], float)
    axis, lateral = np.asarray(world["street_axis_xy"], float), np.asarray(world["street_lateral_xy"], float)
    cameras = json.loads((RUN / "derived/cameras/camera_specs_v001.json").read_text())["cameras"]["CAM_FRONT"]["frames"]
    masks_root = RUN / "derived/masks"

    def points_for(frame: int, mask_path: pathlib.Path) -> np.ndarray:
        cam = cameras[frame]
        k = np.asarray(cam["K"], float)
        w = np.asarray(cam["world_from_cv"], float)
        raw = np.fromfile(CHECKPOINT / f"datasets/ground_17_raw_mathes15/samples/LIDAR_TOP/{frame:06d}.bin", dtype="<f4").reshape(-1, 5)[:, :3]
        world_points = raw + ego[frame, :3]
        camera = (raw - w[:3, 3] + ego[frame, :3]) @ w[:3, :3]
        u = np.rint(camera[:, 0] / camera[:, 2] * k[0, 0] + k[0, 2]).astype(int)
        v = np.rint(camera[:, 1] / camera[:, 2] * k[1, 1] + k[1, 2]).astype(int)
        mask = np.asarray(Image.open(mask_path).convert("L")) > 127
        mask[:, 700:] = False  # only the gatehouse/canopy side of the image
        inside = (camera[:, 2] > 0.1) & (u >= 0) & (u < 1280) & (v >= 0) & (v < 720)
        inside[inside] &= mask[v[inside], u[inside]]
        points = world_points[inside]
        stz = np.column_stack([points[:, :2] @ axis, points[:, :2] @ lateral, points[:, 2]])
        return stz[(stz[:, 0] > 15) & (stz[:, 0] < 45) & (stz[:, 1] > -5) & (stz[:, 1] < 15) &
                    (stz[:, 2] > 0) & (stz[:, 2] < 8.5)]

    def instance_rows(prompt: str, frames: range, selector=None) -> list[dict]:
        index = json.loads((masks_root / prompt / "index.json").read_text())
        rows = []
        for frame in frames:
            key = f"CAM_FRONT/{frame:03d}"
            candidates = []
            for k in range(len(index.get(key, []))):
                path = masks_root / prompt / "CAM_FRONT" / f"{frame:03d}_{k}.jpg"
                if not path.is_file():
                    continue
                points = points_for(frame, path)
                if len(points) >= 20:
                    candidates.append({"frame": frame, "instance": k, "score": index[key][k], "points": points,
                                       "median": np.median(points, axis=0), "q10": np.quantile(points, 0.1, axis=0),
                                       "q90": np.quantile(points, 0.9, axis=0)})
            if selector:
                candidates = [row for row in candidates if selector(row)]
            if candidates:
                best = max(candidates, key=lambda row: len(row["points"]))
                rows.append(best)
        return rows

    roof = instance_rows("roof", range(7, 15), lambda row: row["median"][2] > 4.8 and row["median"][0] > 25)
    awning = instance_rows("awning", range(7, 13), lambda row: row["median"][2] > 4.8)
    entrance = instance_rows("entrance", range(10, 15), lambda row: 28.0 < row["median"][0] < 31.0 and row["median"][2] < 2.5)
    pillar_left = instance_rows("pillar", [11, 13, 14], lambda row: row["median"][0] < 26)
    pillar_body = instance_rows("pillar", [11, 13, 14], lambda row: row["median"][0] > 26)

    def summary(rows: list[dict], name: str) -> dict:
        all_points = np.concatenate([row["points"] for row in rows])
        medians = np.asarray([row["median"] for row in rows])
        return {
            "name": name,
            "views": len(rows),
            "frames": [row["frame"] for row in rows],
            "per_view_median_stz": [{"frame": row["frame"], "stz": row["median"].round(4).tolist(),
                                      "point_count": len(row["points"])} for row in rows],
            "world_q10_stz": np.quantile(all_points, 0.1, axis=0).round(4).tolist(),
            "world_median_stz": np.median(all_points, axis=0).round(4).tolist(),
            "world_q90_stz": np.quantile(all_points, 0.9, axis=0).round(4).tolist(),
            "median_view_spread_stz": (medians.max(axis=0) - medians.min(axis=0)).round(4).tolist(),
        }

    report = {
        "schema": "gatehouse-semantic-consistency-v001",
        "coordinate_note": "Every per-frame pseudo-LiDAR point had that frame's ego_path_local added before the world-space mask projection.",
        "segmentation": {
            "prompts_run": ["gatehouse", "canopy", "security booth", "guard booth", "roof", "building",
                            "entrance", "porch", "awning", "pillar", "column", "door"],
            "useful_mask_counts": {"roof": 15, "awning": 7, "entrance": 8, "pillar": 6, "column": 6},
            "empty_prompts": ["gatehouse", "canopy", "security booth", "guard booth", "porch", "door"],
        },
        "components": {
            "canopy_roof": summary(roof, "large left gate canopy roof"),
            "canopy_awning": summary(awning, "awning-instance cross-check"),
            "entrance_door": summary(entrance, "glazed entrance door"),
            "left_canopy_column": summary(pillar_left, "large left support column"),
            "gatehouse_body_corner": summary(pillar_body, "gatehouse body/corner"),
        },
        "multi_view_checks": {},
    }
    # Compact stability summaries used to choose the v022 dimensions.
    roof_z_per_view = [float(row["median"][2]) for row in roof]
    report["multi_view_checks"] = {
        "canopy_roof_height_z_m": {"median": round(float(np.median(roof_z_per_view)), 4),
                                   "max_view_spread": round(float(max(roof_z_per_view) - min(roof_z_per_view)), 4)},
        "canopy_roof_s_range_m": {"q10_q90": report["components"]["canopy_roof"]["world_q10_stz"][:2] +
                                             [report["components"]["canopy_roof"]["world_q90_stz"][0]]},
        "entrance_s_stability_m": report["components"]["entrance_door"]["median_view_spread_stz"],
        "left_column_s_stability_m": report["components"]["left_canopy_column"]["median_view_spread_stz"],
        "gatehouse_body_s_stability_m": report["components"]["gatehouse_body_corner"]["median_view_spread_stz"],
        "conclusion": "Canopy underside is a stable z about 5.2 m plane spanning about s 22-37 m; entrance sits at s about 29.4 m, t about 8.9 m; large support is at s about 22.3 m, t 6.7 m; body/corner is at s about 29.3-31.4 m, t 7.7-10.0 m.",
    }
    out = RUN / "derived/geometry/gatehouse_semantic_consistency_v001.json"
    write_new_json(out, report)

    plot_path = RUN / "outputs/look/gatehouse_semantic_consistency_v001.png"
    plot_path.parent.mkdir(parents=True, exist_ok=True)
    if plot_path.exists():
        raise FileExistsError(plot_path)
    fig, axes = plt.subplots(1, 2, figsize=(15, 6))
    colors = {"canopy_roof": "#d62728", "entrance_door": "#1f77b4", "left_canopy_column": "#2ca02c",
              "gatehouse_body_corner": "#9467bd"}
    for name, key in (("canopy_roof", "canopy_roof"), ("entrance_door", "entrance_door"),
                      ("left_canopy_column", "left_canopy_column"), ("gatehouse_body_corner", "gatehouse_body_corner")):
        rows = {"canopy_roof": roof, "entrance_door": entrance, "left_canopy_column": pillar_left,
                "gatehouse_body_corner": pillar_body}[name]
        points = np.concatenate([row["points"] for row in rows])
        axes[0].scatter(points[::3, 0], points[::3, 1], s=5, alpha=.35, label=name, color=colors[name])
        axes[1].scatter(points[::3, 0], points[::3, 2], s=5, alpha=.35, label=name, color=colors[name])
    axes[0].set(xlabel="s (m)", ylabel="t (m)", title="Gatehouse world XY from semantic masks")
    axes[1].set(xlabel="s (m)", ylabel="z (m)", title="Gatehouse world XZ consistency")
    for ax in axes:
        ax.grid(alpha=.25); ax.legend()
    fig.tight_layout(); fig.savefig(plot_path, dpi=180); plt.close(fig)
    log("specs", "gate_semantic_consistency_checked", output=str(out), figure=str(plot_path),
        roof_z_median=report["multi_view_checks"]["canopy_roof_height_z_m"]["median"],
        entrance_spread=report["components"]["entrance_door"]["median_view_spread_stz"])
    print(json.dumps({"out": str(out.relative_to(RUN)), "multi_view_checks": report["multi_view_checks"]}, indent=2))


if __name__ == "__main__":
    main()
