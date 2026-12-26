#!/usr/bin/env python3
"""Create/upload the external migration archives to a private Hugging Face dataset."""

from __future__ import annotations

import argparse
import pathlib


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-id", required=True)
    parser.add_argument("--archive-dir", type=pathlib.Path, required=True)
    parser.add_argument("--archive", action="append", default=[])
    args = parser.parse_args()
    try:
        from huggingface_hub import HfApi
    except ImportError as exc:
        raise SystemExit("Install huggingface_hub and run `hf auth login` first") from exc
    api = HfApi()
    if api.token is None:
        raise SystemExit("Hugging Face is not authenticated; run `hf auth login` first")
    api.create_repo(repo_id=args.repo_id, repo_type="dataset", private=True, exist_ok=True)
    names = args.archive or sorted(path.name for path in args.archive_dir.glob("*.tar.zst"))
    for name in names:
        path = args.archive_dir / name
        if not path.is_file():
            raise FileNotFoundError(path)
        api.upload_file(path_or_fileobj=str(path), path_in_repo=name, repo_id=args.repo_id, repo_type="dataset")
        print(f"uploaded {name}")


if __name__ == "__main__":
    main()
