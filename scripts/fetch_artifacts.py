#!/usr/bin/env python3
"""Download/resolve, verify and extract a configured external artifact bundle."""

from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import shutil
import subprocess


REPO = pathlib.Path(__file__).resolve().parents[1]


def sha256(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--id", required=True)
    parser.add_argument("--source", choices=["local", "hf"], default="local")
    parser.add_argument("--archive-dir", type=pathlib.Path)
    parser.add_argument("--dest-root", type=pathlib.Path, required=True)
    parser.add_argument("--repo-id", help="Hugging Face dataset repo id for --source hf")
    parser.add_argument("--revision", default="main")
    args = parser.parse_args()
    config = json.loads((REPO / "config/external_artifacts.json").read_text())
    row = next((item for item in config["artifacts"] if item["id"] == args.id), None)
    if row is None:
        raise SystemExit(f"unknown artifact id {args.id!r}; known: {[x['id'] for x in config['artifacts']]}")
    dest = args.dest_root.expanduser().resolve()
    dest.mkdir(parents=True, exist_ok=True)
    archive: pathlib.Path
    if args.source == "local":
        if args.archive_dir is None:
            parser.error("--archive-dir is required with --source local")
        archive = args.archive_dir.expanduser().resolve() / row["archive"]
        if not archive.is_file():
            raise FileNotFoundError(archive)
    else:
        repo_id = args.repo_id or config.get("recommended_remote", {}).get("repo_id")
        if not repo_id or repo_id.startswith("@@"):
            parser.error("HF repo id is not configured; pass --repo-id or update external_artifacts.json")
        try:
            from huggingface_hub import hf_hub_download
        except ImportError as exc:
            raise SystemExit("huggingface_hub is required for --source hf") from exc
        archive = pathlib.Path(hf_hub_download(repo_id=repo_id, repo_type="dataset", filename=row["archive"],
                                               revision=args.revision, local_dir=args.archive_dir))
    expected = row.get("sha256")
    if expected and expected.startswith("@@"):
        expected = None
    actual = sha256(archive)
    if expected is None:
        raise RuntimeError(f"artifact sha256 is not configured in external_artifacts.json; got {actual}")
    if actual != expected:
        raise RuntimeError(f"sha256 mismatch for {archive}: expected {expected}, got {actual}")
    subprocess.run(["tar", "--zstd", "-xf", str(archive), "-C", str(dest)], check=True)
    print(json.dumps({"artifact": args.id, "archive": str(archive), "sha256": actual, "extracted_to": str(dest)}, indent=2))


if __name__ == "__main__":
    main()
