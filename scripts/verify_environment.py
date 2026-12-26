#!/usr/bin/env python3
"""Check that machine paths and required executable tools are available."""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import subprocess


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--machine", type=pathlib.Path, required=True)
    parser.add_argument("--arc3d-root", type=pathlib.Path)
    args = parser.parse_args()
    machine_file = args.machine.expanduser().resolve()
    data = json.loads(machine_file.read_text())
    checks = {}
    for key in ("datasets_root", "work_root", "envs_root", "blender", "sam3d_repo",
                "sam3d_checkpoints", "hf_home", "torch_home", "codex"):
        value = data.get(key)
        checks[key] = {"value": value, "exists": bool(value and pathlib.Path(value).exists())}
    if args.arc3d_root:
        env = dict(os.environ, ASTRA_MACHINE=str(machine_file))
        proc = subprocess.run([str(args.arc3d_root / "bin/astra"), "help"], env=env,
                              stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        checks["astra_help"] = {"ok": proc.returncode == 0, "stderr": proc.stderr[-300:]}
    ok = all(item["exists"] for item in checks.values() if isinstance(item, dict) and "exists" in item)
    if "astra_help" in checks:
        ok = ok and checks["astra_help"]["ok"]
    print(json.dumps({"ok": ok, "machine": str(machine_file), "checks": checks}, indent=2))
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
