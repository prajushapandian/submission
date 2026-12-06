#!/bin/sh
# Usage:  ./run.sh [register_a.csv register_b.csv [matches.csv]]
# With no arguments it uses data/register_a.csv + data/register_b.csv and writes matches.csv here.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
command -v python3 >/dev/null 2>&1 || { echo "python3 (3.8+) is required" >&2; exit 1; }
if [ $# -eq 0 ]; then set -- "$HERE/data/register_a.csv" "$HERE/data/register_b.csv" "$HERE/matches.csv"; fi
if [ $# -ne 3 ]; then echo "usage: ./run.sh register_a.csv register_b.csv matches.csv" >&2; exit 2; fi
python3 "$HERE/src/match.py" "$1" "$2" "$3"
