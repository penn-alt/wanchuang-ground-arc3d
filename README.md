# Wanchuang Ground ARC3D

这是 `ground_17_raw_mathes15` 场景从 checkpoint A 继续迭代的便携式项目仓库。当前固定状态为 **v022**：已移除车辆，重建右侧前景建筑、右侧栏杆、正前方主楼、左侧树后长建筑、门卫室、雨棚和多视角一致性证据。

## 快速恢复

在另一台 Linux + NVIDIA GPU 电脑上，完整步骤见 [docs/RECOVERY_OTHER_MACHINE.md](docs/RECOVERY_OTHER_MACHINE.md)。核心流程是：

```bash
git clone <repo-url> wanchuang_ground_arc3d
cd wanchuang_ground_arc3d
git lfs install --local
git lfs pull

# 1. 克隆固定 ARC3D commit 并应用本地 overlay
python scripts/prepare_arc3d.py --dest /data/tools/ARC3D

# 2. 从本地介质或私有 Hugging Face 下载外部数据包
export HF_TOKEN=<private-hf-read-token>
python scripts/fetch_artifacts.py \
  --id checkpoint-a-v001 --source hf \
  --repo-id hypGoCqr/wanchuang-ground-artifacts \
  --archive-dir ./archive-bundles --dest-root ./external

# 3. 恢复项目、软链接和机器配置
python scripts/bootstrap.py \
  --external-root ./external \
  --work-root /data/wanchuang-ground \
  --arc3d-root /data/tools/ARC3D \
  --envs-root /data/envs \
  --tooling-json config/tooling.example.json

source /data/wanchuang-ground/activate.sh
python scripts/verify_environment.py --machine "$ASTRA_MACHINE" --arc3d-root /data/tools/ARC3D
```

## 仓库内容

- `project/`：截至 v022 的 Spec、Composite、脚本、日志、验证报告和源数据语义一致性证据。
- `artifacts/v022/`：最新 `.blend`、`.glb`、构建报告和相机门禁报告，使用 Git LFS。
- `visualization/left_gatehouse_iteration_v022/`：最新逐帧对比、语义掩码和多视角一致性图。
- `overlays/arc3d/`：相对上游 ARC3D 固定 commit 的本地补丁文件。
- `config/`：当前状态、外部数据清单、checkpoint A 校验和、环境文件锁定信息。
- `scripts/`：ARC3D 准备、数据拉取、项目恢复、环境和迁移验证工具。

## 外部大数据

checkpoint A 原始包、checkpoint B 完整历史快照、模型权重和环境压缩包不进入 Git。checkpoint 数据存放在私有 Hugging Face Dataset `hypGoCqr/wanchuang-ground-artifacts`，也支持离线 `tar.zst`。GitHub 仓库只保留可继续开发的代码、文字文件和经过挑选的 v022 二进制产物。

## 继续迭代

恢复后不要覆盖 v022。后续画面版本从 `v023` 开始，并保持以下约束：

- 每次 Spec 修改都写新的 `_vNNN` 文件。
- 每次构建使用新的 scene version。
- 更新 `config/current_state.json`。
- 构建后运行建筑/Composite/街道检查、相机门禁和 GLB 结构检查。
- 不提交 Hugging Face token、Codex 登录态、模型权重和本机绝对路径。

## 许可

ARC3D 使用 CC BY-NC 4.0；SAM 3、SAM 3D Objects 和输入数据另有各自许可。默认应将 GitHub 仓库和 Hugging Face Dataset 设为私有，并在公开前重新进行许可审查。
