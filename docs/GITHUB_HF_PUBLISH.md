# 发布到 GitHub 与 Hugging Face

当前机器没有 GitHub SSH/token、`gh` 或 Hugging Face 登录凭据，因此仓库已完成本地初始化和验证，但尚未创建远端。

## 1. 外部归档上传到私有 Hugging Face Dataset

先确认 `archive-bundles/` 中包含：

- `checkpoint_a_input.tar.zst`
- `checkpoint_b_input_v022_full.tar.zst`

并且 `config/external_artifacts.json` 已填入真实 SHA-256。

在有能力登录且安装 `huggingface_hub` 的环境中：

```bash
hf auth login
python scripts/upload_to_hf.py \
  --repo-id <owner>/wanchuang-ground-artifacts \
  --archive-dir archive-bundles
```

上传完成后编辑 `config/external_artifacts.json`：

- 将 `recommended_remote.repo_id` 改为真实私有数据集；
- 将 `remote_status` 改为 `uploaded`；
- 再次运行 `python scripts/verify_migration.py --archive-dir archive-bundles`。

## 2. 推送到私有 GitHub 仓库

安装并登录 GitHub CLI：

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
