# Stan realizacji licznika osób i ryzyka projektu

**Dla:** mgr inż. Szymon Guzik  
**Od:** zespół projektowy Dominik, Daria, Ania, Arek, Mateusz  
**Wydanie:** 12 grudnia 2026  

Projekt jest w etapie prototypu i przygotowania porównania. Kod obejmuje HOG + SVM oraz YOLOv8n. 9 grudnia 2026 lokalnie potwierdzono HOG na filmie zespołu. 12 grudnia 2026 uruchomiono Jetson Nano: testy jednostkowe, HOG i YOLO na filmie Calle preciados, kamera CSI IMX219 przez Argus, monitoring z zapisem hitów JPG oraz panel przeglądu do weryfikacji w zespole. Przed zespołem pozostają oznaczenia danych (≥ 50 klatek), tabele jakości obu metod oraz wyjście wyniku dla klienta. Nie ma jeszcze podstawy do potwierdzenia skuteczności w docelowym miejscu stoiska.

## Wykonane i następne prace

| Obszar | Aktualny rezultat | Co zamyka etap |
| --- | --- | --- |
| Organizacja | temat, pięć osób, repozytorium i plan zadań | indywidualny przydział ról i kontakt |
| HOG + SVM | kod; lokalnie i na Nano: 9 testów OK; bieg na filmie Calle preciados z CSV | pomiar jakości (oznaczone klatki) i ocena względem progu klienta |
| YOLOv8n | model ONNX na Nano (onnxruntime CUDA); bieg na filmie Calle preciados, kod 0, CSV; monitoring z kamery (Argus) | pomiar jakości na oznaczonych klatkach (tabela B) |
| Dane | pobrany film Calle preciados; hity JPG z kamery do przeglądu w panelu (diagnostyka) | co najmniej 50 oznaczonych i sprawdzonych klatek |
| Sprzęt | Jetson Nano JP 4.6.1; kamera CSI IMX219 (`/dev/video0`, Argus); warunki ustawienia kamery; panel weryfikacji | potwierdzenie montażu stoiskowego przez opiekuna |
| Architektura | model i pięć propozycji decyzji | potwierdzenie zakresu architektury przez klienta |
| Wynik | CSV z biegu lokalnego i z Nano na filmie | cykl sekundowy, sygnał tłoku, API i test odbiorcy |
| Telefon | przyjęty do testów pomocniczych | uzgodnienie środowiska i wykonanie testu |
| Zamknięcie | plan i protokół | raport wyników, prezentacja i decyzja klienta |

## Potwierdzenie lokalne z 9 grudnia 2026

W katalogu `LicznikPrzechodniow` dziewięć testów modułu śledzenia zakończyło się bez błędów. Następnie uruchomiono:

`python main.py --detector hog --width 640 --no-display --max-frames 45 --source dane/Calle_preciados.ogv --csv wyniki/potwierdzenie-hog-640-2026-12-09.csv`

Bieg zakończył się kodem 0. CSV ma 45 wierszy. Na ostatniej klatce zapisano 8 wykryć i 11 potwierdzonych śladów przy OpenCV 4.14.0. Komplet plików dowodu leży w `dowody/2026-12-09-potwierdzenie-hog/`.

Ten wynik potwierdza środowisko lokalne. Nie ocenia czułości ani błędu liczby. Brak katalogu `models/` uniemożliwił w tym dniu bieg YOLO.

## Potwierdzenie na Jetson Nano z 12 grudnia 2026

Na urządzeniu Jetson Nano (użytkownik `zgredek`, JetPack 4.6.1, Python 3.6.9, OpenCV 4.1.1) uruchomiono paczkę `LicznikPrzechodniow`. Dziewięć testów jednostkowych zakończyło się bez błędów. Bieg HOG na filmie `dane/Calle_preciados.ogv` przy szerokości 640 zakończył się kodem 0; CSV ma 453 wiersze (OpenCV 4.1.1). Mediana czasu przetwarzania klatki wyniosła ok. 232 ms (ok. 4 klatki na sekundę na tym biegu). To pomiar czasu na filmie testowym, nie odbiór jakości ani nie akceptacja propozycji 10 klatek na sekundę.

Kamera CSI IMX219 (77°) na złączu CAM0/J13 jest widoczna jako `/dev/video0`. Podgląd i monitoring YOLO idą przez Argus (`--backend argus`); ścieżka V4L2 na tym module dawała zielony obraz Bayer. Program zapisuje hity JPG przy wykryciu osób oraz indeks do panelu weryfikacji (`panel_weryfikacji.py`, skrypty `uruchom-okno-weryfikacja.sh` i `uruchom-panel.sh`). Trwałego nagrania wideo z miejsca prywatnego nie prowadzimy. Dowody środowiska: `dowody/2026-12-12-jetson-srodowisko/`. Warunki ustawienia: [warunki-ustawienia-kamery.md](warunki-ustawienia-kamery.md). Instrukcja testera: `jetson-nano/instrukcja-dla-testera.md`. Raport na zajęcia 13 XII: [raport-stan-na-zajecia-2026-12-12.md](raport-stan-na-zajecia-2026-12-12.md).

