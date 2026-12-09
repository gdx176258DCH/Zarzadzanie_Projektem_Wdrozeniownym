# Stan realizacji licznika osób i ryzyka projektu

**Dla:** mgr inż. Szymon Guzik  
**Od:** zespół projektowy Dominik, Daria, Ania, Arek, Mateusz  
**Wydanie:** 9 grudnia 2026  

Projekt jest w etapie prototypu i przygotowania porównania. Kod obejmuje HOG + SVM oraz YOLOv8n, dostępne są dokumenty zakresu i model architektury. 9 grudnia 2026 lokalnie potwierdzono uruchomienie detektora HOG na filmie zespołu oraz zapis wyniku CSV. Przed zespołem pozostają oznaczenia danych, pomiary na Nano i wykonanie wyjścia dla klienta. Nie ma jeszcze podstawy do potwierdzenia skuteczności w docelowym miejscu.

## Wykonane i następne prace

| Obszar | Aktualny rezultat | Co zamyka etap |
| --- | --- | --- |
| Organizacja | temat, pięć osób, repozytorium i plan zadań | indywidualny przydział ról i kontakt |
| HOG + SVM | kod, 9 testów jednostkowych OK oraz lokalny bieg na filmie Calle preciados z CSV | pomiar jakości i szybkości na Nano |
| YOLOv8n | implementacja przez OpenCV DNN na CPU | model ONNX, zgodne środowisko, bieg na Nano |
| Dane | pobrany film Calle preciados | co najmniej 50 oznaczonych i sprawdzonych klatek |
| Architektura | model i pięć propozycji decyzji | potwierdzenie zakresu architektury przez klienta |
| Wynik | podgląd lokalny i CSV z potwierdzenia 9 grudnia 2026 | cykl sekundowy, sygnał tłoku, API i test odbiorcy |
| Telefon | przyjęty do testów pomocniczych | uzgodnienie środowiska i wykonanie testu |
| Zamknięcie | plan i protokół | raport wyników, prezentacja i decyzja klienta |

## Potwierdzenie lokalne z 9 grudnia 2026

W katalogu `LicznikPrzechodniow` dziewięć testów modułu śledzenia zakończyło się bez błędów. Następnie uruchomiono:

`python main.py --detector hog --width 640 --no-display --max-frames 45 --source dane/Calle_preciados.ogv --csv wyniki/potwierdzenie-hog-640-2026-12-09.csv`

Bieg zakończył się kodem 0. CSV ma 45 wierszy. Na ostatniej klatce zapisano 8 wykryć i 11 potwierdzonych śladów przy OpenCV 4.14.0. Komplet plików dowodu leży w `dowody/2026-12-09-potwierdzenie-hog/`.

Ten wynik potwierdza, że środowisko lokalne ładuje HOG i że program czyta film zespołu oraz zapisuje metryki przebiegu. Nie ocenia czułości, błędu liczby ani wydajności na Jetson Nano. Brak katalogu `models/` uniemożliwił w tym dniu bieg YOLO. Historyczny opis testu filmu w repozytorium nie zastępuje zaplanowanego wspólnego pomiaru z oznaczeniami.

## Znaczenie wyniku i ograniczenia

Wartością docelową jest liczba osób obecnych w uzgodnionej strefie w danej chwili. Prototyp zapisuje liczbę wykryć na klatce i narastającą sumę potwierdzonych śladów. To różne wielkości. Śledzenie może nadawać nowy numer osobie po ponownym wejściu; nie dostarcza liczby unikalnych odwiedzających.

Na dokładność wpływają tłum, przesłonięcia, odległość, oświetlenie, ustawienie kamery i granica strefy. Wielkość błędu określimy w pomiarze. Przydatność sygnału tłoku sprawdzimy osobno; obecnie nie zakładamy, że nieznany błąd jest dla niego wystarczająco mały.

Publiczny film uliczny jest materiałem do porównania, a nie testem stoiska klienta. Zawężenie kadru do wybranej strefy, kamera IP, przetwarzanie na Nano i integracja wymagają sprawdzenia w docelowej konfiguracji. Wysyłka wyniku oraz wariant telefonu są częścią planu, nie potwierdzonym działaniem prototypu.

## Ryzyka i odpowiedzialności

| Ryzyko | Wpływ | Działanie i rola odpowiedzialna |
| --- | --- | --- |
| Nieoznaczone klatki | nie da się ocenić jakości | oznaczyć i sprawdzić zbiór; testy i dokumentacja |
| Niezgodne środowisko Nano lub model | opóźnienie obu tabel | najpierw uruchomić HOG i model na sprzęcie; aplikacja oraz sieć neuronowa |
| Zbyt mała jakość lub szybkość | wariant nie spełnia kryteriów | zmierzyć, dostroić na osobnych danych i powtórzyć ocenę; obie role detektorów |
| Film inny niż scena docelowa | ograniczona przydatność wyniku | opisać różnice, uzgodnić test miejsca docelowego; lider i testy |
| Liczba uznana za zainteresowanie | błędna decyzja biznesowa | konsekwentnie raportować obecność; lider i dokumentacja |
| Suma śladów użyta do alarmu | błędny sygnał tłoku | użyć bieżącej liczby i sprawdzić granice progu; aplikacja i testy |
| Nieuzgodniony odbiorca API | klient nie otrzymuje wyniku | uzgodnić kontrakt przed integracją; lider i aplikacja |
| Nieprzydzielone role | zadania pozostają bez właściciela | wskazać osoby oraz kontakt przed kolejnym etapem; cały zespół |
| Nieustalone zasady danych i licencje | ograniczenie użycia materiału lub modelu | potwierdzić warunki przed dalszą dystrybucją; testy i sieć neuronowa |
| Rozszerzenie zakresu | zagrożenie realizacji w semestrze | ocenić wpływ i uzyskać decyzję klienta; lider |
| Niedostępny telefon | niepełny test pomocniczy | określić wariant testu i odnotować zakres wykonania; aplikacja |

Role są opisane w karcie projektu; przypisanie osób pozostaje otwarte. Nie ma podstawy do liczbowej oceny prawdopodobieństwa i wpływu ryzyk przed pierwszym pomiarem na sprzęcie. Zespół aktualizuje ocenę po uruchomieniu Nano, po tabeli A oraz po porównaniu obu metod.

## Priorytet i decyzje

Najpierw potrzebujemy uzgodnionego protokołu, oznaczonych klatek i działającego Nano. Równolegle można przydzielić role i uzgodnić kontrakt wyjścia. Optymalizacja następuje po pierwszym pomiarze, żeby odpowiadała rzeczywistemu ograniczeniu. Progu, akceptacji architektury ani odbioru nie domniemujemy z braku uwag klienta.

Bieżący zestaw decyzji zawiera [karta projektu](../materialy-dla-klienta/karta-projektu.md). [Spis linków](../materialy-dla-klienta/linki.md) prowadzi do repozytorium, zadań, architektury i danych. Dowód lokalnego biegu HOG: [katalog dowodu 9 grudnia 2026](../dowody/2026-12-09-potwierdzenie-hog/README.md).
