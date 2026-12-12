# Podsumowanie projektu licznika osób

**Dla:** mgr inż. Szymon Guzik  
**Od:** zespół projektowy Dominik, Daria, Ania, Arek, Mateusz  
**Wydanie:** 9 grudnia 2026  

Projekt został uruchomiony. Przygotowaliśmy kod prototypu z dwoma detektorami, dokumentację zakresu i architektury oraz plan porównania. 9 grudnia 2026 lokalnie potwierdzono uruchomienie HOG na filmie zespołu i zapis CSV; szczegóły są w stanie projektu i w katalogu dowodu. Najbliższy cel to oznaczone dane i pomiary na Jetson Nano. Odbiór nastąpi po testach i uzgodnieniu kryteriów z klientem.

## Cel dla klienta

Dostarczamy wskaźnik bieżącej obecności w jednej strefie przy stoisku konferencyjnym lub targowym. Docelowo liczba i sygnał tłoku mają pomagać w kierowaniu obsługą — bez rozpoznawania osób. Samo liczenie wystarcza do decyzji o obsłudze i porównania godzin; identyfikacja to inne zlecenie (wizerunek, biometria, dłuższy plan). Licznik obejmuje także przechodzących; nie mierzy zainteresowania, sprzedaży ani unikalnych odwiedzających. Szersze uzasadnienie: [brief](brief.md).

## Stan prac

| Obszar | Wykonane | Kolejny rezultat |
| --- | --- | --- |
| Organizacja | temat, zespół, repozytorium i zadania | przydział osób do ról i uzgodnienie decyzji |
| Prototyp | kod HOG oraz YOLO; 9 testów OK; bieg HOG 9 XII z CSV | porównanie obu metod na Nano |
| Dane | publiczny film Calle preciados | co najmniej 50 oznaczonych klatek |
| Architektura | model i wariant telefonu | potwierdzenie decyzji i konfiguracji |
| Wyjście | podgląd lokalny i CSV z potwierdzenia | liczba co sekundę, sygnał tłoku i API |

Jakość i wydajność na Nano oczekują na ocenę. Lokalne potwierdzenie HOG i testy śledzenia nie potwierdzają progu 90% czułości i 10 klatek na sekundę. Film uliczny nie zastępuje testu docelowego stoiska.

## Następny etap i decyzje

Najpierw uzgadniamy protokół, przygotowujemy oznaczenia i uruchamiamy obie metody na Nano. Równolegle przypisujemy role i określamy kontrakt wyjścia. Potem wykonujemy porównanie, integrację i raport z rekomendacją.

Otwarte pozostają warunki i kryteria odbioru, granica strefy, próg tłoku, format i odbiorca API oraz akceptacja architektury. Zespół przyjął Nano do odbioru wydajności i telefon pomocniczo; klient ma potwierdzić tę podstawę odbioru. Szczegóły i odpowiedzialności zawiera [karta projektu](karta-projektu.md).

## Dokumenty i dostęp

Komplet obejmuje brief, ofertę, kartę projektu, protokół pomiarów oraz stan prac i ryzyka. [Spis linków](linki.md) prowadzi do wszystkich dokumentów, kodu, architektury, zadań i danych.

[Repozytorium projektu](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym) zawiera wcześniejsze wydanie. Niniejszy komplet przekazujemy w załączonej paczce.