## Znaczenie wyniku i ograniczenia

Wartością docelową jest liczba osób obecnych w uzgodnionej strefie w danej chwili. To wystarcza do decyzji o obsłudze i sygnale tłoku bez rozpoznawania osób. Uzasadnienie wartości samego liczenia — także przy niedoskonałej dokładności — jest w [briefie](brief.md) i [ofercie](proposal.md). Prototyp zapisuje liczbę wykryć na klatce i narastającą sumę potwierdzonych śladów. To różne wielkości. Śledzenie może nadawać nowy numer osobie po ponownym wejściu; nie dostarcza liczby unikalnych odwiedzających.

Na dokładność wpływają tłum, przesłonięcia, odległość, oświetlenie, ustawienie kamery i granica strefy. Wielkość błędu określimy w pomiarze na oznaczonych klatkach. Przydatność sygnału tłoku sprawdzimy osobno.

Publiczny film uliczny jest materiałem do porównania, a nie testem stoiska klienta. Montaż według warunków kamery, ROI, YOLO oraz integracja wyniku wymagają dalszych prac. Wysyłka wyniku oraz wariant telefonu są częścią planu, nie potwierdzonym działaniem prototypu.

Próg 90% czułości i 10 klatek na sekundę pozostaje propozycją na Jetson Nano. Pierwszy pomiar czasu HOG na Nano przy szerokości 640 jest poniżej tej szybkości. Ocena kryteriów i ewentualna korekta progu albo konfiguracji czekają na pomiar z oznaczeniami oraz na akceptację klienta. Granica zakresu zostaje przy liczbie osób, nie przy tożsamości.

## Ryzyka i odpowiedzialności

| Ryzyko | Wpływ | Działanie i rola odpowiedzialna |
| --- | --- | --- |
| Nieoznaczone klatki | nie da się ocenić jakości | oznaczyć i sprawdzić zbiór; testy i dokumentacja |
| Szybkość HOG poniżej propozycji 10 kl/s | wariant A może nie spełnić propozycji szybkości | zmierzyć po oznaczeniach, rozważyć szerokość kadru i dostrojenie; detektor klasyczny i aplikacja |
| Fałszywe wykrycia YOLO poza warunkami (np. zwierzęta, śnieg) | zawyżona suma diagnostyczna | oznaczać w panelu; nie mylić z tabelą protokołu; sieć neuronowa i testy |
| Film inny niż scena docelowa | ograniczona przydatność wyniku | opisać różnice, uzgodnić test miejsca docelowego; lider i testy |
| Liczba uznana za zainteresowanie | błędna decyzja biznesowa | konsekwentnie raportować obecność; lider i dokumentacja |
| Suma śladów użyta do alarmu | błędny sygnał tłoku | użyć bieżącej liczby i sprawdzić granice progu; aplikacja i testy |
| Nieuzgodniony odbiorca API | klient nie otrzymuje wyniku | uzgodnić kontrakt przed integracją; lider i aplikacja |
| Nieprzydzielone role | zadania pozostają bez właściciela | wskazać osoby oraz kontakt przed kolejnym etapem; cały zespół |
| Nieustalone zasady danych i licencje | ograniczenie użycia materiału lub modelu | potwierdzić warunki przed dalszą dystrybucją; testy i sieć neuronowa |
| Rozszerzenie zakresu | zagrożenie realizacji w semestrze | ocenić wpływ i uzyskać decyzję klienta; lider |
| Niedostępny telefon | niepełny test pomocniczy | określić wariant testu i odnotować zakres wykonania; aplikacja |

Środowisko Nano i ścieżka kamery CSI dla HOG nie blokują już startu pomiarów sprzętowych. Ryzyko „niezgodnego środowiska Nano” dla detektora klasycznego jest ograniczone; pozostaje dla YOLO i dla odbioru jakości. Role są opisane w karcie projektu; przypisanie osób pozostaje otwarte. Zespół aktualizuje ocenę po tabeli A oraz po porównaniu obu metod.

## Priorytet i decyzje

Najpierw potrzebujemy oznaczonych klatek i pomiaru jakości HOG oraz YOLO na Nano na tym samym zbiorze. Równolegle: przydział ról i kontrakt wyjścia. Propozycja 90% / 10 kl/s oraz akceptacja architektury czekają na klienta. Progu ani odbioru nie domniemujemy z braku uwag.

Bieżący zestaw decyzji zawiera [karta projektu](karta-projektu.md). [Spis linków](linki.md) prowadzi do repozytorium, zadań, architektury i danych. Dowody: [9 grudnia 2026](../dowody/2026-12-09-potwierdzenie-hog/README.md), [12 grudnia 2026 — Nano](../dowody/2026-12-12-jetson-srodowisko/README.md).
