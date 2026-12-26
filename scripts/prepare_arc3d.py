#!/usr/bin/env python3
"""Clone pinned upstream ARC3D and apply the Wanchuang local overlay."""

from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import shutil
import subprocess


REPO = pathlib.Path(__file__).resolve().parents[1]
LOCK = json.loads((REPO / "config/checkpoint_a.lock.json").read_text())


def sha256(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def run(*args: str, cwd: pathlib.Path | None = None) -> None:
    subprocess.run(args, cwd=cwd, check=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dest", type=pathlib.Path, required=True)
    parser.add_argument("--upstream", default=LOCK["arc3d"]["upstream"])
    parser.add_argument("--commit", default=LOCK["arc3d"]["commit"])
    args = parser.parse_args()
    dest = args.dest.expanduser().resolve()
    if not (dest / ".git").is_dir():
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists():
            raise RuntimeError(f"{dest} exists but is not a Git checkout")
        run("git", "clone", "--filter=blob:none", args.upstream, str(dest))
    run("git", "checkout", args.commit, cwd=dest)
    overlay = REPO / "overlays/arc3d"
    copied = []
    for source in sorted(overlay.rglob("*")):
        if not source.is_file() or source.name == "README.md":
            continue
        relative = source.relative_to(overlay)
        target = dest / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        copied.append({"path": str(relative), "sha256": sha256(target)})
    manifest = {
        "upstream": args.upstream,
        "commit": args.commit,
        "overlay_files": copied,
        "note": "The checkout is intentionally left with this reviewed local working-tree overlay.",
    }
    (dest / ".wanchuang_overlay.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({"dest": str(dest), "commit": args.commit, "overlay_files": len(copied)}, indent=2))


if __name__ == "__main__":
    main()
