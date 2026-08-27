#!/bin/zsh
# 一键接入：symlink launchers 到 ~/.local/bin
set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"
mkdir -p ~/.local/bin
for launcher in "$ROOT"/projects/*/pi-*; do
  name=$(basename "$launcher")
  ln -sf "$launcher" ~/.local/bin/"$name"
  echo "✓ ~/.local/bin/$name -> $launcher"
done
if [[ ! -f "$ROOT/../.env" ]]; then
  cp "$ROOT/.env.example" "$ROOT/../.env"
  echo "→ 已创建 $ROOT/../.env（凭据放仓库外一层，不进 git），请填写凭据"
fi
