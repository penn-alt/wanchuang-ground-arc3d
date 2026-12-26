# 另一台电脑完整恢复指南

本文档是 `wanchuang-ground-arc3d` 的唯一完整恢复入口。按本文顺序操作，可以从一个全新的 Ubuntu 电脑恢复出当前 **v022** 场景及后续迭代环境。

本文使用的基础目录如下；磁盘空间不足时可整体替换为其他绝对路径，但后续命令要保持一致：

```text
/data/wanchuang_ground_arc3d/  从 GitHub 克隆的仓库
/data/wanchuang-ground/        下载的数据和恢复后的工作目录
/data/envs/                    Conda 环境
/data/tools/                   ARC3D、Blender、Codex、SAM 3D
/data/cache/                   Hugging Face / Torch / Conda / pip 缓存
```

## 1. 远端资源

- 私有 GitHub 代码仓库：<https://github.com/penn-alt/wanchuang-ground-arc3d>
- 私有 Hugging Face 数据仓库：<https://huggingface.co/datasets/hypGoCqr/wanchuang-ground-artifacts>
- 固定恢复标签：`migration-complete-v1`
- 当前场景：`v022`
- ARC3D 上游仓库：<https://github.com/nicolasugrinovic/ARC3D>
- ARC3D 固定 commit：`aa1b402f4999c46cf78b5f61d5f23cba9ba50988`

GitHub 仓库包含：

- 当前 v022 的 Spec、Composite、Recipe、脚本、日志与验证报告。
- v022 `.blend`、`.glb` 和最终可视化，使用 Git LFS。
- ARC3D 的 4 个本地 overlay 文件。
- 项目恢复、数据下载与环境验证脚本。

Hugging Face Dataset 包含：

```text
checkpoint_a_input.tar.zst              3,072,674,967 bytes
  SHA-256 8d15792b86c4f3b6ffb522a360104e5aed003b81b8e82b83367df225f9388b7d

checkpoint_b_input_v022_full.tar.zst    1,885,730,547 bytes
  SHA-256 6d28107d337fcd6e314dd3208297a4cdb59ce805b1d9217472982932a0368a5e
```

恢复当前项目必须获取 checkpoint A；checkpoint B 完整快照是可选的历史审计数据。

## 2. 电脑要求

- Ubuntu Linux，x86_64。
- 支持 CUDA 的 NVIDIA GPU；渲染、SAM 3 和 SAM 3D 需要 GPU。
- 至少 100 GB 空闲磁盘；建议 150 GB。
- 可以访问 GitHub、Hugging Face、GitHub Releases 和 Conda/PyPI。
- GitHub 账号有 `penn-alt/wanchuang-ground-arc3d` 的只读及 Git LFS 权限。
- Hugging Face 账号有 `hypGoCqr/wanchuang-ground-artifacts` 的读取权限。
- 建议准备一个独立的 Hugging Face read token。

## 3. 安装系统依赖

```bash
sudo apt-get update
sudo apt-get install -y \
  build-essential ca-certificates curl git git-lfs tar zstd \
  bzip2 unzip screen pkg-config libgl1 libglib2.0-0

git lfs version
```

如尚未安装 NVIDIA 驱动，请先根据目标电脑的 GPU/CUDA 情况安装并由 `nvidia-smi` 验证。本文不代替系统驱动安装。

## 4. 安装 Miniforge / Mamba

```bash
mkdir -p /data/tools /data/cache
curl -fsSL \
  https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Linux-x86_64.sh \
  -o /tmp/Miniforge3-Linux-x86_64.sh
bash /tmp/Miniforge3-Linux-x86_64.sh -b -p /data/tools/miniforge3

export PATH=/data/tools/miniforge3/bin:$PATH
conda init bash
conda config --set pkgs_dirs /data/cache/conda-pkgs
export PIP_CACHE_DIR=/data/cache/pip

mamba --version
```

重新打开终端后启动文件会自动初始化 Conda；继续操作前也可以手动执行：

```bash
source /data/tools/miniforge3/etc/profile.d/conda.sh
source /data/tools/miniforge3/etc/profile.d/mamba.sh
```

## 5. 登录并克隆 GitHub 仓库

仓库是私有的。使用 GitHub CLI、SSH 或 Git credential 完成认证，然后执行：

