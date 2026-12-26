# 发布到 GitHub 与 Hugging Face

远端私有仓库已创建为 `penn-alt/wanchuang-ground-arc3d`。当前 GitHub token 缺少 `Contents: Read and write`，因此尚未推送；Hugging Face 不再是必需条件，大数据包改由 GitHub Release 分卷发布。

## 1. 上传外部归档到 GitHub Release

先确认 `archive-bundles/` 中包含：

- `checkpoint_a_input.tar.zst`
- `checkpoint_b_input_v022_full.tar.zst`

并且 `config/external_artifacts.json` 已填入真实 SHA-256。

给 GitHub token 添加对 `penn-alt/wanchuang-ground-arc3d` 的 `Contents: Read and write` 后：

```bash
export GITHUB_TOKEN=<token>
python scripts/upload_github_release.py \
  --repo penn-alt/wanchuang-ground-arc3d \
  --tag checkpoint-data-v1 \
  --archive-dir /root/autodl-tmp/hyp/wanchuang_ground/migration_bundles
```

脚本会上传 checkpoint A 的两个分卷、checkpoint B 完整快照和分卷校验文件，并跳过已存在附件。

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
