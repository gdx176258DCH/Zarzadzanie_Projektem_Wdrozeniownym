# Jetson Nano — instrukcja dla testera

Przewodnik: włączenie urządzenia, skrypty uruchomieniowe, monitoring z kamery, panel przeglądu hitów i przekazanie materiału do grupy.  
Stan na **12 grudnia 2026**.

## Co jest gotowe

| Element | Wartość |
| --- | --- |
| System | JetPack 4.6.1 |
| Aplikacja | `~/paczka/LicznikPrzechodniow` |
| Detektory | HOG + SVM oraz YOLO (`models/yolov8n.onnx`, onnxruntime CUDA) |
| Kamera zespołu | CSI IMX219-77 na **J13 (CAM0)** → `/dev/video0` |
| Konto | `zgredek` |
| Ostatni znany IP | `192.168.42.153` (może się zmienić — sprawdź `hostname -I`) |
| Kod w GitHubie | [LicznikPrzechodniow](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/tree/main/LicznikPrzechodniow) (commit z panelem i Argusem) |

**Prywatność:** nie nagrywamy ciągłego wideo z pokoju / ulicy. Zapisujemy tylko wybrane klatki JPG przy wykryciu osób (hity) oraz CSV liczb — do weryfikacji w zespole.

---

## 1. Uruchomienie sprzętu

1. Karta microSD w slocie **pod modułem z radiatorem** (nie na dużej płytce).
2. Monitor HDMI, klawiatura, mysz (do okna YOLO i panelu wygodnie).
3. Zasilanie: Micro-USB 5 V / 2 A albo DC barrel.
4. Poczekaj na pulpit. Zielona dioda przy Micro-USB = urządzenie żyje.
5. Kamera IMX219: **wyłącz zasilanie** przed podłączaniem taśmy. Złącze **J13**, srebrne styki w stronę radiatora, niebieska strona taśmy na zewnątrz. Dociśnij zatrzask.

Sprawdzenie kamery po starcie:

```bash
ls /dev/video*
dmesg | grep -i imx219 | tail -5
```

Oczekiwane: `/dev/video0` oraz `imx219 … bound` (magistrala 8). Błąd I2C na magistrali 7 przy pustym J14 jest normalny przy jednej kamerze.

---

## 2. Sieć i SSH

Na Nano:

```bash
hostname -I
```

Szukaj adresu `192.168.…` (nie `172.17.…` — to Docker).

Z laptopa w tej samej sieci:

```bash
ssh zgredek@ADRES_IP
# albo z kluczem zespołu:
ssh -i ~/.ssh/id_ed25519_jetson zgredek@ADRES_IP
```

Tunel do panelu z Maca (opcjonalnie):

```bash
ssh -L 8765:127.0.0.1:8765 -i ~/.ssh/id_ed25519_jetson zgredek@ADRES_IP
```

Potem w przeglądarce na Macu: `http://127.0.0.1:8765/`.

---

## 3. Skrypty w katalogu aplikacji

Wejdź zawsze tak:

```bash
cd ~/paczka/LicznikPrzechodniow
export PATH="$HOME/.local/bin:$PATH"
```

| Skrypt | Do czego |
| --- | --- |
| `./uruchom-hog.sh [film] [szerokość]` | HOG na filmie, bez okna; CSV w `wyniki/hog-….csv` |
| `./uruchom-yolo.sh [film] [szerokość]` | YOLO na filmie, bez okna; CSV w `wyniki/yolo-….csv` |
| `./uruchom-okno-weryfikacja.sh [katalog_hitów] [szerokość]` | **Monitoring z kamery CSI (Argus)** + okno YOLO + zapis hitów JPG |
| `./uruchom-panel.sh [katalog_hitów]` | **Panel w przeglądarce** — galeria, oceny, warunki kadru (domyślnie bez kamery na żywo) |

Domyślne wartości:

- film: `dane/Calle_preciados.ogv`
- szerokość: `640`
- katalog hitów: `wyniki/weryfikacja-okno`

---

## 4. Test bez kamery (film)

```bash
cd ~/paczka/LicznikPrzechodniow
export PATH="$HOME/.local/bin:$PATH"
python3 -m unittest -v
./uruchom-hog.sh dane/Calle_preciados.ogv 640
./uruchom-yolo.sh dane/Calle_preciados.ogv 640
```

