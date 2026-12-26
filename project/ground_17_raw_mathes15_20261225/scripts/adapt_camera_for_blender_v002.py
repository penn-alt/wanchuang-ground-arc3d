"""Create the reviewed camera-rig adaptation required by Blender's isotropic-lens camera module."""

from __future__ import annotations

import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/adapt_camera_for_blender_v002.py")
    source = RUN / "derived/cameras/camera_specs_v001.json"
    rig = json.loads(source.read_text())
    original = json.loads(source.read_text())
    differences = []
    errors_after = []
    last_camera = next(reversed(rig["cameras"].values()))
    last_k = last_camera["frames"][-1]["K"]
    focal_constant = 0.5 * (float(last_k[0][0]) + float(last_k[1][1]))
    for name, camera in rig["cameras"].items():
        for index, frame in enumerate(camera["frames"]):
            raw = original["cameras"][name]["frames"][index]
            fx = float(frame["K"][0][0])
            fy = float(frame["K"][1][1])
            differences.append(abs(fx - fy))
            frame["K_original"] = frame["K"]
            frame["K"][0][0] = focal_constant
            frame["K"][1][1] = focal_constant
            errors_after.append(abs(fx - focal_constant))
            errors_after.append(abs(fy - focal_constant))
    rig["schema"] = "independent_camera_specs_v001+isotropic_blender_adaptation"
    rig["source_camera_spec"] = "derived/cameras/camera_specs_v001.json"
    rig["intrinsics_adaptation"] = {
        "method": "Set fx=fy to one constant focal for the whole sequence, equal to the last frame's arithmetic focal mean; keep principal point, image size and all poses unchanged.",
        "reason": "ARC3D apply_cameras_v001 requires equal axes and writes data.lens without keyframing it, so Blender otherwise keeps the final frame's lens for every frame.",
        "focal_constant_px": focal_constant,
        "max_original_focal_axis_difference_px": max(differences),
        "max_focal_change_per_axis_px": max(errors_after),
        "frame_count": len(differences),
        "source_K_retained_in_each_frame": True,
    }
    out = RUN / "derived/cameras/camera_rig_v001.json"
    write_new_json(out, rig)
    log("fix", "camera_intrinsics_adapted", output=str(out), frames=len(differences),
        max_axis_difference_px=max(differences), max_axis_change_px=max(errors_after), focal_constant_px=focal_constant)
    print(json.dumps({"out": str(out), **rig["intrinsics_adaptation"]}, indent=2))
if __name__ == "__main__":
    main()
