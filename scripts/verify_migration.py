#!/usr/bin/env python3
"""Verify tracked project state, overlay hashes and configured external archives."""

from __future__ import annotations

import argparse
import hashlib
import json
import pathlib


REPO = pathlib.Path(__file__).resolve().parents[1]


def sha256(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive-dir", type=pathlib.Path)
    args = parser.parse_args()
    state = json.loads((REPO / "config/current_state.json").read_text())
    project = REPO / "project/ground_17_raw_mathes15_20261225"
    required = [project / state[key] for key in ("latest_recipe", "latest_buildings", "latest_composites",
                                                  "latest_street", "latest_objects")]
    required += [REPO / "artifacts/v022/ground_17_raw_mathes15_v022.blend",
                 REPO / "artifacts/v022/ground_17_raw_mathes15_v022.glb",
                 REPO / "visualization/left_gatehouse_iteration_v022/manifest.json"]
    missing = [str(path.relative_to(REPO)) for path in required if not path.is_file()]
    overlay_files = []
    for path in sorted((REPO / "overlays/arc3d").rglob("*")):
        if path.is_file() and path.name != "README.md":
            overlay_files.append({"path": str(path.relative_to(REPO)), "sha256": sha256(path)})
    external = json.loads((REPO / "config/external_artifacts.json").read_text())
    artifacts = []
    for row in external["artifacts"]:
        entry = {"id": row["id"], "archive": row["archive"], "configured_sha256": row.get("sha256")}
        if args.archive_dir:
            path = args.archive_dir / row["archive"]
            entry["exists"] = path.is_file()
            if path.is_file():
                entry["actual_sha256"] = sha256(path)
                entry["sha_match"] = not row.get("sha256") or row["sha256"] == entry["actual_sha256"]
        artifacts.append(entry)
    report = {"ok": not missing and all(a.get("sha_match", True) for a in artifacts), "missing": missing,
              "state": state, "overlay_files": overlay_files, "external_artifacts": artifacts}
    print(json.dumps(report, indent=2))
    if not report["ok"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
