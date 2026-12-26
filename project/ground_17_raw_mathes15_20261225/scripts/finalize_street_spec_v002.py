"""Attach the measured ground-mesh output to produce the complete street spec v002."""

from __future__ import annotations

import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/finalize_street_spec_v002.py")
    source = RUN / "derived/static/street_specs_v001.json"
    mesh = RUN / "derived/static/ground_mesh_v001.json"
    if not mesh.is_file():
        raise FileNotFoundError(mesh)
    spec = json.loads(source.read_text())
    spec["mainland_ground"] = "derived/static/ground_mesh_v001.json"
    out = RUN / "derived/static/street_specs_v002.json"
    write_new_json(out, spec)
    size = len(json.loads(mesh.read_text()).get("vertices", []))
    log("specs", "street_finalized", output=str(out), ground_mesh=str(mesh), ground_vertices=size)
    print(json.dumps({"out": str(out), "ground_mesh": str(mesh)}, indent=2))


if __name__ == "__main__":
    main()
