"""Measure and write the complete building set using correctly restored ego-local world points."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from toolkit.ground import Ground
from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/rebuild_all_buildings_specs_v005.py")
    world = json.loads((RUN / "derived/geometry/world_v001.json").read_text())
    axis = np.asarray(world["street_axis_xy"], dtype=float)
    lateral = np.asarray(world["street_lateral_xy"], dtype=float)
    ground = Ground.load(RUN, world)

    def xy(s: float, t: float) -> list[float]:
        point = axis * s + lateral * t
        return [float(point[0]), float(point[1])]

    def spec(building_id: str, start_st: list[float], tangent: np.ndarray, inward: np.ndarray,
             width: float, depth: float, height: float, floors: int, bays: int, color: list[float],
             evidence: dict, *, side_colors: dict | None = None, part_of: str | None = None) -> dict:
        out = {
            "id": building_id,
            "kind": "building",
            "front_start_xy": xy(*start_st),
            "front_tangent_xy": tangent.tolist(),
            "inward_xy": inward.tolist(),
            "width_m": width,
            "depth_m": depth,
            "height_m": height,
            "base_z": float(ground.z(*xy(*start_st))),
            "floors": floors,
            "bay_count": bays,
            "style": "plain",
            "arched_windows": False,
            "brick_color": color,
            "signs": [],
            "roof_observations": [],
            "evidence": evidence,
        }
        if side_colors:
            out["side_colors"] = side_colors
        if part_of:
            out["part_of"] = part_of
        return out

    specs: list[tuple[dict, str]] = []

    # Right foreground atrium: corrected by adding each scan's ego translation back into world coordinates.
    specs.append((spec(
        "Building_RightTower", [31.5, -9.0], -axis, -lateral, 18.4, 11.0, 17.5, 4, 6,
        [0.60, 0.59, 0.56], {
            "position": {"source": "corrected world-space building_00/plane_01a points place the facade at t about -9 m and s 13.1-31.3 m", "confidence": "lidar"},
            "width": {"source": "SAM building_00 points across frames 3-9 and LiDAR front F2", "confidence": "triangulated"},
            "depth": {"source": "rear wall occluded; 11 m preserves the visible building mass behind the facade", "confidence": "assumed"},
            "height": {"source": "roof cropped in the source frames; four-storey 17.5 m mass follows facade bay scale", "confidence": "assumed"},
            "facade": {"source": "frames 3-9 and Building_RightAtriumFacade composite", "confidence": "image-review"},
        }, side_colors={"front": [0.60, 0.59, 0.56], "start": [0.58, 0.58, 0.55], "end": [0.56, 0.57, 0.55], "back": [0.55, 0.56, 0.54]}
    ), "derived/buildings/Building_RightTower/spec_v004.json"))

    # The long windowless wall behind the left tree row, visible in frames 0-8.
    specs.append((spec(
        "Building_NearLeftLow", [13.0, 7.0], axis, lateral, 25.0, 9.0, 5.6, 1, 8,
        [0.55, 0.56, 0.55], {
            "position": {"source": "corrected building_03 points place the wall at t 6.8-7.5 m; wall fronts F1/F3 span s about 9-44 m", "confidence": "lidar"},
            "width": {"source": "frames 0-8 show a continuous pale panel wall from s about 13 to the gatehouse complex", "confidence": "triangulated"},
            "depth": {"source": "trees and planting hide the rear wall; 9 m is a measured street front plus assumed depth", "confidence": "assumed"},
            "height": {"source": "top parapet and upper LiDAR points bound the low pavilion at about 5.6 m", "confidence": "triangulated"},
            "facade": {"source": "smooth off-white bays, narrow dark recesses and horizontal top band; completed by Building_LeftPavilionFacade", "confidence": "image-review"},
        }, side_colors={"front": [0.55, 0.56, 0.55], "start": [0.52, 0.53, 0.52], "end": [0.54, 0.55, 0.54], "back": [0.50, 0.51, 0.50]}, part_of="LeftCampusComplex"
    ), "derived/buildings/Building_NearLeftLow/spec_v003.json"))

    # Gatehouse body overlaps the pavilion at its road-side end and shares the same building composition.
    specs.append((spec(
        "Building_Gatehouse", [28.0, 7.2], axis, lateral, 4.2, 4.5, 5.0, 1, 2,
        [0.58, 0.59, 0.58], {
            "position": {"source": "frames 10-14 corrected building_03 points and gate-side depth returns place the booth at s 28-32 m, t 7-11 m", "confidence": "triangulated"},
            "width": {"source": "gatehouse body projected width in frames 11-14 plus depth points", "confidence": "triangulated"},
            "depth": {"source": "rear is hidden under the canopy; 4.5 m follows the body/roof overhang", "confidence": "triangulated"},
            "height": {"source": "white body and parapet top visible in frames 10-14 give about 5.0 m", "confidence": "triangulated"},
            "facade": {"source": "white panel body with dark square upper panel and side door; detailed by the body and canopy composites", "confidence": "image-review"},
        }, side_colors={"front": [0.58, 0.59, 0.58], "start": [0.58, 0.59, 0.58], "end": [0.58, 0.59, 0.58], "back": [0.56, 0.57, 0.56]}, part_of="LeftCampusComplex"
    ), "derived/buildings/Building_Gatehouse/spec_v003.json"))

    # Large block straight ahead on the right of the gate axis, visible strongly in frames 3-12.
    specs.append((spec(
        "Building_ForwardMain", [42.7, -13.0], lateral, axis, 11.0, 11.0, 20.0, 6, 5,
        [0.57, 0.56, 0.52], {
            "position": {"source": "corrected building_04 and building_01/06 points consistently place the forward facade at s 42-43 m over t -13 to -2 m", "confidence": "lidar"},
            "width": {"source": "corrected facade-point t range -13.6 to -2.3 m", "confidence": "lidar"},
            "depth": {"source": "side returns and facade plane behind s 43 m support an 11 m block", "confidence": "triangulated"},
            "height": {"source": "lower five glazing rows are visible to at least 12 m and the roof is cropped; six storeys and 20 m are used", "confidence": "assumed"},
            "facade": {"source": "beige/gray rectangular frame panels with broad dark/teal glazing, completed by Building_ForwardMainFacade", "confidence": "image-review"},
        }, side_colors={"front": [0.57, 0.56, 0.52], "start": [0.56, 0.55, 0.51], "end": [0.55, 0.54, 0.50], "back": [0.54, 0.53, 0.49]}
    ), "derived/buildings/Building_ForwardMain/spec_v001.json"))

    # Distant towers visible through the gate and behind the central tree canopy.
    specs.append((spec(
        "Building_DistantAxisTower", [88.0, -5.5], lateral, axis, 10.5, 8.0, 27.0, 8, 4,
        [0.58, 0.59, 0.58], {
            "position": {"source": "corrected building_01 depth points in frames 7-8 and 11-14 cluster at s about 88 m, t about 0 m", "confidence": "triangulated"},
            "width": {"source": "small distant mask angular span with triangulated range", "confidence": "assumed"},
            "depth": {"source": "not visible; 8 m is a distant tower assumption", "confidence": "assumed"},
            "height": {"source": "visible narrow tower reaches about 9 m above trees; an eight-storey tower is assumed behind the occluder", "confidence": "assumed"},
            "facade": {"source": "pale distant slab with repeated windows", "confidence": "image-review"},
        }
    ), "derived/buildings/Building_DistantAxisTower/spec_v001.json"))
    specs.append((spec(
        "Building_DistantLeftTower", [85.0, 6.0], lateral, axis, 9.0, 8.0, 24.0, 7, 4,
        [0.58, 0.59, 0.59], {
            "position": {"source": "corrected building_02/building_05 points across frames 5-14 cluster at s about 85 m, t about 10 m", "confidence": "triangulated"},
            "width": {"source": "projected distant mask width and triangulated range", "confidence": "assumed"},
            "depth": {"source": "occluded by trees; 8 m assumed", "confidence": "assumed"},
            "height": {"source": "at least 8 m is seen above foliage; seven storeys are assumed", "confidence": "assumed"},
            "facade": {"source": "pale distant tower behind left-side trees", "confidence": "image-review"},
        }
    ), "derived/buildings/Building_DistantLeftTower/spec_v001.json"))
    specs.append((spec(
        "Building_DistantPinkTower", [93.0, 18.0], lateral, axis, 10.0, 9.0, 30.0, 8, 4,
        [0.55, 0.36, 0.40], {
            "position": {"source": "pink high-rise glimpsed beyond the left tree line across the gate sequence", "confidence": "image-review"},
            "width": {"source": "occluded skyline span; assumed distant block width", "confidence": "assumed"},
            "depth": {"source": "not observed; 9 m assumed", "confidence": "assumed"},
            "height": {"source": "only a reddish upper portion appears above foliage; 30 m skyline mass assumed", "confidence": "assumed"},
            "facade": {"source": "muted pink/red distant tower visible in frames 5-12", "confidence": "image-review"},
        }
    ), "derived/buildings/Building_DistantPinkTower/spec_v001.json"))

    inventory = {"objects": []}
    summary = []
    for building, rel in specs:
        path = RUN / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            saved = json.loads(path.read_text())
            if saved.get("id") != building["id"]:
                raise ValueError(f"existing {path} has id {saved.get('id')!r}, expected {building['id']!r}")
        else:
            write_new_json(path, building)
        inventory["objects"].append({"id": building["id"], "path": rel})
        summary.append({
            "id": building["id"], "path": rel, "width_m": building["width_m"], "depth_m": building["depth_m"],
            "height_m": building["height_m"], "floors": building["floors"], "bays": building["bay_count"],
            "part_of": building.get("part_of"),
        })
    out = RUN / "derived/buildings/building_inventory_v004.json"
    write_new_json(out, inventory)
    write_new_json(RUN / "derived/buildings/building_measurements_v004.json", {
        "coordinate_correction": "Every frame's ego_path_local translation was added back to its pseudo-LiDAR scan before mask projection.",
        "buildings": summary,
    })
    log("specs", "all_buildings_rebuilt", inventory=str(out), buildings=len(specs),
        corrected_coordinate_note="ego translation restored before scanning mask depths")
    print(json.dumps({"inventory": "derived/buildings/building_inventory_v004.json", "buildings": len(specs)}, indent=2))


if __name__ == "__main__":
    main()
