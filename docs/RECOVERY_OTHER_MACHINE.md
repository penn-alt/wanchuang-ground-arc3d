# 在另一台电脑快速恢复

## 1. 目标电脑要求

- Ubuntu Linux，x86_64。
- NVIDIA GPU 与可用的 CUDA 驱动；渲染和 SAM 3D 需要 GPU。
- 至少 100 GB 空闲磁盘：Conda 环境、Blender、模型权重和完整输入通常占 30–60 GB。
- 已安装 `git`、`git-lfs`、`tar`、`zstd`、`curl`、`python3`。
- 推荐安装 Miniforge/Mamba。
- GitHub 与 Hugging Face 私有仓库访问权限。

建议将路径分开：

```text
/data/wanchuang-ground/        恢复后的项目和机器配置
/data/envs/                    arc3d_env、scene_inputs、sam3d-objects
/data/tools/ARC3D              固定 commit + overlay 的 ARC3D
/data/tools/blender-5.2.1       Blender 5.2.1
/data/tools/codex               Codex 0.164.0-alpha.11.1
/data/cache/huggingface         HF 模型缓存
/data/cache/torch               Torch 缓存
```

## 2. 克隆 GitHub 仓库

```bash
git clone <private-github-repo-url> wanchuang_ground_arc3d
cd wanchuang_ground_arc3d
git lfs install --local
git lfs pull
```

仓库里的 `.blend`、`.glb`、图片、NPZ 使用 Git LFS。若没有执行 `git lfs pull`，这些文件只会是 LFS 指针。

检查仓库自身：

```bash
python scripts/verify_migration.py
```

此时外部数据包尚未下载，验证器会显示已登记的外部归档还没有本地文件；这是正常的。

## 3. 准备 ARC3D

```bash
python scripts/prepare_arc3d.py --dest /data/tools/ARC3D
```

脚本会：

1. 克隆 `https://github.com/nicolasugrinovic/ARC3D.git`；
2. checkout commit `aa1b402f4999c46cf78b5f61d5f23cba9ba50988`；
3. 覆盖 `overlays/arc3d` 中 4 个经过检查的本地文件；
4. 写入 `.wanchuang_overlay.json` 记录 overlay 哈希。

ARC3D checkout 会显示本地工作区修改，这是预期状态，不要执行 `git reset --hard`。

## 4. 安装运行环境

请按 ARC3D 上游 README 完成以下步骤。仓库 `config/` 中已保存同版本环境文件：

```bash
mamba env create -p /data/envs/arc3d_env \
  -f config/arc3d_environment.yml
mamba env create -p /data/envs/scene_inputs \
  -f config/arc3d_environment_scene_inputs.yml
```

SAM 3D Objects 需按 ARC3D 上游的 `scripts/install_sam3d.sh` 安装到：

```text
/data/envs/sam3d-objects
/data/tools/sam-3d-objects
```

还需安装在 `ARC3D/README.md` 中指定版本的 Blender 5.2.1 与 Codex 0.164.0-alpha.11.1，并完成：

```bash
hf auth login
/path/to/codex login
```

不要把 token、Codex 登录文件或模型权重复制进仓库。

## 5. 获取 checkpoint A

外部归档保存在私有 Hugging Face Dataset `hypGoCqr/wanchuang-ground-artifacts`。在目标电脑完成 `hf auth login`，或设置具有读取权限的 `HF_TOKEN`：

```bash
export HF_TOKEN=<token>
python scripts/fetch_artifacts.py \
  --id checkpoint-a-v001 \
  --source hf \
  --repo-id hypGoCqr/wanchuang-ground-artifacts \
  --archive-dir ./archive-bundles \
  --dest-root ./external
```

脚本会：

1. 下载完整 `checkpoint_a_input.tar.zst`；
2. 与 `config/external_artifacts.json` 的 SHA-256 比对；
3. 解压到 `./external/checkpoint_a_input`。

离线迁移时，将 `checkpoint_a_input.tar.zst` 放到 `./archive-bundles/`，运行：

```bash
python scripts/fetch_artifacts.py \
  --id checkpoint-a-v001 --source local \
  --archive-dir ./archive-bundles --dest-root ./external
```

## 6. 准备工具配置

复制示例并填写目标机器路径：

```bash
cp config/tooling.example.json config/tooling.local.json
```

示例文件包含：

