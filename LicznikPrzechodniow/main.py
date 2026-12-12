"""Licznik przechodniów: HOG + SVM oraz śledzenie tymczasowych ID."""
import argparse
import csv
from dataclasses import dataclass, field
from datetime import datetime
import os
from pathlib import Path
import time

import cv2
import numpy as np

try:
    from typing import Optional
except ImportError:
    Optional = None  # type: ignore


def overlap(a, b):
    x, y = max(a[0], b[0]), max(a[1], b[1])
    r, bottom = min(a[0]+a[2], b[0]+b[2]), min(a[1]+a[3], b[1]+b[3])
    inter = max(0, r-x)*max(0, bottom-y)
    return inter / max(1, a[2]*a[3]+b[2]*b[3]-inter)


def suppress(boxes, scores, threshold=0.45):
    remaining = sorted(range(len(boxes)), key=lambda i: scores[i], reverse=True)
    selected = []
    while remaining:
        best = remaining.pop(0)
        selected.append(boxes[best])
        remaining = [i for i in remaining if overlap(boxes[best], boxes[i]) < threshold]
    return selected


@dataclass
class Track:
    box: np.ndarray
    seen: float
    streak: int = 1
    counted: bool = False
    velocity = None  # Optional[np.ndarray]
    evidence: list = field(default_factory=lambda: [1])
    zone_seen: bool = False
    zone_counted: bool = False


class Tracker:
    def __init__(self, confirmations=3, max_gap=3.0, confirm_window=8):
        self.confirmations = confirmations
        self.max_gap = max_gap
        self.confirm_window = max(confirmations, confirm_window)
        self.tracks = {}
        self.next_id = 1
        self.total = 0

    def reset(self):
        self.tracks.clear()
        self.next_id, self.total = 1, 0

    def update(self, boxes, now):
        self.tracks = {i: t for i, t in self.tracks.items() if now-t.seen <= self.max_gap}
        for track in self.tracks.values():
            track.evidence = (track.evidence + [0])[-self.confirm_window:]
        boxes = [np.asarray(b, dtype=float) for b in boxes]
        pairs = []
        for ident, track in self.tracks.items():
            dt = max(0, now-track.seen)
            predicted = track.box.copy()
            if track.velocity is not None:
                predicted[:2] += track.velocity * min(dt, 0.75)
            for j, box in enumerate(boxes):
                c1 = predicted[:2]+predicted[2:]/2
                c2 = box[:2]+box[2:]/2
                distance = np.linalg.norm(c1-c2)/max(1, predicted[3], box[3])
                ratio = box[3]/max(1, predicted[3])
                if distance <= 0.8 and 0.5 <= ratio <= 2:
                    pairs.append((distance+0.5*(1-overlap(predicted, box)), ident, j))
        used_tracks, used_boxes = set(), set()
        visible = []
        for _, ident, j in sorted(pairs):
            if ident in used_tracks or j in used_boxes:
                continue
            track = self.tracks[ident]
            dt = max(now-track.seen, 0.001)
            velocity = (boxes[j][:2]-track.box[:2])/dt
            track.velocity = velocity if track.velocity is None else 0.5*track.velocity+0.5*velocity
            track.box, track.seen = boxes[j], now
            track.streak += 1
            track.evidence[-1] = 1
            used_tracks.add(ident)
            used_boxes.add(j)
            visible.append(ident)
        for ident, track in self.tracks.items():
            if ident not in used_tracks:
                track.streak = 0
        for j, box in enumerate(boxes):
            if j not in used_boxes:
                ident = self.next_id
                self.next_id += 1
                self.tracks[ident] = Track(box, now)
                visible.append(ident)
        for ident in visible:
            track = self.tracks[ident]
            if not track.counted and sum(track.evidence) >= self.confirmations:
                self.total += 1
                track.counted = True
        return [(ident, self.tracks[ident]) for ident in visible]


class PeopleDetector:
    def __init__(self, threshold=0.0, nms=0.65, pyramid_scale=1.04):
        self.hog = cv2.HOGDescriptor()
        self.hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
        self.threshold = threshold
        self.nms = nms
        self.pyramid_scale = pyramid_scale

    def detect(self, frame):
        if frame.shape[0] < 128 or frame.shape[1] < 64:
            return []
        boxes, scores = self.hog.detectMultiScale(
            frame, self.threshold, (8, 8), (8, 8), self.pyramid_scale, 2)
        return suppress(boxes, np.asarray(scores).reshape(-1), self.nms)


def resize(frame, width):
    return cv2.resize(frame, (width, max(1, round(frame.shape[0]*width/frame.shape[1]))))


