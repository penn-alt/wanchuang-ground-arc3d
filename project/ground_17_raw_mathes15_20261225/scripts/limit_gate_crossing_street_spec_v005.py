"""Limit the gate crossing to the carriageway so buildings beyond both curbs are not labelled road."""

from __future__ import annotations

import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/limit_gate_crossing_street_spec_v005.py")
    spec = json.loads((RUN / "derived/static/street_specs_v004.json").read_text())
    for slab in spec["road"]["slabs"]:
        if "t_min" in slab:
            slab["t_min"], slab["t_max"] = -5.0, 5.0
    spec["ground"]["road_plane_regions"][1]["t"] = [-5.0, 5.0]
    spec["limitations"].append(
        "The gate crossing is restricted to the carriageway between the curbs; the left pavilion/gatehouse and right buildings stand on the measured ground beyond it."
    )
    out = RUN / "derived/static/street_specs_v005.json"
    write_new_json(out, spec)
    log("specs", "gate_crossing_limited", output=str(out), gate_cross_t=[-5.0, 5.0])
    print(json.dumps({"out": str(out.relative_to(RUN)), "gate_cross_t": [-5.0, 5.0]}, indent=2))


if __name__ == "__main__":
    main()
