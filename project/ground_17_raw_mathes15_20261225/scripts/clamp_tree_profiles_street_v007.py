"""Clamp the measured large crown profile to the toolkit-supported 15 m radius."""

from __future__ import annotations

import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/clamp_tree_profiles_street_v007.py")
    spec = json.loads((RUN / "derived/static/street_specs_v006.json").read_text())
    changed = []
    for item in spec["objects"]:
        if item.get("kind") != "tree":
            continue
        old_max = max((p[1] for p in item.get("crown_profile", [])), default=0)
        if old_max > 15:
            item["crown_profile"] = [[p[0], min(15.0, p[1])] for p in item["crown_profile"]]
            item["evidence"] += f"; radial profile capped from {old_max:.2f} m to the toolkit maximum 15 m"
            changed.append({"id": item["id"], "old_max_radius_m": old_max, "new_max_radius_m": 15.0})
    out = RUN / "derived/static/street_specs_v007.json"
    write_new_json(out, spec)
    log("specs", "large_tree_profiles_clamped", output=str(out), changed=changed)
    print(json.dumps({"out": str(out.relative_to(RUN)), "changed": changed}, indent=2))


if __name__ == "__main__":
    main()
