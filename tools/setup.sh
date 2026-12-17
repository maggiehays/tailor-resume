#!/usr/bin/env bash
# One-time setup. Needs Python 3.9+. Works on macOS, Linux and Windows (Git Bash / WSL).
# usage: tools/setup.sh [--install-skills]
set -e
T="$(cd "$(dirname "$0")" && pwd)"; REPO="$(dirname "$T")"
echo "-> Python environment (tools/.venv)"
python3 -m venv "$T/.venv"
PY="$T/.venv/bin/python"; [ -x "$PY" ] || PY="$T/.venv/Scripts/python"
"$PY" -m pip install -q --upgrade pip
"$PY" -m pip install -q -r "$T/requirements.txt"
echo "-> Chromium (prints the PDF)"
"$PY" -m playwright install chromium
if [ "$1" = "--install-skills" ]; then
  for d in "$REPO"/skills/*/; do
    n=$(basename "$d"); mkdir -p ~/.claude/skills/$n
    for f in "$d"*.md; do sed "s|{{TOOLS_DIR}}|$T|g; s|{{PYTHON}}|$PY|g; s|{{REPO_DIR}}|$REPO|g" "$f" > ~/.claude/skills/$n/$(basename "$f"); done
    echo "-> skill installed: ~/.claude/skills/$n"
  done
fi
echo "Done. Try: $PY $T/make_resume.py examples/jordan-ames/applications/openai-pm-chatgpt-business-growth/v3/resume.md"
