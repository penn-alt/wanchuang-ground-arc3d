#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 ]]; then
  echo "usage: $0 <private-github-repo-name>" >&2
  exit 2
fi
REPO_NAME=$1
ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT"

if ! command -v gh >/dev/null 2>&1; then
  echo "gh is not installed; install GitHub CLI and run 'gh auth login' first" >&2
  exit 1
fi
gh auth status >/dev/null
git lfs install --local
if ! git remote get-url origin >/dev/null 2>&1; then
  gh repo create "$REPO_NAME" --private --source=. --remote=origin
fi
git push -u origin main
git push origin --tags
