"""Record the reviewed asset-frame front signs before the final metric-mesh pass."""

from __future__ import annotations

import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/confirm_vehicle_fronts_v003.py")
    spec = json.loads((RUN / "derived/agents/vehicle_specs_v002.json").read_text())
    for vehicle in spec["vehicles"]:
        vehicle["front_sign"] = 1
        vehicle["front_evidence"] = {
            "type": "image-review",
            "source": "derived/agents/fronts_v002.jpg: the asset-frame +Z front matches the visible nose/end orientation in the source crops",
        }
    out = RUN / "derived/agents/vehicle_specs_v003.json"
    write_new_json(out, spec)
    log("specs", "vehicle_fronts_confirmed", output=str(out), vehicles=2, front_sign=1)
    print(json.dumps({"out": str(out), "vehicles": 2, "front_sign": 1}, indent=2))


if __name__ == "__main__":
    main()
