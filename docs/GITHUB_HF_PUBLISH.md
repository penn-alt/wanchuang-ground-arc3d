# 发布到 GitHub 与 Hugging Face

代码、tag 和 Git LFS 已推送到私有 GitHub 仓库 `penn-alt/wanchuang-ground-arc3d`。两个大数据包上传到私有 Hugging Face Dataset `hypGoCqr/wanchuang-ground-artifacts`；GitHub Release 分卷方案保留为可选备份。

## 1. 上传外部归档到 Hugging Face（主方案）

先确认 `archive-bundles/` 中包含：

- `checkpoint_a_input.tar.zst`
- `checkpoint_b_input_v022_full.tar.zst`

并且 `config/external_artifacts.json` 已填入真实 SHA-256。

完成 `hf auth login` 或设置 `HF_TOKEN` 后：

```bash
export HF_TOKEN=<token>
python scripts/upload_to_hf.py \
  --repo-id hypGoCqr/wanchuang-ground-artifacts \
  --archive-dir /root/autodl-tmp/hyp/wanchuang_ground/migration_bundles \
  --archive checkpoint_a_input.tar.zst \
  --archive checkpoint_b_input_v022_full.tar.zst
```

脚本按 Hugging Face 大文件分块协议上传 checkpoint A 和 checkpoint B 完整快照。

## 2. 推送到私有 GitHub 仓库

有 `Contents: Read and write` 后可以直接用 Git 或 GitHub CLI 推送：

```bash
gh auth login
scripts/publish_github.sh wanchuang-ground-arc3d
```

脚本会创建私有仓库、配置 `origin`、推送 `main` 和所有 tags。也可以不安装 `gh`，手动执行：

```bash
git remote add origin git@github.com:<owner>/wanchuang-ground-arc3d.git
git push -u origin main
git push origin --tags
```

## 3. 发布前最终检查

```bash
python scripts/verify_migration.py --archive-dir archive-bundles
git lfs ls-files
git status --short
```

分支应干净，最新 tag 应为 `checkpoint-b-v022`。较大的外部归档必须继续留在 Hugging Face/本地介质，不应改用普通 Git 提交。
