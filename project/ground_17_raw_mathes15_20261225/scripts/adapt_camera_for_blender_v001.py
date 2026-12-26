"""Create the reviewed camera-rig adaptation required by Blender's isotropic-lens camera module."""

from __future__ import annotations

import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/adapt_camera_for_blender_v001.py")
    source = RUN / "derived/cameras/camera_specs_v001.json"
    rig = json.loads(source.read_text())
    original = json.loads(source.read_text())
    differences = []
    errors_after = []
    for name, camera in rig["cameras"].items():
        for index, frame in enumerate(camera["frames"]):
            raw = original["cameras"][name]["frames"][index]
            fx = float(frame["K"][0][0])
            fy = float(frame["K"][1][1])
            focal = 0.5 * (fx + fy)
            differences.append(abs(fx - fy))
            frame["K_original"] = frame["K"]
            frame["K"][0][0] = focal
            frame["K"][1][1] = focal
            errors_after.append(abs(fx - focal))
            errors_after.append(abs(fy - focal))
    rig["schema"] = "independent_camera_specs_v001+isotropic_blender_adaptation"
    rig["source_camera_spec"] = "derived/cameras/camera_specs_v001.json"
    rig["intrinsics_adaptation"] = {
        "method": "Set fx=fy to each frame's arithmetic focal mean; keep principal point, image size and all poses unchanged.",
        "reason": "ARC3D apply_cameras_v001 rejects unequal focal axes before creating any geometry; its Blender camera uses an isotropic square-pixel lens.",
        "max_original_focal_axis_difference_px": max(differences),
        "max_focal_change_per_axis_px": max(errors_after),
        "frame_count": len(differences),
        "source_K_retained_in_each_frame": True,
    }
    out = RUN / "derived/cameras/camera_rig_v001.json"
    write_new_json(out, rig)
    log("fix", "camera_intrinsics_adapted", output=str(out), frames=len(differences),
        max_axis_difference_px=max(differences), max_axis_change_px=max(errors_after))
    print(json.dumps({"out": str(out), **rig["intrinsics_adaptation"]}, indent=2))
if __name__ == "__main__":
    main()