```bash
cd /data
git lfs install
git clone https://github.com/penn-alt/wanchuang-ground-arc3d.git
cd /data/wanchuang_ground_arc3d

# 固定到已验证的迁移标签；后续开发再创建新分支
git checkout migration-complete-v1
git lfs install --local
git lfs pull
```

确认 LFS 文件已经实际下载：

```bash
stat -c '%s %n' \
  artifacts/v022/ground_17_raw_mathes15_v022.blend \
  artifacts/v022/ground_17_raw_mathes15_v022.glb

python3 scripts/verify_migration.py
```

预期大小约为：

```text
14559831 artifacts/v022/ground_17_raw_mathes15_v022.blend
28876968 artifacts/v022/ground_17_raw_mathes15_v022.glb
```

若文件只有一百多字节，说明没有拉取 LFS：

```bash
git lfs install --local
git lfs pull
```

## 6. 获取固定版本 ARC3D 并应用 overlay

```bash
cd /data/wanchuang_ground_arc3d
python3 scripts/prepare_arc3d.py --dest /data/tools/ARC3D
```

此步骤会：

1. 从 `https://github.com/nicolasugrinovic/ARC3D.git` 克隆 ARC3D；
2. checkout 固定 commit `aa1b402f4999c46cf78b5f61d5f23cba9ba50988`；
3. 覆盖 4 个本项目的 overlay 文件；
4. 写入 `/data/tools/ARC3D/.wanchuang_overlay.json`。

检查工具入口：

```bash
/data/tools/ARC3D/bin/astra help | tail -10
```

ARC3D checkout 中会出现本地修改，这是预期状态。不要在该目录执行 `git reset --hard`。

## 7. 配置 Hugging Face 与 Codex 登录

### Hugging Face

为当前 shell 设置 read token：

```bash
export HF_TOKEN=<你的 Hugging Face read token>
export HF_HOME=/data/cache/huggingface
export TORCH_HOME=/data/cache/torch
```

也可以完成环境安装后使用 `hf auth login`。不要把 token 写入仓库、脚本或 GitHub。

### Codex

```bash
/data/tools/ARC3D/scripts/install_codex.sh \
  /data/tools/codex 0.164.0-alpha.11.1

/data/tools/codex/0.164.0-alpha.11.1/codex login
```

登录完成后，机器配置将指向：

```text
/data/tools/codex/0.164.0-alpha.11.1/codex
```

## 8. 安装三个运行环境

### 8.1 ARC3D 工具环境

```bash
cd /data/wanchuang_ground_arc3d
mamba env create -y -p /data/envs/arc3d_env \
  -f config/arc3d_environment.yml
```

### 8.2 SAM 3 / 场景预处理环境

```bash
mamba env create -y -p /data/envs/scene_inputs \
  -f config/arc3d_environment_scene_inputs.yml
```

下载 SAM 3 权重：

```bash
/data/envs/scene_inputs/bin/python - <<'PY'
from huggingface_hub import hf_hub_download
hf_hub_download("facebook/sam3", "sam3.pt")
PY
```

### 8.3 SAM 3D Objects 环境与权重

```bash
export PATH=/data/tools/miniforge3/bin:$PATH
export HF_HOME=/data/cache/huggingface
export TORCH_HOME=/data/cache/torch
export HF_TOKEN=<你的 Hugging Face token>

/data/tools/ARC3D/scripts/install_sam3d.sh \
  /data/tools/sam-3d-objects \
  /data/envs/sam3d-objects \
  --checkpoints
```

该步骤会编译 PyTorch3D/gsplat 并下载约 13 GB 权重，通常需要 30–60 分钟。

确认安装：

```bash
/data/envs/arc3d_env/bin/python --version
/data/envs/scene_inputs/bin/python --version
/data/envs/sam3d-objects/bin/python \
  -c "import torch, pytorch3d, kaolin, gsplat; print(torch.__version__, torch.cuda.is_available())"
```

## 9. 安装 Blender 5.2.1

```bash
mkdir -p /data/tools
curl -fL \
  https://download.blender.org/release/Blender5.2/blender-5.2.1-linux-x64.tar.xz \
  -o /tmp/blender-5.2.1-linux-x64.tar.xz
tar -xJf /tmp/blender-5.2.1-linux-x64.tar.xz -C /data/tools

/data/tools/blender-5.2.1-linux-x64/blender --version
```

