"""Shorten the modelled driveway to the measured gate/plaza so the forward buildings are supportable."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/close_gate_driveway_street_spec_v004.py")
    spec = json.loads((RUN / "derived/static/street_specs_v002.json").read_text())
    world = spec["world"]
    axis = np.asarray(world["street_axis_xy"], dtype=float)
    lateral = np.asarray(world["street_lateral_xy"], dtype=float)

    def xy(s: float, t: float) -> list[float]:
        point = axis * s + lateral * t
        return [float(point[0]), float(point[1])]

    spec["road"]["extent_s"] = [-5.0, 36.0]
    spec["road"]["slabs"] = [
        {"s_start": -5.0, "s_end": 36.0, "corridor_from_curbs": True},
        {"s_start": 27.0, "s_end": 36.0, "t_min": -18.0, "t_max": 18.0},
    ]
    spec["road"]["sidewalk_s_range"] = [-5.0, 36.0]
    spec["road"]["sidewalk_gaps"] = {"left": [[27.0, 36.0]], "right": [[27.0, 36.0]]}
    spec["road"]["centerline_points"] = [xy(-5.0, 0.0), xy(36.0, 0.0)]
    spec["road"]["paint"]["centerline_exclusion_intervals"] = [{"s_start": -5.0, "s_end": 36.0}]
    spec["road"]["lane_lines"][0]["points_st"] = [[-4.0, -0.20], [13.0, -0.20]]
    spec["ground"]["road_plane_regions"] = [
        {"s": [-15.0, 36.0], "t": [-5.0, 5.0]},
        {"s": [27.0, 36.0], "t": [-25.0, 25.0]},
    ]
    spec["limitations"] = [
        "The source contains one front-facing camera and no map. The driveway is modelled to the gate/plaza at s 36 m; beyond that point the measured ground supports the forward and distant buildings.",
        "The pseudo-LiDAR is view dependent beyond about 35 m; distant towers and the pink high-rise have assumed depth and height.",
        "Railings, retaining walls, canopy and facade details are supplied by the current building composites instead of being left as unsupported street kinds.",
    ]
    out = RUN / "derived/static/street_specs_v004.json"
    write_new_json(out, spec)
    log("specs", "street_shortened_to_gate", output=str(out), driveway_extent_s=[-5.0, 36.0],
        gate_cross_s=[27.0, 36.0], forward_building_front_s=42.7)
    print(json.dumps({"out": str(out.relative_to(RUN)), "driveway_extent_s": [-5.0, 36.0]}, indent=2))


if __name__ == "__main__":
    main()
