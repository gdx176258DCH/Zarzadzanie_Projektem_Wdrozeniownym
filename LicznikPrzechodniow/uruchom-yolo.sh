#!/bin/bash
# HOG: ./uruchom-hog.sh  YOLO: ten skrypt (wymaga models/yolov8n.onnx + onnxruntime na JetPack 4.6)
set -e
cd "$(dirname "$0")"
FILM="${1:-dane/Calle_preciados.ogv}"
WIDTH="${2:-640}"
mkdir -p wyniki
exec python3 main.py \
  --detector yolo \
  --model models/yolov8n.onnx \
  --width "$WIDTH" \
  --no-display \
  --backend any \
  --no-select-zone \
  --source "$FILM" \
  --csv "wyniki/yolo-${WIDTH}.csv"