- Kod wyjścia `0` = program doszedł do końca.
- YOLO wymaga `models/yolov8n.onnx` i `onnxruntime-gpu` w `~/.local` użytkownika `zgredek`.
- To **nie** jest pomiar jakości do protokołu — do odbioru potrzeba oznaczonych klatek (SCRUM-12).

---

## 5. Zbieranie materiału z kamery (monitoring)

### 5.1. Start

Na Nano z pulpitem HDMI:

```bash
cd ~/paczka/LicznikPrzechodniow
export PATH="$HOME/.local/bin:$PATH"
./uruchom-okno-weryfikacja.sh
```

Skrypt odpala YOLO z:

- `--backend argus` (CSI IMX219 — **nie** używaj V4L2/`--backend any` do podglądu koloru),
- `--source 0` (sensor-id 0 = CAM0),
- `--save-hits wyniki/weryfikacja-okno`,
- CSV przebiegu: `wyniki/okno-RRRRMMDD-HHMMSS.csv`.

### 5.2. Co widać w oknie „Licznik przechodniów — YOLO”

| Element | Znaczenie |
| --- | --- |
| Ramka **zielona** | ID **potwierdzone** — weszło do sumy przechodniów |
| Ramka **pomarańczowa** | ID tymczasowe — jeszcze nie policzone jako przechodzień |
| `SUMA PRZECHODNIOW (ID)` | liczba **potwierdzonych** śladów, nie najwyższy numer ID |
| `W kadrze` | ile ramek detekcji w tej chwili |

**Przykład:** na ekranie ID 20 i 21, suma = 18 — to normalne. Numery ID rosną przy każdym nowym śladzie; do sumy wchodzą tylko potwierdzone.

Stop: `Q` / Esc w oknie albo Ctrl+C w terminalu.

### 5.3. Co się zapisuje (hity)

Katalog: `wyniki/weryfikacja-okno/`

| Plik | Zawartość |
| --- | --- |
| `hit_….jpg` | klatka z ramkami; w nazwie m.in. `wNN` (ile w kadrze), `sumaN`, oraz `ids3-4` (tymczasowe ID widoczne na tej klatce) |
| `hits-index.csv` | indeks: data, detektor, `w_kadrze`, `suma_id`, nazwa pliku, jasność, udział wysokości ramki |
| `live-preview.jpg` | podgląd dla panelu (nadpisywany, nie do archiwum) |
| `oceny-ludzkie.csv` | oceny wpisane w panelu (powstaje po pierwszej ocenie) |

Zapis hitu: gdy w kadrze są osoby — co min. **3 s**, przy **zmianie sumy**, albo gdy **zmieni się zestaw widocznych ID**.

### 5.4. Zielony ekran / Argus zacięty

| Objaw | Co zrobić |
| --- | --- |
| Jednolity zielony / oliwkowy obraz | V4L2 zamiast Argusa — użyj `./uruchom-okno-weryfikacja.sh` (`--backend argus`) |
| `Failed to create CaptureSession` | po nagłym killu programu: `sudo systemctl restart nvargus-daemon` (pisownia: **daemon**, nie *deamon*), potem odpal monitoring ponownie |
| Obraz do góry nogami | ustaw kamerę mechanicznie albo zgłoś — da się dodać obrót w pipeline |

Szybki test „czy `/dev/video0` odpowiada” (bez oceny koloru):

```bash
python3 main.py --detector hog --width 640 --no-display --backend any --no-select-zone --source 0 --max-frames 60 --csv wyniki/kamera-probe.csv
```

---

## 6. Panel weryfikacji (przegląd w grupie)

Panel służy do **przeglądania zebranych hitów**, nie do siedzenia przy podglądzie na żywo przez całe zajęcia.

### 6.1. Start panelu

```bash
cd ~/paczka/LicznikPrzechodniow
./uruchom-panel.sh
# albo inny folder hitów:
./uruchom-panel.sh wyniki/weryfikacja-okno
```

Otwórz: `http://127.0.0.1:8765/`  
(z Maca — przez tunel SSH, patrz sekcja 2).

### 6.2. Dwa tryby (przełącznik w nagłówku)

| Zakładka | Po co |
| --- | --- |
| **Przegląd (galeria)** | zajęcia / laptop grupy — miniatury, duży obraz, ocena, warunki kadru; **bez** kamery |
| **Zbieranie (na żywo + galeria)** | przy działającym monitoringu — podgląd + galeria; nowe hity odświeżają listę |

### 6.3. Jak czytać galerię

