# Raport stanu projektu — licznik osób (zajęcia 13 grudnia 2026)

**Przedmiot:** zarządzanie projektem wdrożeniowym  
**Zespół:** Dominik, Daria, Ania, Arek, Mateusz  
**Dla:** mgr inż. Szymon Guzik  
**Data wydania:** 12 grudnia 2026  

## 1. Zakres przyjęty w semestrze

Zlecenie przyjęte 25 listopada 2026 dotyczy **liczenia osób w jednej strefie**. W ofercie są dwa rozwiązania na tych samych klatkach:

- detektor klasyczny HOG + SVM,
- sieć neuronowa (YOLOv8n).

Sprzęt odbioru wydajności to **Jetson Nano**. Wynik użytkowy w semestrze to liczba obecnych i sygnał tłoku **bez obrazu**, bez identyfikacji osoby, bazy twarzy i emocji. Porównanie metod ma powstać na **wspólnym zbiorze co najmniej 50 oznaczonych klatek** według protokołu pomiarów. Klient wybiera wariant na co dzień po tabelach jakości i szybkości.

## 2. Postęp względem planu

| Etap planu | Oczekiwany rezultat | Stan na 12 XII 2026 |
| --- | --- | --- |
| Uruchomienie środowiska | Python, OpenCV, bieg na docelowym sprzęcie | **Zrobione** — Jetson Nano JP 4.6.1; unittest 9 OK; HOG i YOLO na filmie Calle preciados |
| Dane testowe | ≥ 50 oznaczonych klatek | **W toku** — film publiczny jest; oznaczenia jeszcze nie |
| Warunki kamery | opis ustawienia | **Zrobione** — dokument warunków; kamera CSI IMX219 na CAM0 |
| Prototyp i monitoring | odczyt kamery, zapis dowodów | **Zrobione w zakresie diagnostyki** — Argus, okno YOLO, zapis hitów JPG, panel przeglądu |
| Porównanie HOG vs YOLO | tabele jakości i szybkości (3 szerokości) | **Nie rozpoczęte** — wymaga oznaczeń |
| Wyjście dla klienta | liczba / sygnał bez wideo, test odbiorcy | **Nie rozpoczęte** |
| Zamknięcie | raport, prezentacja, decyzja klienta | **Przed nami** |

Sprint 1 w Jirze kończy się 13 grudnia 2026. Domknięte w Sprintcie 1 m.in.: SCRUM-10, SCRUM-11, SCRUM-14, SCRUM-16, SCRUM-24. Otwarte m.in.: SCRUM-12 (dane), SCRUM-27 (dokumentacja ROI); epik SCRUM-25 w toku.

## 3. Co zostało potwierdzone technicznie

### Środowisko i film

- Lokalnie (9 XII): HOG na filmie zespołu, CSV, 9 testów OK.
- Na Jetson Nano (12 XII): te same testy; HOG na Calle preciados (szerokość 640) — kod 0; mediana czasu przetwarzania ok. 232 ms/klatka (~4 kl/s na tym biegu).
- YOLO na Nano: model ONNX + onnxruntime CUDA; bieg na tym samym filmie — kod 0; mediana ok. 277 ms/klatka przy szerokości 640.

To są pomiary **czasu na filmie testowym**, nie odbiór czułości ani potwierdzenie propozycji 10 klatek na sekundę.

### Kamera i zbieranie materiału

- Moduł **IMX219-77** na J13 (CAM0), urządzenie `/dev/video0`.
- Podgląd CSI przez **Argus** (`--backend argus`) — ścieżka V4L2 na tym module dawała jednolity zielony obraz (surowy Bayer).
- Monitoring YOLO z kamery zapisuje **hity** (JPG z ramkami) oraz indeks CSV, bez ciągłego nagrania wideo z miejsca prywatnego.
- **Panel weryfikacji** (lokalnie `127.0.0.1:8765`): galeria hitów, ocena ludzka, warunki kadru; tryby *Przegląd* i *Zbieranie*.
- Instrukcja testera obejmuje skrypty: `uruchom-hog.sh`, `uruchom-yolo.sh`, `uruchom-okno-weryfikacja.sh`, `uruchom-panel.sh`.

### Obserwacje terenowe (diagnostyka, nie pomiar protokołu)

Przy teście z okna w warunkach śniegu model zgłaszał m.in. fałszywe wykrycia (np. zwierzęta) i rozjazd tymczasowych ID względem sumy potwierdzonych śladów. To potwierdza potrzebę oznaczeń i ocen w panelu; takie sceny są poza warunkami odbioru, dopóki nie powstanie osobny zbiór.

## 4. Co jest poza postępem / nadal otwarte

- **Oznaczenie ≥ 50 klatek** i druga osoba sprawdzająca (SCRUM-12) — blokuje tabele jakości.
- **Porównanie HOG i YOLO** na tych samych oznaczonych klatkach w trzech szerokościach.
- **Przydział pięciu ról** w zespole.
- **Kontrakt wyjścia** (cykl sekundowy, sygnał tłoku, odbiorca API) i akceptacja klienta dla progu 90% / 10 kl/s.
- Test w warunkach stoiska według dokumentu warunków kamery (wysokość, kąt, światło hali).

## 5. Zakres — co pozostaje w środku, a co nie

**W zakresie:** liczba osób w strefie, dwa detektory, Jetson Nano, protokół porównania, wynik bez obrazu.  
**Poza zakresem semestru:** tożsamość, baza twarzy, emocje, trwała baza nagrań z miejsca prywatnego, pomiar „zainteresowania” sprzedażą.

## 6. Proponowany następny krok zespołu

1. Domknąć SCRUM-12: wybrać i oznaczyć ≥ 50 klatek z Calle preciados, sprawdzenie krzyżowe.  
2. Uruchomić biegi HOG i YOLO na Nano na tym zbiorze; wypełnić tabele protokołu.  
3. Na zajęciach przeglądać hity z panelu jako materiał uzupełniający (błędy typu FP), nie jako zamiennik oznaczeń.  
4. Przypisać role i uzgodnić z prowadzącym / klientem próg oraz format wyjścia.

## 7. Linki

- Repozytorium: https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym  
- Jira (oś czasu): https://student-team-zpw.atlassian.net/jira/software/projects/SCRUM/boards/1/timeline  
- Komplet dokumentów klienta: katalog `materialy-dla-klienta/` (brief, oferta, karta, protokół, warunki kamery, stan i ryzyka)  
- Instrukcja testera Jetson: `jetson-nano/instrukcja-dla-testera.md` w repozytorium  

Ten raport opisuje stan prac zespołu. Nie zastępuje akceptacji klienta ani pomiaru odbioru na oznaczonych klatkach.
