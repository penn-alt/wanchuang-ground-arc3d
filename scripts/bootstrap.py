#!/usr/bin/env python3
"""Restore the curated v022 project on a new machine with portable paths."""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import shutil
import subprocess


REPO = pathlib.Path(__file__).resolve().parents[1]
PROJECT_NAME = "ground_17_raw_mathes15_20261225"


def write_json(path: pathlib.Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n")


def verify_source(source: pathlib.Path, skip: bool) -> bool:
    checksum = REPO / "config/source_checkpoint_a_checksums.sha256"
    if not (source / "checksums.sha256").is_file():
        raise FileNotFoundError(f"missing {source / 'checksums.sha256'}")
    if skip:
        return False
    result = subprocess.run(["sha256sum", "-c", "checksums.sha256"], cwd=source,
                            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"checkpoint A checksum verification failed: {result.stderr[-500:]}")
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--external-root", type=pathlib.Path, required=True,
                        help="Directory containing extracted checkpoint_a_input/")
    parser.add_argument("--work-root", type=pathlib.Path, required=True)
    parser.add_argument("--arc3d-root", type=pathlib.Path)
    parser.add_argument("--envs-root", type=pathlib.Path)
    parser.add_argument("--tooling-json", type=pathlib.Path,
                        help="JSON with blender, sam3d_repo, sam3d_checkpoints, hf_home, torch_home, codex")
    parser.add_argument("--skip-source-checksums", action="store_true")
    parser.add_argument("--skip-machine-config", action="store_true")
    args = parser.parse_args()

    external = args.external_root.expanduser().resolve()
    source = external / "checkpoint_a_input"
    work = args.work_root.expanduser().resolve()
    if not source.is_dir():
        raise FileNotFoundError(f"checkpoint A not found at {source}; fetch and extract checkpoint-a-v001 first")
    source_ok = verify_source(source, args.skip_source_checksums)
    if work.exists() and any(work.iterdir()):
        raise FileExistsError(f"work root is not empty: {work}")
    work.mkdir(parents=True, exist_ok=True)

    datasets = work / "datasets"
    datasets.mkdir()
    dataset_link = datasets / "ground_17_raw_mathes15"
    dataset_link.symlink_to(source / "datasets/ground_17_raw_mathes15", target_is_directory=True)
    runtime = work / "runtime"
    runtime.mkdir()
    (runtime / "inputs").symlink_to(source / "runtime/inputs", target_is_directory=True)
    project_parent = runtime / "projects/wanchuang_ground"
    project_parent.mkdir(parents=True)
    project = project_parent / PROJECT_NAME
    shutil.copytree(REPO / "project" / PROJECT_NAME, project)
    for directory in ("checkpoints", "runtime", "cache"):
        (project / directory).mkdir(parents=True, exist_ok=True)
    validation = project / "outputs_validation"
    (project / "outputs").mkdir(exist_ok=True)
    shutil.move(str(validation), str(project / "outputs/validation"))
    shutil.copytree(REPO / "artifacts/v022", project / "outputs/restored/v022")
    (project / "outputs/exports").mkdir(parents=True, exist_ok=True)
    shutil.copy2(REPO / "artifacts/v022/ground_17_raw_mathes15_v022.blend", project / "outputs/")
    shutil.copy2(REPO / "artifacts/v022/ground_17_raw_mathes15_v022.glb", project / "outputs/exports/")
    (project / "data").symlink_to(source / "datasets/ground_17_raw_mathes15", target_is_directory=True)
    marker = json.loads((project / "astra_project.json").read_text())
    marker.update({
        "project": str(project),
        "project_name": "wanchuang_ground",
        "workspace_link": None,
        "data_target": str(source / "datasets/ground_17_raw_mathes15"),
    })
    write_json(project / "astra_project.json", marker)

    machine_path = work / "machine.json"
    if not args.skip_machine_config:
        if args.envs_root is None:
            parser.error("--envs-root is required unless --skip-machine-config is used")
        template = json.loads((REPO / "config/machine.template.json").read_text())
        tooling = json.loads(args.tooling_json.read_text()) if args.tooling_json else {}
        values = {
            "@@DATASETS_ROOT@@": str(datasets),
            "@@WORK_ROOT@@": str(runtime),
            "@@ENVS_ROOT@@": str(args.envs_root.expanduser().resolve()),
            "@@BLENDER@@": str(tooling.get("blender", args.envs_root / "../runtime/blender-5.2.1-linux-x64/blender")),
            "@@SAM3D_REPO@@": str(tooling.get("sam3d_repo", args.envs_root / "../src/sam-3d-objects")),
            "@@SAM3D_CHECKPOINTS@@": str(tooling.get("sam3d_checkpoints", args.envs_root / "../src/sam-3d-objects/checkpoints/hf")),
            "@@HF_HOME@@": str(tooling.get("hf_home", work / "cache/huggingface")),
            "@@TORCH_HOME@@": str(tooling.get("torch_home", work / "cache/torch")),
            "@@CODEX@@": str(tooling.get("codex", work / "runtime/codex/0.164.0-alpha.11.1/codex")),
        }
        for key, value in values.items():
            template = {k: (v.replace(key, value) if isinstance(v, str) else v) for k, v in template.items()}
        write_json(machine_path, template)
        (work / "activate.sh").write_text(
            f'export WANCHUANG_ROOT="{work}"\n'
            f'export WANCHUANG_CHECKPOINT_A="{source}"\n'
            f'export ASTRA_MACHINE="{machine_path}"\n'
            f'export WANCHUANG_PROJECT="{project}"\n'
            f'export PATH="{args.envs_root / "arc3d_env/bin"}:$PATH"\n'
        )

    report = {
        "schema": "wanchuang-bootstrap-report-v001",
        "checkpoint_a": str(source),
        "checkpoint_a_checksums_verified": source_ok,
        "work_root": str(work),
        "project": str(project),
        "machine_config": str(machine_path) if machine_path.is_file() else None,
        "arc3d_root": str(args.arc3d_root.expanduser().resolve()) if args.arc3d_root else None,
        "latest_scene": "v022",
    }
    write_json(work / "recovery_report.json", report)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
