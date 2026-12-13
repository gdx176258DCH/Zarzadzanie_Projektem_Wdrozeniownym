#!/bin/bash
# Składa wspólny deck ze wszystkich galerii w wyniki/ i otwiera panel.
#
# Użycie:
#   ./uruchom-deck.sh
#   ./uruchom-deck.sh wyniki              # skan tego katalogu
#   ./uruchom-deck.sh wyniki wyniki/deck  # skąd → dokąd
#   ./uruchom-deck.sh --bez-panelu        # tylko złóż deck
set -e
cd "$(dirname "$0")"
export PATH="$HOME/.local/bin:$PATH"
PYTHON=python3
if [ -x .venv/bin/python ]; then
  PYTHON=.venv/bin/python
fi

START_PANEL=1
WYNIKI="wyniki"
DECK="wyniki/deck"
POS=()
for arg in "$@"; do
  case "$arg" in
    --bez-panelu|--no-panel) START_PANEL=0 ;;
    -h|--help)
      echo "Użycie: $0 [katalog_wynikow] [katalog_decku] [--bez-panelu]" >&2
      exit 0
      ;;
    *) POS+=("$arg") ;;
  esac
done
if [ ${#POS[@]} -ge 1 ]; then WYNIKI="${POS[0]}"; fi
if [ ${#POS[@]} -ge 2 ]; then DECK="${POS[1]}"; fi

"$PYTHON" zloz-deck-galerii.py --wyniki "$WYNIKI" --deck "$DECK" --clean

if [ "$START_PANEL" -eq 1 ]; then
  echo "Uruchamiam panel decku: http://127.0.0.1:8765/"
  exec "$PYTHON" panel_weryfikacji.py --hits "$DECK" --host 127.0.0.1 --port 8765
fi