- Karta pokazuje: **w kadrze**, **potwierdzona suma**, przy nowych hitach też **widoczne ID** (te z ramki YOLO).
- Kliknij miniaturę → duży obraz z namalowanymi ID + formularz oceny (`zgodna` / `za dużo` / `za mało` / `niejasne`) + notatka (np. „pies”, „śnieg”).
- **Warunki kadru:** jasność i wielkość sylwetki liczone z obrazu; wysokość montażu i kąt — ocena człowieka.

### 6.4. Przekazanie materiału na zajęcia (bez Nano)

1. Na Nano zbierz hity (`./uruchom-okno-weryfikacja.sh`).
2. Skopiuj **cały folder** `wyniki/weryfikacja-okno/` na laptopa grupy (pendrive / `scp`).
3. Na laptopie (z tym samym kodem z Gita):

```bash
cd LicznikPrzechodniow
./uruchom-panel.sh /sciezka/do/weryfikacja-okno
```

4. Otwórz `http://127.0.0.1:8765/` → tryb **Przegląd**.

Przed udostępnianiem poza zespołem: rozważ zamazanie rozpoznawalnych twarzy (brief / warunki prywatności).

---

## 7. Typowy dzień testu (checklista)

1. Włącz Nano + HDMI + kamera.
2. `ls /dev/video0` OK.
3. Terminal 1: `./uruchom-okno-weryfikacja.sh` — sprawdź, że obraz **nie jest zielony**.
4. Terminal 2: `./uruchom-panel.sh` → przeglądarka → zakładka **Zbieranie**.
5. Przepuść kilka osób / scen; oceń 5–10 hitów w panelu (notatki: pies, śnieg, zasłonięcie…).
6. Stop monitoringu (`Q`).
7. Skopiuj folder hitów + ewentualnie `wyniki/okno-….csv`.
8. Na zajęciach: panel w trybie **Przegląd** + wspólna rozmowa o FP/FN.

Równolegle (osobny wątek SCRUM-12): oznaczanie ≥50 klatek z filmu **Calle preciados** — to oficjalny zbiór porównania HOG vs YOLO; hity z kamery są diagnostyką, nie zastępują oznaczeń z protokołu.

---

## 8. Czego nie robić

- Nie formatuj karty na Macu („Inicjowanie dysku”).
- Nie licz na wbudowane Wi‑Fi Nano (dongle / Ethernet / hotspot).
- Nie używaj `--backend any` do oceny koloru CSI (zielony Bayer).
- Nie zabijaj monitoringu `kill -9` bez potrzeby — Argus często wymaga potem `sudo systemctl restart nvargus-daemon`.
- Nie traktuj jednego biegu ze śniegiem / psami jako pomiaru odbioru — oznacz jako poza warunkami.

---

## 9. Gdy coś nie działa

| Objaw | Co sprawdzić |
| --- | --- |
| Czarny ekran HDMI | zasilanie, karta w module, kabel |
| Brak SSH | `hostname -I`, ta sama sieć, ping |
| Brak `/dev/video*` | taśma J13, zasilanie wyłączone przy montażu, `dmesg` |
| Zielony ekran | Argus: `./uruchom-okno-weryfikacja.sh` |
| `Failed to create CaptureSession` | `sudo systemctl restart nvargus-daemon` |
| Panel bez galerii | twarde odświeżenie; sprawdź, czy w katalogu są `hit_*.jpg` i `hits-index.csv` |
| ID na ekranie, a „nie ma w galerii” | szukaj po **sumie** / miniaturze / `ids…` w nazwie; odśwież lub tryb Zbieranie |
| Panel czarny podgląd „na żywo” | monitoring musi działać i pisać `live-preview.jpg` |
| `import cv2` pada | systemowe OpenCV 4.1.1; nie mieszaj z obcym venv |
| YOLO nie startuje | `ls models/yolov8n.onnx`, `python3 -c "import onnxruntime"` |

---

## 10. Co zapisać po teście

- Komendy / skrypty, które odpaliłeś
- Kod wyjścia (dla filmów)
- Folder hitów + `hits-index.csv` (+ `oceny-ludzkie.csv` jeśli oceniano)
- CSV przebiegu `wyniki/okno-….csv` albo `hog-` / `yolo-`
- Notatka: CSI/USB, warunki (śnieg, światło), typowe błędy (psy, fałszywe ID)

Kontakt w zespole: Ania (sprzęt i ten dokument).
