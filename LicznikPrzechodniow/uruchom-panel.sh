#!/bin/bash
# Panel przeglądu zebranych hitów (galeria + oceny + warunki). Domyślnie BEZ kamery na żywo.
# Użycie:
#   ./uruchom-panel.sh                         # wyniki/weryfikacja-okno
#   ./uruchom-panel.sh /sciezka/do/hitow       # folder skopiowany na laptopa grupy
# Na Nano z HDMI: http://127.0.0.1:8765/
# Z Maca: ssh -L 8765:127.0.0.1:8765 zgredek@IP  → http://127.0.0.1:8765/
# Podgląd na żywo (opcjonalnie przy zbieraniu): dołóż --live na końcu wywołania python.
set -e
cd "$(dirname "$0")"
HITS="${1:-wyniki/weryfikacja-okno}"
exec python3 panel_weryfikacji.py --hits "$HITS" --host 127.0.0.1 --port 8765
