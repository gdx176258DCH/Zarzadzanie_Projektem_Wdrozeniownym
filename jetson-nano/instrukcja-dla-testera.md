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
| Konto systemowe | `zgredek` (hasło dostajesz od Ani poza GitHubem — **nie** leży w tym repo) |
| Ostatni znany IP | `192.168.42.153` (może się zmienić — zawsze sprawdź `hostname -I`) |
| Kod w GitHubie | [LicznikPrzechodniow](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/tree/main/LicznikPrzechodniow) (commit z panelem i Argusem) |

**Prywatność:** nie nagrywamy ciągłego wideo z pokoju / ulicy. Zapisujemy tylko wybrane klatki JPG przy wykryciu osób (hity) oraz CSV liczb — do weryfikacji w zespole.

---

## 0. Od zera — jak włączyć wszystko (kolejność)

Zrób to w tej kolejności. Szczegóły są w §1–2 i §5–6.

1. **Kamera** — jeśli taśma nie jest włożona: wyłącz zasilanie Nano, podłącz IMX219 do **J13** (§1.2), dopiero potem zasilanie.
2. **Kabel sieciowy** — wtyczka RJ45 z Nano do routera / switcha / laptopa z udostępnianiem (ta sama sieć lokalna co laptop grupy). Nano **nie ma** wbudowanego Wi‑Fi.
3. **HDMI + klawiatura + mysz** — monitor włączony.
4. **Zasilanie** — Micro-USB 5 V / 2 A albo DC barrel. Zielona dioda przy Micro-USB = żyje.
5. **Logowanie** — na ekranie logowania użytkownik **`zgredek`**, hasło od Ani (nie z Gita). Wejdź na pulpit.
6. **Sprawdź sieć** — w terminalu na Nano: `hostname -I` → powinien być adres `192.168.…` (§2).
7. **Sprawdź kamerę** — `ls /dev/video0` (§1.3).
8. **Monitoring** — terminal 1: `./uruchom-okno-weryfikacja.sh` (§5). Obraz nie może być zielony.
9. **Panel** — terminal 2: `./uruchom-panel.sh` → przeglądarka `http://127.0.0.1:8765/` → zakładka **Zbieranie** (§6).
10. Po teście: `Q` w oknie YOLO, skopiuj folder hitów (§7).

Praca tylko przy HDMI (bez laptopa) wystarczy do punktów 1–9. SSH z laptopa (§2.3) jest opcją, nie wymogiem dnia testu.

---

## 1. Uruchomienie sprzętu

### 1.1. Przed zasilaniem

1. Karta microSD w slocie **pod modułem z radiatorem** (nie na dużej płytce nośnej).
2. Monitor HDMI włączony, klawiatura i mysz USB (do logowania, okna YOLO i panelu).
3. Kabel Ethernet w gnieździe RJ45 Nano (zalecane) — drugi koniec w routerze / switchu / sieci grupy.
4. Zasilanie: Micro-USB 5 V / 2 A albo DC barrel — podłącz **na końcu**.

### 1.2. Kamera IMX219

**Wyłącz zasilanie** przed podłączaniem taśmy.

- Złącze **J13 (CAM0)**.
- Srebrne styki taśmy w stronę radiatora, niebieska strona taśmy na zewnątrz.
- Dociśnij zatrzask.

Potem dopiero włącz zasilanie.

### 1.3. Logowanie na pulpit

1. Poczekaj na ekran logowania / pulpit. Zielona dioda przy Micro-USB = urządzenie żyje.
2. Zaloguj się:
   - **użytkownik:** `zgredek`
   - **hasło:** przekazuje Ania w zespole (SMS / ustnie / hasło zespołu). **Nie ma go w GitHubie** i nie wpisuj go do commitów ani do issues.
3. Otwórz terminal (Ctrl+Alt+T albo ikona Terminal).

### 1.4. Sprawdzenie kamery po starcie

```bash
ls /dev/video*
dmesg | grep -i imx219 | tail -5
```

Oczekiwane: `/dev/video0` oraz `imx219 … bound` (magistrala 8). Błąd I2C na magistrali 7 przy pustym J14 jest normalny przy jednej kamerze.

---

## 2. Sieć (kabel) i SSH

### 2.1. Połączenie po kablu Ethernet

Nano Developer Kit **nie ma** wbudowanego Wi‑Fi. Do testów w grupie używaj **kabla**:

1. Włóż kabel RJ45 do gniazda Ethernet na płycie Nano.
2. Drugi koniec:
   - do **routera / switcha** sieci, w której jest laptop grupy, **albo**
   - do laptopa z udostępnianiem połączenia / mostkiem (gdy nie ma routera).
3. Na pulpicie Nano otwórz terminal i poczekaj kilka sekund na adres:

```bash
hostname -I
ip -br addr show
```

4. Szukaj adresu zaczynającego się od `192.168.…` (albo innego prywatnego z Waszej sieci).  
   **Pomiń** `172.17.…` — to Docker, nie sieć do SSH.
5. Gdy kabel jest OK, a adresu nadal nie ma:

```bash
nmcli device status
# eth0 powinien być "connected" albo "connecting"
sudo nmcli device connect eth0
hostname -I
```

