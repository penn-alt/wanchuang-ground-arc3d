"""Restore the large measured tree crowns that occlude the forward and gate buildings."""

from __future__ import annotations

import copy
import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/add_measured_occluding_trees_street_v006.py")
    spec = json.loads((RUN / "derived/static/street_specs_v005.json").read_text())
    trees = json.loads((RUN / "derived/static/trees_v001.json").read_text())["trees"]
    add_ids = {"Tree_L10", "Tree_L11", "Tree_L13", "Tree_L14", "Tree_L19", "Tree_L26", "Tree_L28"}
    existing = {obj["id"] for obj in spec["objects"] if obj["kind"] == "tree"}
    added = []
    for tree in trees:
        if tree["id"] in add_ids and tree["id"] not in existing:
            item = copy.deepcopy(tree)
            spec["objects"].append(item)
            added.append({"id": item["id"], "radius_m": item["radius"], "height_m": item["height"],
                          "location": item["location"], "crown_shape": item.get("crown_shape")})
    spec["limitations"].append(
        "Seven large measured crowns from the same astra trees output are restored because their foliage occludes the forward buildings in frames 0-14; Tree_L01 remains outside the supported ground domain."
    )
    out = RUN / "derived/static/street_specs_v006.json"
    write_new_json(out, spec)

    objects = json.loads((RUN / "derived/objects_v005.json").read_text())
    for row in added:
        objects["objects"].append({
            "id": row["id"].lower(), "kind": "tree",
            "where": f"measured large occluding crown near {row['location'][:2]}",
            "seen_in": ["CAM_FRONT/000", "CAM_FRONT/005", "CAM_FRONT/008", "CAM_FRONT/011", "CAM_FRONT/014"],
            "built_as": [row["id"]],
        })
    write_new_json(RUN / "derived/objects_v006.json", objects)
    log("specs", "occluding_trees_restored", street=str(out), added=len(added), ids=[row["id"] for row in added])
    print(json.dumps({"street": str(out.relative_to(RUN)), "added": added}, indent=2))


if __name__ == "__main__":
    main()
