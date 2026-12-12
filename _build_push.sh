#!/bin/bash
# usage: _build_push.sh <repo-url>   e.g. https://github.com/USER/wahy-alqalam-audio.git
set -euo pipefail
url="$1"
cd /downloads/repo
git remote remove origin 2>/dev/null || true
git remote add origin "$url"
git push -u origin HEAD:main
