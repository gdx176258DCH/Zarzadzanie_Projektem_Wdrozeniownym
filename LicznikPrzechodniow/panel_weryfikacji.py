#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Panel weryfikacji hitów i heurystyk warunków kadru (Python 3.6+, tylko stdlib + opcjonalnie cv2).

Buduje lokalny HTML i serwuje wyłącznie na 127.0.0.1 (bez wystawiania na sieć).

Deterministycznie z klatki / indeksu:
  - rozdzielczość, średnia jasność, udział wysokości największej ramki osoby w kadrze
  - porównanie z progami heurystycznymi (nie zastępuje pomiaru wysokości montażu)

Do oceny człowieka (nie da się pewnie z samego JPG bez kalibracji):
  - wysokość 2,2–2,8 m, kąt 30–45°, dokładna odległość w metrach, przesłonięcia, migotanie
"""
from __future__ import print_function

import argparse
import cgi
import csv
import json
import os
import sys
import threading
import time
from datetime import datetime
from io import BytesIO

try:
    from urllib.parse import parse_qs, unquote
except ImportError:
    from urlparse import parse_qs  # type: ignore
    from urllib import unquote  # type: ignore

try:
    from http.server import BaseHTTPRequestHandler, HTTPServer
except ImportError:
    from BaseHTTPServer import BaseHTTPRequestHandler, HTTPServer  # type: ignore

try:
    from socketserver import ThreadingMixIn
except ImportError:
    from SocketServer import ThreadingMixIn  # type: ignore


class ThreadedHTTPServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True

try:
    import cv2
    import numpy as np
    HAS_CV = True
except ImportError:
    HAS_CV = False


# Progi heurystyczne względem propozycji warunków (FOV ~77°, sylwetka w kadrze).
LIGHT_OK = (40.0, 200.0)
LIGHT_WARN = (25.0, 220.0)
BOX_H_OK = (0.12, 0.55)      # preferowany udział wysokości ramki w kadrze
BOX_H_WARN = (0.08, 0.70)    # jeszcze wykrywalne / nie za blisko
WIDTH_MIN = 320


class LiveCamera(object):
    """Jeden uchwyt kamery współdzielony przez strumień MJPEG."""

    def __init__(self, source=0, width=640):
        self.source = source
        self.width = width
        self._cap = None
        self._lock = threading.Lock()
        self._jpeg = None
        self._error = 'kamera jeszcze nie uruchomiona'
        self._stop = threading.Event()
        self._thread = None
        self._clients = 0

    def start(self):
        if not HAS_CV:
            self._error = 'brak OpenCV'
            return False
        with self._lock:
            if self._thread and self._thread.is_alive():
                return True
            self._stop.clear()
            self._thread = threading.Thread(target=self._loop, name='live-cam')
            self._thread.daemon = True
            self._thread.start()
            return True

    def _open(self):
        src = int(self.source) if str(self.source).isdigit() else self.source
        # Tylko V4L2 na numerze kamery — CAP_ANY na Jetsonie często wisi na GStreamerze.
        backends = []
        if str(self.source).isdigit():
            backends.append(cv2.CAP_V4L2)
        backends.append(cv2.CAP_ANY)
        for backend in backends:
            try:
                if str(self.source).isdigit():
                    cap = cv2.VideoCapture(int(src), backend)
                else:
                    cap = cv2.VideoCapture(src)
            except Exception:
                continue
            if cap is None or not cap.isOpened():
                if cap is not None:
                    cap.release()
                continue
            try:
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            except Exception:
                pass
            ok, _ = cap.read()
            if ok:
                return cap
            cap.release()
        return None

    def _loop(self):
        while not self._stop.is_set():
            need_open = False
            with self._lock:
                if self._cap is None or not self._cap.isOpened():
                    need_open = True
            if need_open:
                cap = self._open()
                with self._lock:
                    if self._cap is not None:
                        try:
                            self._cap.release()
                        except Exception:
                            pass
                    self._cap = cap
                    if self._cap is None:
                        self._error = 'nie można otworzyć kamery (zajęta przez monitoring albo brak /dev/video0)'
                        self._jpeg = None
                if cap is None:
                    time.sleep(1.0)
                    continue
            with self._lock:
                cap = self._cap
            if cap is None:
                time.sleep(0.5)
                continue
            ok, frame = cap.read()
            if not ok or frame is None:
                with self._lock:
                    self._error = 'utracono klatkę z kamery'
                    if self._cap is not None:
                        try:
                            self._cap.release()
                        except Exception:
                            pass
                        self._cap = None
                time.sleep(0.5)
                continue
            h, w = frame.shape[:2]
            if self.width and w > self.width:
                nh = int(round(h * (float(self.width) / float(w))))
                frame = cv2.resize(frame, (int(self.width), nh))
            cv2.rectangle(frame, (0, 0), (frame.shape[1], 36), (20, 20, 20), -1)
            cv2.putText(frame, 'PODGLAD NA ZYWO (panel)', (8, 24),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
            ok_j, buf = cv2.imencode('.jpg', frame, [int(cv2.IMWRITE_JPEG_QUALITY), 75])
            if ok_j:
                with self._lock:
                    self._jpeg = buf.tobytes()
                    self._error = None
            time.sleep(0.05)

    def get_jpeg(self):
        with self._lock:
            return self._jpeg, self._error

    def stop(self):
        self._stop.set()
        with self._lock:
            if self._cap is not None:
                self._cap.release()
                self._cap = None


LIVE = None


def read_hits(index_path):
    rows = []
    if not os.path.isfile(index_path):
        return rows
    # utf-8-sig: Excel/CSV z BOM (main.py zapisuje utf-8-sig)
    with open(index_path, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    return rows


def read_notes(notes_path):
    notes = {}
    if not os.path.isfile(notes_path):
        return notes
    with open(notes_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            notes[row.get('plik_obrazu', '')] = row
    return notes


def float_or(value, default=None):
    try:
        if value is None or value == '':
            return default
        return float(value)
    except (TypeError, ValueError):
        return default


def analyze_image(path):
    """Metryki deterministyczne z pliku obrazu."""
    out = {
        'ok': False,
        'path': path,
        'width': None,
        'height': None,
        'jasnosc_srednia': None,
        'error': None,
    }
    if not HAS_CV:
        out['error'] = 'brak OpenCV'
        return out
    if not os.path.isfile(path):
        out['error'] = 'brak pliku'
        return out
    img = cv2.imread(path)
    if img is None:
        out['error'] = 'nie odczytano obrazu'
        return out
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    out['ok'] = True
    out['width'] = int(img.shape[1])
    out['height'] = int(img.shape[0])
    out['jasnosc_srednia'] = round(float(np.mean(gray)), 1)
    out['p5'] = round(float(np.percentile(gray, 5)), 1)
    out['p95'] = round(float(np.percentile(gray, 95)), 1)
    return out


def verdict_light(mean_v):
    if mean_v is None:
        return 'brak_danych', 'Brak średniej jasności'
    if LIGHT_OK[0] <= mean_v <= LIGHT_OK[1]:
        return 'ok', 'Jasność w preferowanym zakresie ({0}–{1})'.format(*LIGHT_OK)
    if LIGHT_WARN[0] <= mean_v <= LIGHT_WARN[1]:
        return 'uwaga', 'Jasność na granicy; sprawdź cienie / prześwietlenie'
    return 'poza', 'Jasność poza zakresem ostrzegawczym — scena może być za ciemna lub za jasna'


def verdict_box(frac):
    if frac is None:
        return 'brak_danych', 'Brak udziału wysokości ramki (stary hit albo brak detekcji)'
    if BOX_H_OK[0] <= frac <= BOX_H_OK[1]:
        return 'ok', 'Wielkość sylwetki w kadrze wygląda na zakres roboczy (heurystyka odległości)'
    if BOX_H_WARN[0] <= frac <= BOX_H_WARN[1]:
        return 'uwaga', 'Sylwetka raczej za mała lub za duża — sprawdź odległość 2–6 m'
    if frac < BOX_H_WARN[0]:
        return 'poza', 'Sylwetka bardzo mała — możliwa odległość poza odbiorem'
    return 'poza', 'Sylwetka dominuje kadr — możliwa zbyt mała odległość'


def conditions_rows(hit, image_metrics):
    """Tabela warunków: status + źródło (deterministyczne vs człowiek)."""
    brightness = float_or(hit.get('jasnosc_srednia'))
    if brightness is None and image_metrics.get('jasnosc_srednia') is not None:
        brightness = image_metrics['jasnosc_srednia']
    box_frac = float_or(hit.get('max_box_h_frac'))
    width = float_or(hit.get('width')) or image_metrics.get('width')
    height = float_or(hit.get('height')) or image_metrics.get('height')

    light_st, light_msg = verdict_light(brightness)
    box_st, box_msg = verdict_box(box_frac)

    res_st = 'ok'
    res_msg = 'Rozdzielczość {0}×{1}'.format(int(width or 0), int(height or 0))
    if not width or width < WIDTH_MIN:
        res_st = 'uwaga'
        res_msg = 'Niska szerokość kadru — rozważ większe --width'

    rows = [
        {'regula': 'Liczba kamer = 1', 'wartosc': 'założenie konfiguracji', 'status': 'info',
         'zrodlo': 'konfiguracja', 'komentarz': 'Panel nie zlicza urządzeń; potwierdź jedno źródło --source'},
        {'regula': 'Rozdzielczość przetwarzania', 'wartosc': res_msg, 'status': res_st,
         'zrodlo': 'deterministyczne', 'komentarz': 'Z indeksu / obrazu'},
        {'regula': 'Światło (jasność średnia)', 'wartosc': '{0}'.format(brightness), 'status': light_st,
         'zrodlo': 'deterministyczne', 'komentarz': light_msg},
        {'regula': 'Odległość (proxy: max wysokość ramki / wysokość kadru)',
         'wartosc': '{0}'.format(box_frac), 'status': box_st,
         'zrodlo': 'heurystyka', 'komentarz': box_msg + ' — nie jest metrami'},
        {'regula': 'Wysokość mocowania 2,2–2,8 m', 'wartosc': '—', 'status': 'czlowiek',
         'zrodlo': 'ocena człowieka', 'komentarz': 'Bez kalibracji / dalmierza nie da się wyznaczyć z JPG'},
        {'regula': 'Kąt 30–45°', 'wartosc': '—', 'status': 'czlowiek',
         'zrodlo': 'ocena człowieka', 'komentarz': 'Wymaga pomiaru kąta lub poziomu'},
        {'regula': 'Orientacja / sylwetki od pasa', 'wartosc': '—', 'status': 'czlowiek',
         'zrodlo': 'ocena człowieka', 'komentarz': 'Oceń na podglądzie hitów'},
        {'regula': 'IMX219 CSI / Jetson Nano', 'wartosc': 'założenie sprzętu zespołu', 'status': 'info',
         'zrodlo': 'konfiguracja', 'komentarz': 'Sprawdź ls /dev/video0 na urządzeniu'},
    ]
    return rows


def html_escape(text):
    return (str(text)
            .replace('&', '&amp;')
            .replace('<', '&lt;')
            .replace('>', '&gt;')
            .replace('"', '&quot;'))


def build_html(hits_dir, hits, notes, selected_name, show_live=False):
    selected = None
    for row in hits:
        if row.get('plik_obrazu') == selected_name:
            selected = row
            break
    if selected is None and hits:
        selected = hits[-1]
        selected_name = selected.get('plik_obrazu', '')

    image_metrics = {}
    cond = []
    if selected:
        img_path = os.path.join(hits_dir, selected.get('plik_obrazu', ''))
        image_metrics = analyze_image(img_path)
        cond = conditions_rows(selected, image_metrics)

    cards = []
    for row in reversed(hits):
        name = row.get('plik_obrazu', '')
        note = notes.get(name, {})
        ocena = note.get('ocena_ludzka', '')
        klass = 'card'
        if selected and name == selected.get('plik_obrazu'):
            klass += ' selected'
        if ocena == 'zgodna':
            klass += ' ok'
        elif ocena in ('za_duzo', 'za_malo', 'niejasne'):
            klass += ' bad'
        live_q = '&live=1' if show_live else ''
        # Nowe hity: ..._ids20-21.jpg — tymczasowe ID z ramki (nie mylić z sumą).
        ids_label = ''
        if '_ids' in name and name.endswith('.jpg'):
            ids_label = name.rsplit('_ids', 1)[-1][:-4]
        ids_line = (
            'widoczne ID: <b>{0}</b><br/>'.format(html_escape(ids_label))
            if ids_label else ''
        )
        gal = (row.get('galeria') or '').strip()
        gal_line = (
            'galeria: <b>{0}</b><br/>'.format(html_escape(gal))
            if gal else ''
        )
        cards.append(
            '<a class="{klass}" href="/?hit={name}{live_q}">'
            '<img src="/img/{name}" alt="{name}"/>'
            '<div class="meta">{gal_line}<b>w kadrze: {wk}</b> · potwierdzona suma: {suma}<br/>'
            '{ids_line}'
            '<span class="muted">{date}</span><br/>ocena: {ocena}</div></a>'.format(
                klass=klass,
                name=html_escape(name),
                live_q=live_q,
                gal_line=gal_line,
                wk=html_escape(row.get('w_kadrze', '')),
                suma=html_escape(row.get('suma_id', '')),
                ids_line=ids_line,
                date=html_escape(row.get('date', '')[:19]),
                ocena=html_escape(ocena or 'brak'),
            )
        )

    cond_html = []
    for c in cond:
        cond_html.append(
            '<tr class="st-{st}"><td>{reg}</td><td>{val}</td><td>{st}</td><td>{src}</td><td>{kom}</td></tr>'.format(
                st=html_escape(c['status']),
                reg=html_escape(c['regula']),
                val=html_escape(c['wartosc']),
                src=html_escape(c['zrodlo']),
                kom=html_escape(c['komentarz']),
            )
        )

    form = ''
    if selected:
        form = '''
        <form method="POST" action="/ocena" class="form">
          <input type="hidden" name="plik" value="{plik}"/>
          <label>Ocena naoczna liczby vs obraz
            <select name="ocena">
              <option value="zgodna">zgodna</option>
              <option value="za_duzo">za dużo w raporcie</option>
              <option value="za_malo">za mało w raporcie</option>
              <option value="niejasne">niejasne</option>
            </select>
          </label>
          <label>Notatka <input name="notatka" type="text" maxlength="200" placeholder="np. pies, śnieg, zasłonięcie"/></label>
          <button type="submit">Zapisz ocenę</button>
        </form>
        <p class="report">Raport: <b>w kadrze = {wk}</b>, suma ID = {suma}, detektor = {det}{gal_part}</p>
        <img class="hero" src="/img/{plik}" alt="wybrany hit"/>
        '''.format(
            plik=html_escape(selected.get('plik_obrazu', '')),
            wk=html_escape(selected.get('w_kadrze', '')),
            suma=html_escape(selected.get('suma_id', '')),
            det=html_escape(selected.get('detector', '')),
            gal_part=(
                ', galeria = {0}'.format(html_escape(selected.get('galeria', '')))
                if (selected.get('galeria') or '').strip() else ''
            ),
        )

    hit_q = html_escape(selected_name) if selected_name else ''
    if show_live:
        mode_title = 'Zbieranie — podgląd + galeria'
        mode_hint = (
            'Podgląd z monitoringu (wymaga działającego <code>./uruchom-okno-weryfikacja.sh</code>). '
            'Nowe hity odświeżą galerię automatycznie.'
        )
        tab_review = 'tab'
        tab_live = 'tab on'
        live_block = '''
<section class="live">
  <h2>Podgląd na żywo</h2>
  <img id="live" class="live-img" src="/preview.jpg?t=0" alt="podglad na zywo"/>
  <p class="muted" id="live-status">Odświeżanie co ~0,5 s · przy braku obrazu sprawdź monitoring</p>
  <script>
  (function(){{
    var img = document.getElementById('live');
    var n = 0;
    var knownHits = {n};
    setInterval(function(){{ n += 1; img.src = '/preview.jpg?t=' + n; }}, 500);
    setInterval(function(){{
      var req = new XMLHttpRequest();
      req.open('GET', '/api/hits', true);
      req.onload = function(){{
        if (req.status !== 200) return;
        try {{
          var data = JSON.parse(req.responseText);
          if (typeof data.count === 'number' && data.count !== knownHits) {{
            var hit = {hit_js};
            window.location.href = '/?live=1' + (hit ? ('&hit=' + encodeURIComponent(hit)) : '');
          }}
        }} catch (e) {{}}
      }};
      req.send();
    }}, 2500);
  }})();
  </script>
</section>
'''.format(n=len(hits), hit_js=json.dumps(selected_name or ''))
    else:
        mode_title = 'Przegląd zebranych klatek'
        mode_hint = (
            'Tryb zajęć / grupy: kliknij miniaturę, oceń, zobacz warunki. '
            'Folder hitów możesz skopiować na laptopa i otworzyć ten sam panel bez Nano.'
        )
        tab_review = 'tab on'
        tab_live = 'tab'
        live_block = ''

    review_href = '/?hit={0}'.format(hit_q) if hit_q else '/'
    live_href = '/?live=1&hit={0}'.format(hit_q) if hit_q else '/?live=1'

    return '''<!DOCTYPE html>
<html lang="pl">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Panel weryfikacji licznika</title>
<style>
body{{font-family:system-ui,sans-serif;margin:0;background:#111;color:#eee}}
header{{padding:1rem 1.25rem;background:#1a1a1a;border-bottom:1px solid #333}}
header a{{color:#8cf;text-decoration:none}}
.tabs{{display:flex;gap:.5rem;margin:.75rem 0 .35rem;flex-wrap:wrap}}
.tab{{display:inline-block;padding:.45rem .9rem;border-radius:999px;border:1px solid #444;background:#222;color:#ccc}}
.tab.on{{background:#2a5a8c;border-color:#4a8;color:#fff;font-weight:600}}
main{{display:grid;grid-template-columns:1.15fr 0.85fr;gap:1rem;padding:1rem;align-items:start}}
@media(max-width:900px){{main{{grid-template-columns:1fr}}}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:.75rem}}
.card{{display:block;background:#1e1e1e;border:2px solid #333;border-radius:8px;overflow:hidden;color:inherit;text-decoration:none}}
.card.selected{{border-color:#6af}}
.card.ok{{border-color:#2a7}}
.card.bad{{border-color:#a42}}
.card img{{width:100%;height:140px;object-fit:cover;display:block;background:#000}}
.meta{{padding:.45rem .55rem;font-size:.85rem;line-height:1.35}}
.muted{{color:#999}}
.hero{{max-width:100%;border-radius:8px;border:1px solid #444;margin-top:.5rem}}
.live{{padding:0.75rem 1.25rem 1rem;border-bottom:1px solid #333;background:#151515}}
.live-img{{max-width:min(720px,100%);width:100%;border-radius:8px;border:1px solid #444;background:#000;min-height:160px}}
table{{width:100%;border-collapse:collapse;font-size:.85rem}}
th,td{{border:1px solid #333;padding:.35rem .45rem;vertical-align:top}}
th{{background:#222}}
.st-ok td:nth-child(3){{color:#5d5}}
.st-uwaga td:nth-child(3){{color:#dd5}}
.st-poza td:nth-child(3){{color:#f66}}
.st-czlowiek td:nth-child(3),.st-info td:nth-child(3),.st-brak_danych td:nth-child(3){{color:#9af}}
.form label{{display:block;margin:.4rem 0}}
.form input,.form select,button{{font:inherit;padding:.35rem .5rem}}
button{{cursor:pointer;background:#2a6;border:0;border-radius:6px;color:#fff}}
.note{{font-size:.85rem;color:#bbb;margin-top:1rem}}
h2{{margin:0 0 .6rem}}
</style>
</head>
<body>
<header>
  <h1>{mode_title}</h1>
  <div class="tabs">
    <a class="{tab_review}" href="{review_href}">Przegląd (galeria)</a>
    <a class="{tab_live}" href="{live_href}">Zbieranie (na żywo + galeria)</a>
  </div>
  <p>Hitów: <b id="hit-count">{n}</b>
    · <a href="{self_href}">odśwież</a>
    · katalog: <code>{hits}</code></p>
  <p class="muted">{mode_hint}</p>
</header>
{live_block}
<main>
  <section>
    <h2>Galeria ({n})</h2>
    <div class="grid">{cards}</div>
  </section>
  <section>
    <h2>Wybrana klatka</h2>
    {form}
    <h2>Warunki kadru</h2>
    <table>
      <tr><th>Reguła</th><th>Wartość</th><th>Status</th><th>Źródło</th><th>Komentarz</th></tr>
      {cond}
    </table>
    <p class="note">Statusy <b>ok / uwaga / poza</b> z jasności i wielkości ramek (heurystyka).
    Wysokość montażu i kąt — ocena człowieka na zajęciach.</p>
  </section>
</main>
</body>
</html>
'''.format(
        hits=html_escape(hits_dir),
        n=len(hits),
        mode_title=mode_title,
        mode_hint=mode_hint,
        tab_review=tab_review,
        tab_live=tab_live,
        review_href=review_href,
        live_href=live_href,
        self_href=live_href if show_live else review_href,
        live_block=live_block,
        cards='\n'.join(cards) if cards else (
            '<p class="muted">Brak zapisanych hitów w tym katalogu. '
            'W trybie <b>Zbieranie</b> uruchom <code>./uruchom-okno-weryfikacja.sh</code> — '
            'hity pojawią się tutaj.</p>'
        ),
        form=form or '<p class="muted">Wybierz hit z galerii po lewej.</p>',
        cond='\n'.join(cond_html) if cond_html else '<tr><td colspan="5">Brak danych — wybierz hit.</td></tr>',
    )


class Handler(BaseHTTPRequestHandler):
    hits_dir = '.'
    show_live = False
    index_name = 'hits-index.csv'
    notes_name = 'oceny-ludzkie.csv'

    def log_message(self, fmt, *args):
        sys.stderr.write("[%s] %s\n" % (self.log_date_time_string(), fmt % args))

    def _hits(self):
        return read_hits(os.path.join(self.hits_dir, self.index_name))

    def _notes(self):
        return read_notes(os.path.join(self.hits_dir, self.notes_name))

    def _send_jpeg_bytes(self, data):
        self.send_response(200)
        self.send_header('Content-Type', 'image/jpeg')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _live_jpeg(self):
        global LIVE
        if LIVE is None:
            return None, 'podglad wylaczony'
        LIVE.start()
        # poczekaj chwilę na pierwszą klatkę
        for _ in range(40):
            jpeg, err = LIVE.get_jpeg()
            if jpeg:
                return jpeg, None
            time.sleep(0.05)
        return None, err or 'brak klatki'

    def do_GET(self):
        path_only = self.path.split('?', 1)[0]

        if path_only in ('/preview.jpg', '/live.jpg'):
            # Najpierw podgląd z monitoringu (współdzielony plik), potem bezpośrednia kamera.
            preview = os.path.join(self.hits_dir, 'live-preview.jpg')
            if os.path.isfile(preview) and os.path.getsize(preview) > 0:
                # pomiń bardzo stary podgląd (>5 s) — wtedy spróbuj kamerę
                age = time.time() - os.path.getmtime(preview)
                if age <= 5.0:
                    with open(preview, 'rb') as f:
                        self._send_jpeg_bytes(f.read())
                    return
            jpeg, err = self._live_jpeg()
            if jpeg:
                self._send_jpeg_bytes(jpeg)
                return
            if os.path.isfile(preview):
                with open(preview, 'rb') as f:
                    self._send_jpeg_bytes(f.read())
                return
            self.send_error(503, err or 'brak podgladu — uruchom monitoring okna')
            return

        if path_only == '/api/hits':
            hits = self._hits()
            latest = hits[-1].get('plik_obrazu', '') if hits else ''
            body = json.dumps({'count': len(hits), 'latest': latest}).encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Cache-Control', 'no-store')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if self.path.startswith('/img/'):
            name = unquote(self.path[len('/img/'):].split('?')[0])
            name = os.path.basename(name)
            path = os.path.join(self.hits_dir, name)
            if not os.path.isfile(path):
                self.send_error(404)
                return
            with open(path, 'rb') as f:
                data = f.read()
            self._send_jpeg_bytes(data)
            return

        qs = {}
        if '?' in self.path:
            qs = parse_qs(self.path.split('?', 1)[1])
        hit = (qs.get('hit') or [''])[0]
        show_live = (qs.get('live') or [''])[0] == '1' or getattr(self, 'show_live', False)
        body = build_html(
            self.hits_dir, self._hits(), self._notes(), hit, show_live=show_live
        ).encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path.split('?')[0] != '/ocena':
            self.send_error(404)
            return
        length = int(self.headers.get('Content-Length', '0'))
        raw = self.rfile.read(length)
        # application/x-www-form-urlencoded
        try:
            ctype = self.headers.get('Content-Type', '')
            if 'multipart/form-data' in ctype:
                environ = {
                    'REQUEST_METHOD': 'POST',
                    'CONTENT_TYPE': ctype,
                    'CONTENT_LENGTH': str(length),
                }
                form = cgi.FieldStorage(fp=BytesIO(raw), headers=self.headers, environ=environ)
                plik = form.getfirst('plik', '')
                ocena = form.getfirst('ocena', '')
                notatka = form.getfirst('notatka', '')
            else:
                data = parse_qs(raw.decode('utf-8'))
                plik = (data.get('plik') or [''])[0]
                ocena = (data.get('ocena') or [''])[0]
                notatka = (data.get('notatka') or [''])[0]
        except Exception as exc:
            self.send_error(400, str(exc))
            return

        plik = os.path.basename(plik)
        notes_path = os.path.join(self.hits_dir, self.notes_name)
        write_header = not os.path.isfile(notes_path) or os.path.getsize(notes_path) == 0
        with open(notes_path, 'a') as f:
            writer = csv.writer(f)
            if write_header:
                writer.writerow(['date', 'plik_obrazu', 'ocena_ludzka', 'notatka'])
            writer.writerow([
                datetime.now().isoformat(), plik, ocena, notatka,
            ])
        # zachowaj tryb zbierania, jeśli oceniano z live=1 (Referer)
        live = ''
        ref = self.headers.get('Referer') or ''
        if 'live=1' in ref:
            live = '&live=1'
        self.send_response(303)
        self.send_header('Location', '/?hit=' + plik + live)
        self.end_headers()


def main():
    global LIVE
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--hits', default='wyniki/weryfikacja-okno',
                   help='Katalog z hits-index.csv i JPG')
    p.add_argument('--host', default='127.0.0.1')
    p.add_argument('--port', type=int, default=8765)
    p.add_argument('--camera', default='0', help='Źródło kamery do podglądu na żywo')
    p.add_argument('--live-width', type=int, default=640)
    p.add_argument('--live', action='store_true',
                   help='Pokaż zwinięty podgląd na żywo (domyślnie wyłączony — tryb przeglądu)')
    p.add_argument('--no-live', action='store_true', help='Alias: bez podglądu (domyślne)')
    p.add_argument('--build-only', action='store_true',
                   help='Tylko zapisz index.html, bez serwera')
    args = p.parse_args()
    hits_dir = os.path.abspath(args.hits)
    if not os.path.isdir(hits_dir):
        os.makedirs(hits_dir)

    show_live = bool(args.live) and not args.no_live
    hits = read_hits(os.path.join(hits_dir, 'hits-index.csv'))
    notes = read_notes(os.path.join(hits_dir, 'oceny-ludzkie.csv'))
    html_path = os.path.join(hits_dir, 'index.html')
    selected = hits[-1]['plik_obrazu'] if hits else ''
    with open(html_path, 'w') as f:
        f.write(build_html(hits_dir, hits, notes, selected, show_live=False))
    print('Zapisano', html_path)
    print('Hitów:', len(hits), '| OpenCV do metryk:', HAS_CV)

    if args.build_only:
        return 0

    if show_live and HAS_CV:
        LIVE = LiveCamera(source=args.camera, width=args.live_width)
        print('Podglad na zywo: zwinięty w panelu (?live=1) / plik live-preview.jpg')
    else:
        LIVE = None
        print('Tryb przeglądu: galeria hitów bez kamery na żywo')

    Handler.hits_dir = hits_dir
    Handler.show_live = show_live
    server = ThreadedHTTPServer((args.host, args.port), Handler)
    print('Panel: http://{0}:{1}/  (tylko lokalnie)'.format(args.host, args.port))
    print('Ctrl+C kończy.')
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\nStop')
    finally:
        if LIVE is not None:
            LIVE.stop()
    return 0


if __name__ == '__main__':
    sys.exit(main() or 0)
