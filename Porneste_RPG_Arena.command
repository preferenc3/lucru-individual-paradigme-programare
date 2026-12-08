#!/bin/zsh
# Lansator cu un singur click pentru RPG Tactical Arena (OOP + Procedural)
cd "$(dirname "$0")" || exit 1

PYTHON_BIN="$(command -v python3)"
if [ -z "$PYTHON_BIN" ]; then
  for cand in /opt/homebrew/bin/python3 /usr/local/bin/python3 /usr/bin/python3; do
    if [ -x "$cand" ]; then
      PYTHON_BIN="$cand"
      break
    fi
  done
fi

if [ -z "$PYTHON_BIN" ]; then
  echo "Eroare: python3 nu a fost găsit în sistem."
  read -r "?Apasă Enter pentru a închide..."
  exit 1
fi

clear
echo "Pornesc RPG Tactical Arena..."
"$PYTHON_BIN" server.py --open