## 10. 从 Hugging Face 下载 checkpoint A

```bash
cd /data/wanchuang_ground_arc3d
mkdir -p /data/wanchuang-ground/archive-bundles \
         /data/wanchuang-ground/external

export HF_TOKEN=<你的 Hugging Face read token>

/data/envs/scene_inputs/bin/python scripts/fetch_artifacts.py \
  --id checkpoint-a-v001 \
  --source hf \
  --repo-id hypGoCqr/wanchuang-ground-artifacts \
  --archive-dir /data/wanchuang-ground/archive-bundles \
  --dest-root /data/wanchuang-ground/external
```

脚本会自动：

1. 下载 `checkpoint_a_input.tar.zst`；
2. 校验完整 SHA-256；
3. 解压为 `/data/wanchuang-ground/external/checkpoint_a_input`。

离线恢复时，把 `checkpoint_a_input.tar.zst` 拷入 `archive-bundles/`，将 `--source hf` 改为 `--source local`，并删除 `--repo-id`。

验证解压后的 1,557 项源文件：

```bash
cd /data/wanchuang-ground/external/checkpoint_a_input
sha256sum -c checksums.sha256
cd /data/wanchuang_ground_arc3d
```

## 11. 写本机工具配置

```bash
cd /data/wanchuang_ground_arc3d
cat > config/tooling.local.json <<'EOF'
{
  "blender": "/data/tools/blender-5.2.1-linux-x64/blender",
  "sam3d_repo": "/data/tools/sam-3d-objects",
  "sam3d_checkpoints": "/data/tools/sam-3d-objects/checkpoints/hf",
  "hf_home": "/data/cache/huggingface",
  "torch_home": "/data/cache/torch",
  "codex": "/data/tools/codex/0.164.0-alpha.11.1/codex"
}
EOF
```

## 12. 恢复 checkpoint B v022 项目

```bash
cd /data/wanchuang_ground_arc3d

python3 scripts/bootstrap.py \
  --external-root /data/wanchuang-ground/external \
  --work-root /data/wanchuang-ground \
  --arc3d-root /data/tools/ARC3D \
  --envs-root /data/envs \
  --tooling-json config/tooling.local.json
```

恢复后的核心路径：

```text
/data/wanchuang-ground/runtime/projects/wanchuang_ground/
  ground_17_raw_mathes15_20261225/
/data/wanchuang-ground/machine.json
/data/wanchuang-ground/activate.sh
/data/wanchuang-ground/recovery_report.json
```

加载恢复环境：

```bash
source /data/wanchuang-ground/activate.sh
echo "$ASTRA_MACHINE"
echo "$WANCHUANG_PROJECT"
echo "$WANCHUANG_CHECKPOINT_A"
```

## 13. 验证恢复结果

### 13.1 工具链

```bash
cd /data/wanchuang_ground_arc3d
/data/envs/scene_inputs/bin/python scripts/verify_environment.py \
  --machine /data/wanchuang-ground/machine.json \
  --arc3d-root /data/tools/ARC3D
```

### 13.2 ARC3D 预检

```bash
cd /data/tools/ARC3D
ASTRA_MACHINE=/data/wanchuang-ground/machine.json \
  /data/envs/arc3d_env/bin/python -m toolkit.preflight
```

如果只有上游示例 `scenes` 检查失败，可以忽略；工具路径、环境、GPU、Blender 和 Codex 检查应通过。

### 13.3 Checkpoint A 校验

```bash
cd "$WANCHUANG_CHECKPOINT_A"
sha256sum -c checksums.sha256
cd "$WANCHUANG_PROJECT"
```

### 13.4 v022 Spec 检查

```bash
cd "$WANCHUANG_PROJECT"

/data/tools/ARC3D/bin/astra specs check \
  --run . \
  --buildings derived/buildings/building_inventory_v008.json \
  --tiles derived/materials/surface_tiles_v009.json \
  --street derived/static/street_specs_v011.json

/data/tools/ARC3D/bin/astra specs check \
  --run . \
  --composites derived/composites/composites_v006.json
```

两条命令都应输出：

```text
PASSED: 0 error(s), 0 warning(s)
```

