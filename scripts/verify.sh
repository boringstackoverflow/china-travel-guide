#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$root"
python3 scripts/verify_seo.py
python3 scripts/verify_sw11.py
