#!/usr/bin/env bash
set -euo pipefail
src=$(cd "$(dirname "$0")/.." && pwd)
dest=$(realpath "${1:-$HOME/acer-air-monitor-local}")
[[ "$src" != "$dest" && -f "$dest/config.yaml" && -x "$dest/.venv/bin/python" ]]
backup="$dest.backup-$(date +%Y%m%d-%H%M%S)"
[[ ! -e "$backup" ]]
# Stop before copying SQLite and its WAL.
sudo systemctl stop acer-https
if ! sudo cp -a "$dest" "$backup"; then sudo systemctl start acer-https; exit 1; fi
rollback() {
  trap - ERR
  sudo systemctl stop acer-https || true
  sudo mv "$dest" "$dest.failed-$(date +%s)"
  sudo cp -a "$backup" "$dest"
  sudo systemctl start acer-https
  echo "Upgrade failed; previous installation restored. Backup: $backup" >&2
  exit 1
}
trap rollback ERR
for f in core integrations firmware tests docs install .github main.py requirements.txt config.example.yaml README.md LICENSE Dockerfile .gitignore .dockerignore CHANGELOG.md; do if [[ -e "$src/$f" ]]; then cp -a "$src/$f" "$dest/"; fi; done
cd "$dest"
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest discover -s tests -v
sudo systemctl start acer-https
sleep 6
sudo systemctl is-active --quiet acer-https
trap - ERR
printf 'Backup: %s\n' "$backup"