`recipe_v022.json` 的空车辆列表是车辆移除阶段的有意选择；ARC3D 通用 Recipe 检查器会要求车辆列表非空，因此本项目按建筑、街道、Composite 和对象文件分别检查。

### 13.5 验证旧构建可以重新生成

不要覆盖 v022。使用新版本号测试：

```bash
cd "$WANCHUANG_PROJECT"
/data/tools/ARC3D/bin/astra build \
  --run . \
  --recipe derived/recipe_v022.json \
  --version v023
```

预期结果包含：

```text
ground_17_raw_mathes15_v023.blend
ground_17_raw_mathes15_v023.glb
camera_gate_passed: true
camera_gate_max_px 小于 0.001
```

## 14. 查看恢复后的场景与证据

```text
visualization/left_gatehouse_iteration_v022/
├── contact_sheet_original_vs_v022_15.jpg
├── comparisons/CAM_FRONT/
├── gate_crops/
├── evidence/semantic_masks_used.jpg
├── evidence/gatehouse_semantic_consistency_v001.png
├── frame_metrics.csv
└── index.html
```

对应产物已恢复到：

```text
/data/wanchuang-ground/runtime/projects/wanchuang_ground/
  ground_17_raw_mathes15_20261225/outputs/
```

## 15. 可选：恢复完整历史快照

GitHub 仓库已包含继续开发所需的 v022 状态。若还要全部旧 GLB、失败渲染、实验和旧可视化：

```bash
cd /data/wanchuang_ground_arc3d
export HF_TOKEN=<你的 Hugging Face read token>

/data/envs/scene_inputs/bin/python scripts/fetch_artifacts.py \
  --id checkpoint-b-v022-full \
  --source hf \
  --repo-id hypGoCqr/wanchuang-ground-artifacts \
  --archive-dir /data/wanchuang-ground/archive-bundles \
  --dest-root /data/wanchuang-ground/external/archive
```

解压结果为 `/data/wanchuang-ground/external/archive/checkpoint_b_input`。这是历史审计快照，不建议直接在旧副本上继续开发。

## 16. 开始后续迭代

```bash
cd /data/wanchuang_ground_arc3d
git switch -c iteration/building-v023
cd "$WANCHUANG_PROJECT"
```

约定：

- 不覆盖旧 Spec，始终创建新的 `_vNNN` 文件。
- 不覆盖旧 Blender，始终使用新的 `--version`。
- 每次提交前更新 `config/current_state.json` 和验证结果。
- 不提交 token、模型权重、Conda 环境、缓存或 checkpoint A。
- 大二进制文件继续使用 Git LFS。

## 17. 常见问题

### Git LFS 文件异常

```bash
git lfs install --local
git lfs pull
git lfs ls-files
```

### Hugging Face 私有数据无法下载

```bash
echo ${HF_TOKEN:+HF_TOKEN_is_set}
/data/envs/scene_inputs/bin/python -c \
  "from huggingface_hub import HfApi; print(HfApi().whoami()['name'])"
```

确认使用的是有权限读取私有数据集 `hypGoCqr/wanchuang-ground-artifacts` 的 Token。

### `astra` 报机器配置错误

```bash
source /data/wanchuang-ground/activate.sh
/data/envs/scene_inputs/bin/python /data/wanchuang_ground_arc3d/scripts/verify_environment.py \
  --machine "$ASTRA_MACHINE" --arc3d-root /data/tools/ARC3D
```

### GPU 渲染失败

```bash
nvidia-smi
/data/tools/blender-5.2.1-linux-x64/blender --version
/data/envs/sam3d-objects/bin/python \
  -c "import torch; print(torch.cuda.is_available(), torch.cuda.get_device_name(0))"
```

### ARC3D 显示本地修改

这是 `overlays/arc3d` 的正常工作区修改。检查 `/data/tools/ARC3D/.wanchuang_overlay.json`，不要用 `git reset --hard` 清除。

## 18. 凭据安全

- `HF_TOKEN` 只放在当前 shell、凭据管理器或未提交的本地环境文件中。
- 不要把 GitHub token 写入 remote URL、`.git/config`、脚本或 Markdown。
- 恢复完成后可撤销临时 token 并按需生成长期 read-only token。
- 仓库、脚本和归档中不包含任何 GitHub/Hugging Face token。
