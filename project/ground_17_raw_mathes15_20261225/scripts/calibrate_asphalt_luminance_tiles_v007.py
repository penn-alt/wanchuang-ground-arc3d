"""Calibrate the measured road variation multiplier to the observed wet-road brightness."""

from __future__ import annotations

import copy
import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/calibrate_asphalt_luminance_tiles_v007.py")
    manifest = copy.deepcopy(json.loads((RUN / "derived/materials/surface_tiles_v006.json").read_text()))
    old = manifest["asphalt"]["variation"]["encoding_scale"]
    manifest["asphalt"]["variation"]["encoding_scale"] = 2.45
    manifest["asphalt"]["variation"]["calibration"] = {
        "old_encoding_scale": old,
        "new_encoding_scale": 2.45,
        "source": "road-region RGB means in the 15 source frames are about 25-35 display levels brighter than the uncalibrated neutral-light render; scale is an exposure/albedo calibration of the measured low-pass road curve, not photo pixels",
    }
    out = RUN / "derived/materials/surface_tiles_v007.json"
    write_new_json(out, manifest)
    log("specs", "asphalt_luminance_calibrated", output=str(out), old_scale=old, new_scale=2.45)
    print(json.dumps({"out": str(out.relative_to(RUN)), "encoding_scale": 2.45}, indent=2))


if __name__ == "__main__":
    main()
