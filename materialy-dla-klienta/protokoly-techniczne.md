# Protokoły techniczne licznika osób

**Dla:** zespół i opiekun projektu  
**Od:** zespół projektowy Dominik, Daria, Ania, Arek, Mateusz  
**Wydanie:** 13 grudnia 2026  

Ten opis mówi, **jakimi drogami technicznymi** działa prototyp na Jetson Nano.  
Nie mylić z [protokołem pomiarów](protokol-pomiarow.md) (zasady oceny HOG vs YOLO na oznaczonych klatkach).

## W jednym zdaniu

Kamera CSI wchodzi przez Argus, zespół łączy się po SSH, panel ogląda się lokalnie przez HTTP, wyniki zapisujemy lokalnie (CSV i JPG). Wysyłka wyniku HTTP/API do systemu klienta jest dopiero w planie.

## Co działa dziś

| Po co | Co używamy | Prosto mówiąc |
| --- | --- | --- |
| Obraz z kamery CSI (IMX219) | **MIPI CSI-2** + **NVIDIA Argus** (GStreamer `nvarguscamerasrc`) | Taśma kamery → Nano; obraz bierzemy przez Argus, nie przez zwykłe V4L2 (V4L2 dawał zielony ekran). |
| Film z pliku (Calle, nagrania zespołu) | odczyt lokalny **OpenCV** | Plik leży na dysku; nie ma tu streamu sieciowego (np. RTSP). |
| Logowanie / praca zdalna na Nano | **SSH** | Z laptopa: `ssh zgredek@IP`. Opcjonalnie tunel do panelu. |
| Przegląd hitów w przeglądarce | **HTTP** lokalnie (`127.0.0.1:8765`) | Panel działa na samym Nano; z Maca przez tunel SSH albo bezpośrednio przy HDMI. |
| Wynik biegu i weryfikacja | pliki lokalne (**CSV**, **JPG** hitów) | Liczby i wybrane klatki zostają na urządzeniu / laptopie zespołu. Nie wysyłamy ciągłego wideo na zewnątrz. |
| Sieć YOLO | model **ONNX** + **ONNX Runtime** (na Nano z CUDA) | Wagi sieci w formacie ONNX; obliczenia lokalnie na Nano. |
| Detektor klasyczny | **HOG + SVM** (OpenCV) | Drugi wariant do porównania, bez sieci neuronowej. |

## Co jest w planie, a jeszcze nie działa jako produkt

| Po co | Plan | Status |
| --- | --- | --- |
| Wynik dla systemu odbiorcy klienta | **HTTP / API** (liczba, czas, nazwa metody) | Planowane w architekturze; dziś wynik zostaje lokalnie. |
| Przyspieszenie sieci na GPU | **TensorRT** / kwantyzacja | Cel docelowy; dziś ONNX Runtime / CUDA według środowiska Nano. |

## Czego świadomie nie używamy (na razie)

- **RTSP** / ciągły stream wideo poza Nano  
- **MQTT**, WebSocket do wyniku  
- **V4L2** jako główna droga podglądu CSI IMX219 (zły kolor)  
- Wysyłki surowego obrazu z miejsca prywatnego do chmury  

## Gdzie to jest w projekcie

- Instrukcja uruchomienia: `jetson-nano/instrukcja-dla-testera.md`  
- Kod: `LicznikPrzechodniow/` (m.in. `--backend argus`, panel HTTP, zapis hitów)  
- Architektura (HTTP wyniku jako Planned): `architektura-licznik/`  

## Różnica względem protokołu pomiarów

| Dokument | Odpowiada na pytanie |
| --- | --- |
| **Ten plik** (protokoły techniczne) | Jakimi łączami i formatami działa sprzęt i oprogramowanie? |
| [Protokół pomiarów](protokol-pomiarow.md) | Jak porównujemy HOG i YOLO (klatki, miary, tabele)? |
