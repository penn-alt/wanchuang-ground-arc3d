#!/usr/bin/env python3
"""Create checkpoint-data-v1 and upload split migration assets to the private GitHub repo."""

from __future__ import annotations

import argparse
import http.client
import json
import os
import pathlib
import urllib.parse
import urllib.error
import urllib.request


REPO = pathlib.Path(__file__).resolve().parents[1]


def api(method: str, url: str, token: str, data: bytes | None = None, content_type: str = "application/json"):
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
               "User-Agent": "wanchuang-migration", "Content-Type": content_type}
    request = urllib.request.Request(url, method=method, data=data, headers=headers)
    with urllib.request.urlopen(request) as response:
        return json.load(response)


def upload_file(url: str, token: str, path: pathlib.Path) -> dict:
    parsed = urllib.parse.urlsplit(url)
    connection = http.client.HTTPSConnection(parsed.netloc, timeout=3600)
    connection.putrequest("POST", parsed.path + "?" + parsed.query)
    connection.putheader("Authorization", f"Bearer {token}")
    connection.putheader("Accept", "application/vnd.github+json")
    connection.putheader("User-Agent", "wanchuang-migration")
    connection.putheader("Content-Type", "application/octet-stream")
    connection.putheader("Content-Length", str(path.stat().st_size))
    connection.endheaders()
    sent = 0
    print(f"starting upload {path.name} ({path.stat().st_size} bytes)", flush=True)
    with path.open("rb") as stream:
        while block := stream.read(4 * 1024 * 1024):
            connection.send(block)
            sent += len(block)
            if sent % (128 * 1024 * 1024) < 4 * 1024 * 1024:
                print(f"{path.name}: {sent}/{path.stat().st_size} bytes", flush=True)
    response = connection.getresponse()
    body = response.read()
    connection.close()
    if response.status != 201:
        raise RuntimeError(f"asset upload failed ({response.status}): {body[:1000].decode(errors='replace')}")
    return json.loads(body)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", default="penn-alt/wanchuang-ground-arc3d")
    parser.add_argument("--tag", default="checkpoint-data-v1")
    parser.add_argument("--archive-dir", type=pathlib.Path, required=True)
    parser.add_argument("--asset", action="append", default=[], help="Upload only these asset names")
    args = parser.parse_args()
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        raise SystemExit("Set GITHUB_TOKEN or GH_TOKEN with Contents: Read and write")
    payload = json.dumps({"tag_name": args.tag, "name": "Checkpoint A and B v022 migration data",
                          "body": "Split verified migration bundles for checkpoint A and the full v022 checkpoint B snapshot.",
                          "draft": False, "prerelease": False}).encode()
    try:
        release = api("POST", f"https://api.github.com/repos/{args.repo}/releases", token, payload)
    except urllib.error.HTTPError as exc:
        if exc.code != 422:
            raise
        release = api("GET", f"https://api.github.com/repos/{args.repo}/releases/tags/{args.tag}", token)
    existing = {asset["name"] for asset in release["assets"]}
    manifest = json.loads((REPO / "config/bundle_manifest.json").read_text())
    names = []
    for bundle in manifest["bundles"]:
        names += [part["file"] for part in bundle["release_parts"]]
    names.append("split_assets.sha256")
    if args.asset:
        unknown = sorted(set(args.asset) - set(names))
        if unknown:
            raise SystemExit(f"unknown release assets: {unknown}")
        names = args.asset
    uploaded = []
    for name in names:
        if name in existing:
            continue
        path = args.archive_dir / name
        if not path.is_file():
            raise FileNotFoundError(path)
        url = f"https://uploads.github.com/repos/{args.repo}/releases/{release['id']}/assets?name={name}"
        result = upload_file(url, token, path)
        uploaded.append({"name": result["name"], "size": result["size"], "url": result["browser_download_url"]})
        print(f"uploaded {name} ({result['size']} bytes)")
    print(json.dumps({"release": release["html_url"], "uploaded": uploaded}, indent=2))


if __name__ == "__main__":
    main()