```json
{
  "blender": "/data/tools/blender-5.2.1-linux-x64/blender",
  "sam3d_repo": "/data/tools/sam-3d-objects",
  "sam3d_checkpoints": "/data/tools/sam-3d-objects/checkpoints/hf",
  "hf_home": "/data/cache/huggingface",
  "torch_home": "/data/cache/torch",
  "codex": "/data/tools/codex/0.164.0-alpha.11.1/codex"
}
```

## 7. 恢复项目

```bash
python scripts/bootstrap.py \
  --external-root ./external \
  --work-root /data/wanchuang-ground \
  --arc3d-root /data/tools/ARC3D \
  --envs-root /data/envs \
  --tooling-json config/tooling.local.json
```

脚本会恢复：

- `project/ground_17_raw_mathes15_20261225/` 的 Spec、脚本、日志和语义证据；
- `v022.blend`、`v022.glb` 和验证报告；
- checkpoint A 到新路径的只读软链接；
- `data/`、`datasets/ground_17_raw_mathes15` 和 `runtime/inputs`；
- 新的 `machine.json` 与 `activate.sh`；
- `recovery_report.json`。

加载机器配置：

```bash
source /data/wanchuang-ground/activate.sh
```

## 8. 验证恢复结果

```bash
python scripts/verify_environment.py \
  --machine "$ASTRA_MACHINE" \
  --arc3d-root /data/tools/ARC3D

cd "$WANCHUANG_CHECKPOINT_A"
sha256sum -c checksums.sha256
cd -

cd "$WANCHUANG_PROJECT"
/data/tools/ARC3D/bin/astra specs check \
  --run . \
  --buildings derived/buildings/building_inventory_v008.json \
  --tiles derived/materials/surface_tiles_v009.json \
  --street derived/static/street_specs_v011.json
/data/tools/ARC3D/bin/astra specs check \
  --run . --composites derived/composites/composites_v006.json
```

`recipe_v022.json` 使用空车辆列表，这是车辆移除阶段记录过的目标范围 bypass；完整 Recipe 检查器会按 ARC3D 通用规则报告 `vehicles must be a non-empty list`。建筑、街道、Composite 和对象文件应分别检查通过。

进行一次新版本构建：

```bash
/data/tools/ARC3D/bin/astra build \
  --run . \
  --recipe derived/recipe_v022.json \
  --version v023
```

不要覆盖 v022；恢复后第一次构建应使用新版本号。

## 9. 恢复可视化检查

```text
visualization/left_gatehouse_iteration_v022/
├── evidence/semantic_masks_used.jpg
├── evidence/gatehouse_semantic_consistency_v001.png
├── gate_crops/
├── comparisons/CAM_FRONT/
├── contact_sheet_original_vs_v022_15.jpg
├── frame_metrics.csv
└── index.html
```

先打开 `contact_sheet_original_vs_v022_15.jpg` 确认视图，再打开 `index.html` 查看逐帧三联图。

## 10. 可选：完整历史快照

GitHub 仓库已经足以继续迭代。若还需要所有失败版本、旧 GLB、实验目录和旧可视化，下载：

```bash
python scripts/fetch_artifacts.py \
  --id checkpoint-b-v022-full --source hf \
  --repo-id hypGoCqr/wanchuang-ground-artifacts \
  --archive-dir ./archive-bundles \
  --dest-root ./external/archive
```

解压后是原始 `checkpoint_b_input` 全目录快照，仅供审计和历史回看。

## 常见问题

### Git 中图片或 Blender 文件只有一百多字节

未执行 Git LFS：

```bash
git lfs install --local
git lfs pull
```

### `astra` 找不到模型或机器路径

确认：

```bash
echo "$ASTRA_MACHINE"
python scripts/verify_environment.py --machine "$ASTRA_MACHINE" --arc3d-root /data/tools/ARC3D
```

### Blender 无法启动 GPU 渲染

检查 `nvidia-smi`、CUDA 驱动和 Blender 路径；渲染命令需在当前用户可访问 NVIDIA 设备的终端运行。

### checkpoint A 校验失败

删除损坏的 `external/checkpoint_a_input` 并重新运行 `fetch_artifacts.py`。不要修改 checkpoint A 内文件；所有新工作都写入 checkpoint B 恢复目录。

### ARC3D 子模块显示修改

这是本地 overlay 的正常状态。查看 `.wanchuang_overlay.json` 确认 4 个文件；不要用 `git reset --hard` 清除。
