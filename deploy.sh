#!/usr/bin/env bash
# Publish dist/ to GitHub Pages (PRIBINKBENNY/everwake). Rebuild first:  python build.py && ./deploy.sh
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="PRIBINKBENNY/everwake"
WORK="${EVERWAKE_DEPLOY_DIR:-$HOME/.cache/everwake-site}"

if [ ! -d "$WORK/.git" ]; then
  rm -rf "$WORK"; mkdir -p "$WORK"
  if gh repo view "$REPO" >/dev/null 2>&1 && [ -n "$(gh api "repos/$REPO/commits?per_page=1" --jq '.[0].sha' 2>/dev/null || true)" ]; then
    gh repo clone "$REPO" "$WORK"
  else
    git -C "$WORK" init -q -b main
    git -C "$WORK" remote add origin "https://github.com/$REPO.git"
  fi
fi

# mirror dist/ into the checkout, keeping .git and the repository README
find "$WORK" -mindepth 1 -maxdepth 1 ! -name .git ! -name README.md -exec rm -rf {} +
cp -R "$HERE/dist/." "$WORK/"
cat > "$WORK/README.md" <<'MD'
# Everwake

The website of Everwake, the applied AI and robotics studio of Pribin K Benny in London.

https://pribinkbenny.github.io/everwake/
MD

cd "$WORK"
git add -A
if git diff --cached --quiet; then echo "nothing to publish"; exit 0; fi
git -c user.name="Pribin" -c user.email="pribinkbenny1565@gmail.com" commit -q -m "Publish Everwake site $(date +%Y-%m-%d)"
git push -q -u origin main
echo "pushed to https://github.com/$REPO"
