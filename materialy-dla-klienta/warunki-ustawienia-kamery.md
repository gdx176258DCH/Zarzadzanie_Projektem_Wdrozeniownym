# Warunki ustawienia kamery — propozycja

**Dla:** mgr inż. Szymon Guzik  
**Od:** zespół projektowy Dominik, Daria, Ania, Arek, Mateusz  
**Wydanie:** 12 grudnia 2026  
**Status:** propozycja zespołu (SCRUM-24) gotowa do potwierdzenia przez klienta  

Cel: jedna kamera liczy osoby w jednej strefie przy stoisku. Obraz zostaje na urządzeniu. Na zewnątrz wychodzi tylko liczba, czas i nazwa metody. Bez rozpoznawania twarzy, tożsamości i bazy osób.

Uzasadnienie biznesowe tego ograniczenia: przy stoisku potrzebna jest informacja o obłożeniu i sygnale tłoku, a nie tożsamość gościa. Stały wskaźnik liczby — nawet z znanym później błędem pomiaru — wystarcza do porównania godzin i reakcji obsługi. Identyfikacja osób to osobny zakres (wizerunek, cechy pozwalające rozpoznać osobę, dłuższy plan). Szerszy opis: [brief](brief.md).

## 1. Strefa i kadr

| Reguła                     | Wartość                                                                                                     |
| -------------------------- | ----------------------------------------------------------------------------------------------------------- |
| Liczba kamer               | 1                                                                                                           |
| Liczba stref               | 1 uzgodniona strefa przy stoisku                                                                            |
| Orientacja                 | kamera w dół, sylwetki widoczne od pasa w górę lub całe                                                     |
| Kąt nachylenia             | do ok. 30–45° od poziomu; bez silnego skrótu perspektywicznego twarzy na pierwszym planie                   |
| Wysokość mocowania         | 2,2–2,8 m nad podłogą                                                                                       |
| Kadr                       | strefa stoiska wypełnia środkową część obrazu; przejścia boczne poza strefą poza liczeniem albo poza kadrem |
| Granica strefy             | prostokąt ROI albo cały kadr; reguła liczenia: środek dolnej krawędzi ramki osoby w strefie lub na granicy  |
| Wiele stoisk / wiele kamer | poza zakresem                                                                                               |

## 2. Odległość

| Reguła | Wartość |
| --- | --- |
| Odległość robocza do osób w strefie | 2–6 m |
| Preferowany zakres | 2,5–4 m (osoba zajmuje wystarczającą część kadru do detekcji sylwetki) |
| Minimum | nie bliżej niż ~1,5 m (unikamy zdominowania kadru jedną sylwetką i utraty kontekstu strefy) |
| Maksimum | powyżej ~6–8 m osoby stają się zbyt małe; wynik poza tym zakresem nie jest podstawą odbioru |
| Przesłonięcia | unikać stałych przeszkód między kamerą a strefą (słupy, banery na wysokości torsu) |

## 3. Światło

| Reguła | Wartość |
| --- | --- |
| Rodzaj | stałe światło stoiskowe / hali; bez migającego oświetlenia scenicznego w kadrze |
| Poziom | scena czytelna gołym okiem; bez głębokiego cienia zasłaniającego całe sylwetki |
| Kontrast | unikać silnego podświetlenia od tyłu (okno, reflektor za osobami) |
| Zmiany | bez automatycznej, gwałtownej zmiany ekspozycji w trakcie pomiaru |
| Poza oceną do czasu osobnego zbioru | noc, deszcz, dym, stroboskop, bardzo słabe światło |

## 4. Sprzęt (stan zespołu)

| Reguła | Wartość |
| --- | --- |
| Urządzenie obliczeniowe | Jetson Nano Developer Kit (JetPack 4.6.1) |
| Kamera | moduł CSI IMX219 (wariant 77° FOV) podłączony do złącza CAM0 / J13 |
| Liczba kamer w konfiguracji odbioru | 1 |
| Potwierdzenie ścieżki obrazu | sterownik imx219, urządzenie `/dev/video0`; detektor HOG czyta klatki z kamery (bez trwałego zapisu wideo z miejsca prywatnego) |
| Alternatywa | kamera USB — dopuszczalna przy braku CSI; te same reguły strefy, światła i prywatności |

## 5. Miejsce i dostępność

| Reguła | Wartość |
| --- | --- |
| Charakter miejsca | przestrzeń wydarzenia / stoiska; dostęp dla uczestników według regulaminu organizatora |
| Montaż | stały punkt (uchwyt, statyw, konstrukcja stoiska); kamera nie jest „z ręki” |
| Dostęp do urządzenia | Jetson Nano i kamera w strefie kontrolowanej przez zespół / organizatora; bez publicznej konsoli z podglądem wideo |
| Sieć | łącze tylko do wysyłki wyniku po uzgodnieniu; strumień wideo nie jest udostępniany |

## 6. Dane i prywatność

| Reguła | Wartość |
| --- | --- |
| Przetwarzanie | lokalnie przy kamerze (Jetson Nano) |
| Wyjście | liczba osób, czas, nazwa metody, sygnał progu; bez obrazu |
| Przechowywanie wideo | brak trwałej bazy nagrań w zakresie projektu; pliki pomiarowe tylko na czas testów według protokołu |
| Twarze / tożsamość / emocje | poza zakresem |
| Ilustracje w raporcie | zamazane rozpoznawalne wizerunki |

## 7. Warunki pomiaru vs scena docelowa

| Materiał | Rola |
| --- | --- |
| Film Calle preciados (CC BY-SA) | porównanie metod; nie potwierdza jakości przy stoisku |
| Stoisko docelowe | odbiór po ustawieniu według tej karty i pomiarze na Nano |

Noc, deszcz i inne warunki spoza tabel powyżej oznaczamy w raporcie jako nieobjęte, dopóki nie powstanie osobny zbiór.
