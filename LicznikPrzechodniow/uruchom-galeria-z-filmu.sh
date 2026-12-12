#!/bin/bash
# Z nagrania robi katalog hitów jak ze streamingu kamery (JPG + hits-index.csv),
# żeby otworzyć tę samą galerię panelu do ocen / pomiarów.
#
# Użycie:
#   ./uruchom-galeria-z-filmu.sh SCIEZKA_FILMU
#   ./uruchom-galeria-z-filmu.sh SCIEZKA_FILMU [katalog_hitow] [szerokosc] [yolo|hog]
#   ./uruchom-galeria-z-filmu.sh SCIEZKA_FILMU wyniki/galeria-market 640 yolo --panel
#
# Potem (bez --panel):
#   ./uruchom-panel.sh katalog_hitow
#
# Film nie jest nagrywany ponownie — tylko odczyt pliku. Surowego nagrania nie commitnij.
set -e
cd "$(dirname "$0")"
export PATH="$HOME/.local/bin:$PATH"
PYTHON=python3
if [ -x .venv/bin/python ]; then
  PYTHON=.venv/bin/python
fi

if [ -z "${1:-}" ] || [ "$1" = "-h" ] || [ "$1" = "--help" ]; then
  echo "Użycie: $0 SCIEZKA_FILMU [katalog_hitow] [szerokosc] [yolo|hog] [--panel]" >&2
  exit 1
fi

FILM="$1"
shift

START_PANEL=0
POS=()
for arg in "$@"; do
  if [ "$arg" = "--panel" ]; then
    START_PANEL=1
  else
    POS+=("$arg")
  fi
done

BASE=$(basename "$FILM")
STEM=${BASE%.*}
STEM=${STEM// /_}
OUT="${POS[0]:-wyniki/galeria-${STEM}}"
WIDTH="${POS[1]:-640}"
DETECTOR="${POS[2]:-yolo}"

if [ ! -f "$FILM" ]; then
  echo "Brak pliku filmu: $FILM" >&2
  exit 1
fi

case "$WIDTH" in
  ''|*[!0-9]*)
    echo "Szerokość musi być liczbą (dostałem: $WIDTH)" >&2
    exit 1
    ;;
esac

case "$DETECTOR" in
  yolo|hog) ;;
  *)
    echo "Detektor: yolo albo hog (dostałem: $DETECTOR)" >&2
    exit 1
    ;;
esac

mkdir -p "$OUT" wyniki
STAMP=$(date +%Y%m%d-%H%M%S)
CSV="wyniki/galeria-${STEM}-${STAMP}.csv"

MODEL_ARGS=()
if [ "$DETECTOR" = "yolo" ]; then
  if [ ! -f models/yolov8n.onnx ]; then
    echo "Brak models/yolov8n.onnx — używam HOG." >&2
    DETECTOR="hog"
  elif ! "$PYTHON" -c "import onnxruntime" 2>/dev/null; then
    echo "Brak pakietu onnxruntime w tym Pythonie — używam HOG." >&2
    DETECTOR="hog"
  else
    MODEL_ARGS=(--model models/yolov8n.onnx)
  fi
fi

echo "Film:      $FILM"
echo "Detektor:  $DETECTOR"
echo "Hity:      $OUT"
echo "CSV:       $CSV"
echo "Szerokość: $WIDTH"
echo "Panel:     ./uruchom-panel.sh \"$OUT\""

"$PYTHON" main.py \
  --detector "$DETECTOR" \
  "${MODEL_ARGS[@]}" \
  --width "$WIDTH" \
  --no-display \
  --backend any \
  --no-select-zone \
  --source "$FILM" \
  --save-hits "$OUT" \
  --save-hits-interval 3 \
  --csv "$CSV"

echo
echo "Gotowe. Galeria jak ze streamu: $OUT"
echo "  hit_*.jpg + hits-index.csv"
if [ "$START_PANEL" -eq 1 ]; then
  echo "Uruchamiam panel na http://127.0.0.1:8765/"
  exec "$PYTHON" panel_weryfikacji.py --hits "$OUT" --host 127.0.0.1 --port 8765
fi
echo "Otwórz: ./uruchom-panel.sh \"$OUT\""
