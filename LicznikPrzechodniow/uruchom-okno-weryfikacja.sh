#!/bin/bash
# Monitoring z kamery (np. przez okno): YOLO + zapis klatek z osobami do weryfikacji.
# Użycie: ./uruchom-okno-weryfikacja.sh [katalog_zapisow] [szerokosc]
# Stop: Ctrl+C albo Q/Esc w oknie podglądu (gdy jest HDMI).
set -e
cd "$(dirname "$0")"
export PATH="$HOME/.local/bin:$PATH"
OUT="${1:-wyniki/weryfikacja-okno}"
WIDTH="${2:-640}"
mkdir -p "$OUT" wyniki
STAMP=$(date +%Y%m%d-%H%M%S)
echo "Kamera: CSI IMX219 przez Argus (sensor-id 0)"
echo "Zapis hitów: $OUT"
echo "CSV przebiegu: wyniki/okno-${STAMP}.csv"
exec python3 main.py \
  --detector yolo \
  --model models/yolov8n.onnx \
  --width "$WIDTH" \
  --backend argus \
  --no-select-zone \
  --source 0 \
  --save-hits "$OUT" \
  --save-hits-interval 3 \
  --csv "wyniki/okno-${STAMP}.csv"
