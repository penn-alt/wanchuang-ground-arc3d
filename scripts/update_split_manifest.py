#!/usr/bin/env python3
"""Write chunk SHA-256 metadata into config and split_assets.sha256."""

from __future__ import annotations

import argparse
import hashlib
import json
import pathlib


REPO = pathlib.Path(__file__).resolve().parents[1]
SPECS = {
    "checkpoint_a_input.tar.zst": "checkpoint_a_input.tar.zst.part-",
    "checkpoint_b_input_v022_full.tar.zst": "checkpoint_b_input_v022_full.tar.zst.part-",
}


def sha256(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--bundle-dir", type=pathlib.Path, required=True)
    args = parser.parse_args()
    root = args.bundle_dir.expanduser().resolve()
    chunks = {}
    lines = []
    for archive, prefix in SPECS.items():
        paths = sorted(root.glob(prefix + "??"))
        if not paths:
            raise FileNotFoundError(f"no chunks for {archive}")
        rows = []
        for path in paths:
            digest = sha256(path)
            rows.append({"name": path.name, "bytes": path.stat().st_size, "sha256": digest})
            lines.append(f"{digest}  {path.name}")
        chunks[archive] = rows
    (root / "split_assets.sha256").write_text("\n".join(lines) + "\n")
    external_path = REPO / "config/external_artifacts.json"
    external = json.loads(external_path.read_text())
    for row in external["artifacts"]:
        if row["archive"] in chunks:
            row["github_release"]["parts"] = chunks[row["archive"]]
    external_path.write_text(json.dumps(external, indent=2) + "\n")
    manifest_path = REPO / "config/bundle_manifest.json"
    manifest = json.loads(manifest_path.read_text())
    for row in manifest["bundles"]:
        if row["file"] in chunks:
            row["release_parts"] = [
                {"file": item["name"], "bytes": item["bytes"], "sha256": item["sha256"]}
                for item in chunks[row["file"]]
            ]
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({key: len(value) for key, value in chunks.items()}, indent=2))


if __name__ == "__main__":
    main()