def is_inside_zone(box, zone):
    """Sprawdza, czy punkt przy stopach osoby znajduje się w strefie ROI."""
    x, y, width, height = map(float, box)
    zone_x, zone_y, zone_width, zone_height = map(int, zone)

    # Środek dolnej krawędzi ramki jest przybliżeniem położenia stóp osoby.
    person_x = x + width / 2
    person_y = y + height

    return (
        zone_x <= person_x < zone_x + zone_width
        and zone_y <= person_y < zone_y + zone_height
    )


class YoloDetector:
    def __init__(self, model, confidence=0.35, nms=0.60):
        import hashlib
        data = model.read_bytes()
        if hashlib.sha1(data).hexdigest() != '68f864475d06e2ec4037181052739f268eeac38d':
            raise ValueError('Nieoczekiwana wersja modelu YOLOv8n; sprawdź źródło w README')
        self.confidence, self.nms = confidence, nms
        self.net = None
        self._ort = None
        self._ort_input = None
        self.backend = 'opencv-dnn'
        try:
            self.net = cv2.dnn.readNetFromONNX(np.frombuffer(data, np.uint8))
        except Exception:
            # JetPack 4.6 OpenCV 4.1.1 nie ładuje YOLOv8 ONNX — onnxruntime (CUDA/CPU).
            import onnxruntime as ort
            prefer = ['CUDAExecutionProvider', 'CPUExecutionProvider']
            available = ort.get_available_providers()
            providers = [p for p in prefer if p in available] or available
            self._ort = ort.InferenceSession(str(model), providers=providers)
            self._ort_input = self._ort.get_inputs()[0].name
            self.backend = 'onnxruntime:' + ','.join(self._ort.get_providers())

    def detect(self, frame):
        h, w = frame.shape[:2]
        ratio = min(640/w, 640/h)
        rw, rh = round(w*ratio), round(h*ratio)
        left, top = (640-rw)//2, (640-rh)//2
        canvas = np.full((640,640,3),114,np.uint8)
        canvas[top:top+rh,left:left+rw] = cv2.resize(frame,(rw,rh))
        blob = cv2.dnn.blobFromImage(canvas,1/255.0,(640,640),swapRB=True)
        if self.net is not None:
            self.net.setInput(blob)
            output = self.net.forward()
        else:
            output = self._ort.run(None, {self._ort_input: blob})[0]
        if output.ndim != 3 or output.shape[1] != 84:
            raise ValueError('Nieobsługiwane wyjście YOLO: {}'.format(output.shape))
        boxes, scores = [], []
        for row in output[0].T:
            if row[4] < self.confidence or np.argmax(row[4:]) != 0:
                continue
            cx,cy,bw,bh = row[:4]
            x1 = max(0,float((cx-bw/2-left)*w/rw))
            y1 = max(0,float((cy-bh/2-top)*h/rh))
            x2 = min(w,float((cx+bw/2-left)*w/rw))
            y2 = min(h,float((cy+bh/2-top)*h/rh))
            if x2 > x1 and y2 > y1:
                boxes.append([x1,y1,x2-x1,y2-y1])
                scores.append(float(row[4]))
        return suppress(boxes,scores,self.nms)


def argus_pipeline(sensor_id=0, sensor_mode=4):
    """CSI IMX219 na Jetsonie: V4L2 daje surowy Bayer (zielony ekran). Argus oddaje BGR.

    sensor-mode=4 to 1280×720 @ 60 fps. Bez tego Argus często bierze tryb 5 (120 fps)
    i klatki wychodzą prawie czarne.
    """
    return (
        'nvarguscamerasrc sensor-id={} sensor-mode={} ! '
        'video/x-raw(memory:NVMM), format=NV12 ! '
        'nvvidconv ! video/x-raw, format=BGRx ! '
        'videoconvert ! video/x-raw, format=BGR ! '
        'appsink drop=1 max-buffers=1'
    ).format(int(sensor_id), int(sensor_mode))


def open_capture(source, backend_name):
    """Otwiera kamerę lub film. Zwraca (cap, source_do_logiki, opis)."""
    if backend_name == 'argus':
        sensor = int(source) if str(source).isdecimal() else 0
        pipeline = argus_pipeline(sensor_id=sensor)
        cap = cv2.VideoCapture(pipeline, cv2.CAP_GSTREAMER)
        return cap, sensor, 'argus sensor-id={}'.format(sensor)
    resolved = int(source) if str(source).isdecimal() else source
    if isinstance(resolved, int) and backend_name == 'dshow':
        cap = cv2.VideoCapture(resolved, cv2.CAP_DSHOW)
        return cap, resolved, 'dshow {}'.format(resolved)
    if isinstance(resolved, int):
        cap = cv2.VideoCapture(resolved, cv2.CAP_ANY)
        return cap, resolved, 'any {}'.format(resolved)
    cap = cv2.VideoCapture(resolved)
    return cap, resolved, 'file {}'.format(resolved)


