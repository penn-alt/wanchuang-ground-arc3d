#!/usr/bin/env python3
"""Resolve, verify, concatenate if needed, and extract a configured artifact bundle."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import subprocess
import urllib.request


REPO = pathlib.Path(__file__).resolve().parents[1]


def sha256(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def download(url: str, target: pathlib.Path, token: str | None) -> None:
    headers = {"Accept": "application/octet-stream", "User-Agent": "wanchuang-recovery"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, headers=headers)
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix(target.suffix + ".download")
    with urllib.request.urlopen(request) as response, temporary.open("wb") as stream:
        while chunk := response.read(1024 * 1024):
            stream.write(chunk)
    temporary.replace(target)


def fetch_release(row: dict, archive_dir: pathlib.Path) -> pathlib.Path:
    release = row["github_release"]
    repo, tag = release["repo"], release["tag"]
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "wanchuang-recovery"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(f"https://api.github.com/repos/{repo}/releases/tags/{tag}", headers=headers)
    with urllib.request.urlopen(request) as response:
        data = json.load(response)
    by_name = {asset["name"]: asset for asset in data["assets"]}
    downloaded = []
    for part in release["parts"]:
        asset = by_name.get(part["name"])
        if asset is None:
            raise RuntimeError(f"release {repo}@{tag} has no asset {part['name']}")
        target = archive_dir / part["name"]
        if not target.is_file():
            download(asset["url"], target, token)
        expected = part.get("sha256")
        actual = sha256(target)
        if expected and actual != expected:
            raise RuntimeError(f"part sha256 mismatch for {target}: expected {expected}, got {actual}")
        downloaded.append(target)
    if len(downloaded) == 1:
        return downloaded[0]
    archive = archive_dir / row["archive"]
    with archive.open("wb") as output:
        for part in downloaded:
            with part.open("rb") as source:
                while block := source.read(4 * 1024 * 1024):
                    output.write(block)
    return archive


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--id", required=True)
    parser.add_argument("--source", choices=["local", "github_release", "hf"], default="local")
    parser.add_argument("--archive-dir", type=pathlib.Path, required=True)
    parser.add_argument("--dest-root", type=pathlib.Path, required=True)
    parser.add_argument("--repo-id", help="Hugging Face dataset repo id for --source hf")
    parser.add_argument("--revision", default="main")
    args = parser.parse_args()
    archive_dir = args.archive_dir.expanduser().resolve()
    archive_dir.mkdir(parents=True, exist_ok=True)
    config = json.loads((REPO / "config/external_artifacts.json").read_text())
    row = next((item for item in config["artifacts"] if item["id"] == args.id), None)
    if row is None:
        raise SystemExit(f"unknown artifact id {args.id!r}; known: {[x['id'] for x in config['artifacts']]}")
    dest = args.dest_root.expanduser().resolve()
    dest.mkdir(parents=True, exist_ok=True)
    if args.source == "local":
        archive = archive_dir / row["archive"]
        if not archive.is_file():
            raise FileNotFoundError(archive)
    elif args.source == "github_release":
        if "github_release" not in row:
            raise RuntimeError(f"artifact {args.id} has no github_release configuration")
        archive = fetch_release(row, archive_dir)
    else:
        repo_id = args.repo_id or config.get("recommended_remote", {}).get("repo_id")
        if not repo_id or repo_id.startswith("@@"):
            parser.error("HF repo id is not configured; pass --repo-id")
        try:
            from huggingface_hub import hf_hub_download
        except ImportError as exc:
            raise SystemExit("huggingface_hub is required for --source hf") from exc
        archive = pathlib.Path(hf_hub_download(repo_id=repo_id, repo_type="dataset", filename=row["archive"],
                                               revision=args.revision, local_dir=archive_dir))
    expected = row.get("sha256")
    actual = sha256(archive)
    if not expected or expected.startswith("@@") or actual != expected:
        raise RuntimeError(f"sha256 mismatch/not configured for {archive}: expected {expected}, got {actual}")
    subprocess.run(["tar", "--zstd", "-xf", str(archive), "-C", str(dest)], check=True)
    print(json.dumps({"artifact": args.id, "archive": str(archive), "sha256": actual, "extracted_to": str(dest)}, indent=2))


if __name__ == "__main__":
    main()