6. Opcjonalnie (Wi‑Fi przez dongle USB): tylko gdy dongle jest włożony i widać `wlan0` — wtedy `nmcli device wifi list` i połączenie z SSID. To **zapas**, nie domyślna droga.

### 2.2. Czy laptop „widzi” Nano

Laptop i Nano muszą być w **tej samej sieci lokalnej**. Na laptopie:

```bash
ping ADRES_IP_Z_NANO
```

### 2.3. SSH z laptopa (opcjonalnie)

```bash
ssh zgredek@ADRES_IP
# albo z kluczem zespołu (jeśli masz klucz na laptopie):
ssh -i ~/.ssh/id_ed25519_jetson zgredek@ADRES_IP
```

Hasło przy pierwszym SSH bez klucza = to samo hasło konta `zgredek` (od Ani).

Tunel do panelu z Maca (gdy panel działa na Nano, a przeglądarkę otwierasz na Macu):

```bash
ssh -L 8765:127.0.0.1:8765 -i ~/.ssh/id_ed25519_jetson zgredek@ADRES_IP
```

Potem w przeglądarce na Macu: `http://127.0.0.1:8765/`.

Bez tunelu: panel otwierasz **na samym Nano** w przeglądarce pod tym samym adresem.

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
| `./uruchom-galeria-z-filmu.sh SCIEZKA_FILMU [katalog] [szer.] [yolo\|hog] [--panel]` | **Z nagrania** (Calle, market, …) robi ten sam katalog hitów co stream; potem panel |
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

### 4.1. Galeria z nagrania (jak ze streamu)

Gdy macie plik (Calle, supermarket, inne nagranie zespołu) i chcecie tę samą galerię co po monitoringu z kamery:

```bash
cd ~/paczka/LicznikPrzechodniow   # albo lokalnie: katalog LicznikPrzechodniow z Gita
./uruchom-galeria-z-filmu.sh /sciezka/do/nagrania.mp4
# albo od razu z panelem:
./uruchom-galeria-z-filmu.sh /sciezka/do/nagrania.mp4 wyniki/galeria-market 640 yolo --panel
```

Powstaje katalog z `hit_*.jpg` i `hits-index.csv` — otwierasz go `./uruchom-panel.sh …` (tryb **Przegląd**). Surowego filmu nie commitnij; hity też zostają lokalnie w `wyniki/`.

### 4.2. Wspólny deck z wielu galerii

Gdy każdy film ma własny folder (`wyniki/galeria-…`, `wyniki/weryfikacja-okno`, …), zbierz je w jeden panel:

```bash
cd ~/paczka/LicznikPrzechodniow
./uruchom-deck.sh
# albo tylko złożenie bez panelu:
./uruchom-deck.sh --bez-panelu
./uruchom-panel.sh wyniki/deck
```

Skrypt skanuje `wyniki/*/hits-index.csv`, kopiuje hity do `wyniki/deck/` (nazwy z prefiksem galerii) i otwiera ten sam panel. Na kartach widać pole **galeria**.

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

Najpierw pełny start z **§0** (kabel, logowanie `zgredek`, sieć, kamera). Potem:

1. Na Nano: `hostname -I` ma sensowny adres; `ls /dev/video0` OK.
2. Terminal 1: `cd ~/paczka/LicznikPrzechodniow` i `./uruchom-okno-weryfikacja.sh` — obraz **nie jest zielony**.
3. Terminal 2: `./uruchom-panel.sh` → przeglądarka → zakładka **Zbieranie**.
4. Przepuść kilka osób / scen; oceń 5–10 hitów w panelu (notatki: pies, śnieg, zasłonięcie…).
5. Stop monitoringu (`Q`).
6. Skopiuj folder hitów + ewentualnie `wyniki/okno-….csv`.
7. Na zajęciach: panel w trybie **Przegląd** + wspólna rozmowa o FP/FN.

Równolegle (osobny wątek SCRUM-12): oznaczanie ≥50 klatek z filmu **Calle preciados** — to oficjalny zbiór porównania HOG vs YOLO; hity z kamery są diagnostyką, nie zastępują oznaczeń z protokołu.

---

## 8. Czego nie robić

- Nie formatuj karty na Macu („Inicjowanie dysku”).
- Nie licz na wbudowane Wi‑Fi Nano — domyślnie **Ethernet po kablu** (ew. dongle Wi‑Fi albo hotspot).
- Nie używaj `--backend any` do oceny koloru CSI (zielony Bayer).
- Nie zabijaj monitoringu `kill -9` bez potrzeby — Argus często wymaga potem `sudo systemctl restart nvargus-daemon`.
- Nie traktuj jednego biegu ze śniegiem / psami jako pomiaru odbioru — oznacz jako poza warunkami.

---

## 9. Gdy coś nie działa

| Objaw | Co sprawdzić |
| --- | --- |
| Czarny ekran HDMI | zasilanie, karta w module, kabel |
| Brak adresu IP / brak SSH | kabel RJ45, `nmcli device status`, `hostname -I` (nie `172.17`), ta sama sieć, `ping` z laptopa |
| Nie znam hasła | poproś Anię — hasła nie ma w GitHubie |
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

Kontakt w zespole: Ania (sprzęt, hasło konta `zgredek`, ten dokument).