def run(args):
    cap, source, source_label = open_capture(args.source, args.backend)
    detector = (YoloDetector(args.model, args.confidence, args.nms) if args.detector == 'yolo'
                else PeopleDetector(args.threshold, args.nms, args.pyramid_scale))
    tracker = Tracker(args.confirmations, args.max_gap, args.confirm_window)
    log = None
    hits_log = None
    hits_writer = None
    hits_dir = None
    last_hit_at = -1e9
    last_hit_count = None
    last_visible_ids = None
    last_preview_at = -1e9
    zone = None
    zone_total = 0
    try:
        if not cap.isOpened():
            raise RuntimeError(
                'Nie można otworzyć źródła ({}). '
                'Dla CSI IMX219 na Jetsonie użyj --backend argus.'
                .format(source_label)
            )
        print('Źródło obrazu:', source_label)
        if args.csv:
            args.csv.parent.mkdir(parents=True, exist_ok=True)
            log = args.csv.open('w', encoding='utf-8-sig', newline='')
            writer = csv.writer(log)
            writer.writerow(['date', 'frame', 'session', 'source_time_s', 'width', 'height',
                             'detections', 'unique_tracks_total', 'detect_ms', 'tracking_ms', 'processing_ms',
                             'opencv', 'threshold', 'confirmations', 'max_gap_s', 'confirm_window', 'nms', 'pyramid_scale', 'detector', 'confidence',
                             'zone_visitors_total', 'zone_x', 'zone_y', 'zone_width', 'zone_height'])
        if args.save_hits:
            hits_dir = args.save_hits
            hits_dir.mkdir(parents=True, exist_ok=True)
            index_path = hits_dir / 'hits-index.csv'
            write_header = not index_path.is_file() or index_path.stat().st_size == 0
            hits_log = index_path.open('a', encoding='utf-8-sig', newline='')
            hits_writer = csv.writer(hits_log)
            if write_header:
                hits_writer.writerow([
                    'date', 'frame', 'session', 'detector',
                    'w_kadrze', 'suma_id', 'odwiedziny_strefy', 'plik_obrazu',
                    'width', 'height', 'jasnosc_srednia', 'max_box_h_frac',
                ])
            print('Zapis weryfikacji (klatki z osobami):', hits_dir)
            print('Interwał min. między zapisami: {} s (albo przy zmianie sumy)'.format(
                args.save_hits_interval))
        print('Q/Esc: koniec; R: reset obu liczników i nowa sesja. ID są tymczasowe, nie oznaczają tożsamości.')
        print('OpenCV:', cv2.__version__)
        if args.detector == 'yolo':
            print('YOLO backend:', detector.backend)
        number, session, previous, fps = 0, 1, time.perf_counter(), 0.0
        while True:
            ok, raw = cap.read()
            if not ok:
                if isinstance(source, int):
                    raise RuntimeError('Utracono obraz z kamery')
                break
            begin = time.perf_counter()
            frame = resize(raw, args.width)

            # Strefę wybieramy raz, na pierwszej klatce, i używamy jej do końca sesji.
            if args.select_zone and zone is None:
                window_name = 'Zaznacz strefe ROI - Enter zatwierdza, C anuluje'
                selected = cv2.selectROI(
                    window_name, frame, showCrosshair=True, fromCenter=False
                )
                cv2.destroyWindow(window_name)
                zone = tuple(int(value) for value in selected)
                if zone[2] <= 0 or zone[3] <= 0:
                    raise RuntimeError('Nie wybrano strefy ROI. Uruchom program ponownie i zaznacz prostokat.')

            start = time.perf_counter()
            boxes = detector.detect(frame)
            after_detection = time.perf_counter()
            # File timestamps keep tracking independent of machine playback speed.
            media_fps = cap.get(cv2.CAP_PROP_FPS)
            timestamp = (number / media_fps if media_fps > 0 else number / 25.0) if isinstance(source, str) else after_detection
            tracks = tracker.update(boxes, timestamp)

            # Każde potwierdzone ID jest liczone najwyżej raz, jeśli choć raz
            # znalazło się w zaznaczonej strefie.
            if zone is not None:
                for _, track in tracks:
                    if is_inside_zone(track.box, zone):
                        track.zone_seen = True
                    if track.counted and track.zone_seen and not track.zone_counted:
                        zone_total += 1
                        track.zone_counted = True

            after_tracking = time.perf_counter()
            detect_ms = (after_detection-start)*1000
            tracking_ms = (after_tracking-after_detection)*1000
            processing_ms = (after_tracking-begin)*1000
            now = time.perf_counter()
            rate = 1/max(now-previous, 1e-6)
            fps = rate if not fps else 0.9*fps+0.1*rate
            previous = now
            if log:
                zone_values = list(zone) if zone is not None else ['', '', '', '']
                writer.writerow([datetime.now().astimezone().isoformat(), number, session, round(timestamp, 3) if isinstance(source, str) else '',
                                 frame.shape[1], frame.shape[0], len(boxes), tracker.total,
                                 round(detect_ms,3), round(tracking_ms,3), round(processing_ms,3),
                                 cv2.__version__, args.threshold, args.confirmations, args.max_gap, args.confirm_window, args.nms, args.pyramid_scale, args.detector, args.confidence,
                                 zone_total, *zone_values])

            if zone is not None:
                zx, zy, zw, zh = zone
                cv2.rectangle(frame, (zx, zy), (zx + zw, zy + zh), (255, 0, 0), 2)
                cv2.putText(frame, 'STREFA ZLICZANIA', (zx, max(18, zy - 8)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 0, 0), 2)

            for ident, track in tracks:
                x,y,w,h = map(int, track.box)
                color = (0,220,0) if track.counted else (0,190,255)
                cv2.rectangle(frame,(x,y),(x+w,y+h),color,2)
                cv2.putText(frame,f'ID {ident}',(max(0,x),max(18,y-6)),cv2.FONT_HERSHEY_SIMPLEX,.55,color,2)
            cv2.rectangle(frame,(0,0),(frame.shape[1],85),(25,25,25),-1)
            if zone is not None:
                counter_label = f'ODWIEDZINY STREFY: {zone_total}'
            else:
                counter_label = f'SUMA PRZECHODNIOW (ID): {tracker.total}'
            cv2.putText(frame, counter_label, (10, 25), cv2.FONT_HERSHEY_SIMPLEX, .65, (0, 255, 255), 2)
            cv2.putText(frame,f'W kadrze: {len(boxes)} | FPS: {fps:.1f}',(10,50),cv2.FONT_HERSHEY_SIMPLEX,.5,(255,255,255),1)
            cv2.putText(frame,f'AI: {detect_ms:.1f} ms | R: reset | Q: koniec',(10,73),cv2.FONT_HERSHEY_SIMPLEX,.5,(255,255,255),1)

            # Podgląd na żywo dla panelu (atomowy zapis — panel nie czyta pół-JPEG).
            if hits_dir is not None:
                now_prev = time.perf_counter()
                if now_prev - last_preview_at >= 0.4:
                    # OpenCV 4.1 na Jetsonie wymaga rozszerzenia obrazu (.jpg), nie .tmp
                    final = hits_dir / 'live-preview.jpg'
                    tmp = hits_dir / 'live-preview-writing.jpg'
                    if cv2.imwrite(str(tmp), frame):
                        os.replace(str(tmp), str(final))
                    last_preview_at = now_prev

            # Zapis klatki z osobami do weryfikacji naocznej (obraz + liczba w indeksie).
            # Uwaga: tymczasowe ID na ramce (np. 20, 21) ≠ suma potwierdzonych przechodniów.
            # Przy filmie odstęp liczymy w czasie materiału (jak przy streamie co N s obrazu),
            # nie w czasie zegara — inaczej szybki bieg offline zapisałby prawie nic.
            if hits_dir is not None and len(boxes) > 0:
                if isinstance(source, str):
                    now_hit = float(timestamp)
                else:
                    now_hit = time.perf_counter()
                count_now = zone_total if zone is not None else tracker.total
                # Zbiór ID (kolejność w trackerze nie ma znaczenia — inaczej film zapisuje prawie każdą klatkę).
                visible_ids = frozenset(ident for ident, _ in tracks)
                due = (now_hit - last_hit_at) >= args.save_hits_interval
                changed = count_now != last_hit_count
                ids_changed = visible_ids != last_visible_ids
                # Film offline: tylko odstęp czasu materiału + zmiana sumy (jak rytm streamu).
                # Zmiana zestawu ID na filmie przy HOG miga co klatkę i zalewa galerię.
                if isinstance(source, str):
                    should_save = due or changed
                else:
                    should_save = due or changed or ids_changed
                if should_save:
                    stamp = datetime.now().astimezone().strftime('%Y%m%d-%H%M%S')
                    ids_part = '-'.join(str(i) for i in sorted(visible_ids)) if visible_ids else '0'
                    name = 'hit_{:06d}_{}_w{:02d}_suma{}_ids{}.jpg'.format(
                        number, stamp, len(boxes), count_now, ids_part)
                    path = hits_dir / name
                    ok_write = cv2.imwrite(str(path), frame)
                    if ok_write:
                        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                        brightness = float(np.mean(gray))
                        max_h_frac = 0.0
                        if boxes:
                            max_h_frac = max(float(b[3]) / float(frame.shape[0]) for b in boxes)
                        hits_writer.writerow([
                            datetime.now().astimezone().isoformat(), number, session,
                            args.detector, len(boxes), tracker.total, zone_total,
                            path.name,
                            frame.shape[1], frame.shape[0],
                            round(brightness, 1), round(max_h_frac, 4),
                        ])
                        hits_log.flush()
                        last_hit_at = now_hit
                        last_hit_count = count_now
                        last_visible_ids = visible_ids
                        print('Zapis weryfikacji:', path.name,
                              '| w kadrze:', len(boxes),
                              '| widoczne ID:', ids_part,
                              '| suma potwierdzonych:', tracker.total)

            number += 1
            if not args.no_display:
                cv2.imshow(f'Licznik przechodniow - {args.detector}',frame)
                key = cv2.waitKey(1) & 0xff
                if key in (27,ord('q')):
                    break
                if key == ord('r'):
                    tracker.reset()
                    zone_total = 0
                    session += 1
            if args.max_frames and number >= args.max_frames:
                break
        print(f'Suma potwierdzonych przechodniów (ID): {tracker.total}')
        if zone is not None:
            print(f'Liczba odwiedzin wybranej strefy: {zone_total}')
    finally:
        cap.release()
        if log:
            log.close()
        if hits_log:
            hits_log.close()
        cv2.destroyAllWindows()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--detector', choices=['yolo','hog'], default='yolo')
    p.add_argument('--model', type=Path, default=Path(__file__).resolve().parent/'models'/'yolov8n.onnx')
    p.add_argument('--confidence', type=float, default=0.35)
    p.add_argument('--source',default='0',help='Numer kamery lub ścieżka filmu')
    p.add_argument('--width',type=int,default=1280,help='Szerokość przetwarzania; zachowane proporcje')
    p.add_argument('--backend',choices=['dshow','any','argus'],default='dshow',
                   help='argus = CSI IMX219 na Jetsonie (unika zielonego ekranu V4L2)')
    p.add_argument('--threshold',type=float,default=0.0,help='Próg SVM, nie prawdopodobieństwo')
    p.add_argument('--confirmations',type=int,default=3)
    p.add_argument('--max-gap',type=float,default=3.0,help='Czas zachowania niewidocznego ID w sekundach')
    p.add_argument('--confirm-window',type=int,default=8,help='Okno klatek do potwierdzenia ID')
    p.add_argument('--nms',type=float,default=0.60,help='Próg IoU usuwania duplikatów; większy zachowuje nakładające się ramki')
    p.add_argument('--pyramid-scale',type=float,default=1.04)
    p.add_argument('--csv',type=Path)
    p.add_argument('--max-frames',type=int,default=0)
    p.add_argument('--no-display',action='store_true')
    p.add_argument('--save-hits', type=Path,
                   help='Katalog: przy osobach w kadrze zapisuje JPG z ramkami oraz hits-index.csv')
    p.add_argument('--save-hits-interval', type=float, default=3.0,
                   help='Minimalny odstęp sekund między zapisami (zmiana sumy zapisuje od razu)')
    p.add_argument('--select-zone', action='store_true',
                   help='Wybór strefy ROI na pierwszej klatce')
    p.add_argument('--no-select-zone', action='store_true',
                   help='Bez wyboru ROI, także przy podglądzie')
    a=p.parse_args()
    if a.no_select_zone:
        a.select_zone = False
    elif not a.select_zone:
        a.select_zone = not a.no_display
    if a.width < 64 or a.confirmations < 1 or a.max_gap <= 0 or a.max_frames < 0 or a.confirm_window < a.confirmations or not 0 < a.nms < 1 or not 1.01 <= a.pyramid_scale <= 1.5 or not 0 < a.confidence < 1:
        p.error('Nieprawidłowy rozmiar, liczba potwierdzeń lub czas')
    if a.save_hits_interval < 0:
        p.error('--save-hits-interval nie może być ujemny')
    if a.select_zone and a.no_display:
        p.error('--select-zone wymaga okna graficznego; usuń opcję --no-display')
    run(a)


if __name__=='__main__':
    main()