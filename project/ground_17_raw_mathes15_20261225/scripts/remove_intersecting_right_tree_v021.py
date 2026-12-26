"""Remove Tree_L21, which intersects the reconstructed right facade/terrace."""

from __future__ import annotations

import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/remove_intersecting_right_tree_v021.py")
    street = json.loads((RUN / "derived/static/street_specs_v010.json").read_text())
    street["objects"] = [item for item in street["objects"] if item.get("id") != "Tree_L21"]
    street["limitations"].append(
        "Tree_L21 is omitted because its measured trunk/crown occupies the same space as the reconstructed right building and terrace; retaining it would push stems through the facade and railing."
    )
    write_new_json(RUN / "derived/static/street_specs_v011.json", street)

    objects = json.loads((RUN / "derived/objects_v007.json").read_text())
    for row in objects["objects"]:
        if row["id"] == "tree_l21":
            row.pop("built_as", None)
            row["omitted"] = "Its reconstructed crown/trunk overlaps the right building and terrace; omitted to remove visible geometry intersections."
    write_new_json(RUN / "derived/objects_v008.json", objects)
    log("fix", "intersecting_right_tree_removed", street="derived/static/street_specs_v011.json", tree="Tree_L21")
    print(json.dumps({"street": "derived/static/street_specs_v011.json", "objects": "derived/objects_v008.json"}, indent=2))


if __name__ == "__main__":
    main()
