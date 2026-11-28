# Plan etapu trzeciego licznika osób

Prace po prototypie obejmują porównanie YOLO z HOG na tych samych oznaczonych klatkach i Nano oraz wyjście bieżącej liczby do systemu odbiorcy. Oba detektory są w kodzie; test na docelowym urządzeniu i integracja pozostają do wykonania.

## Kolejność i zależności

1. Przydział ról i uzgodnienie protokołu z opiekunem.
2. Oznaczenie co najmniej 50 klatek publicznego filmu Calle preciados i sprawdzenie oznaczeń.
3. Uruchomienie HOG i YOLO na Nano, identyfikacja ograniczeń środowiska i modelu.
4. Pomiar A i B w szerokościach 1024, 640 i 320 pikseli, z odrębnym zapisem wejścia sieci YOLO.
5. Dobór wspieranej optymalizacji po pomiarze bazowym, bez trenowania od zera; ponowna ocena na odłożonych danych.
6. Uzgodnienie i wykonanie liczby co sekundę, sygnału tłoku i API odbiorcy.
7. Test pomocniczy telefonu z jednoznacznym opisem jego roli i środowiska.
8. Raport, prezentacja i decyzja klienta o wyborze wariantu.

## Plan i ryzyka

Etap przygotowania danych i środowiska obejmuje 29 listopada–13 grudnia 2026, porównanie i integracja 14 grudnia 2026–23 stycznia 2027, zamknięcie 23–30 stycznia 2027. Są to okna planu sprintów, nie potwierdzenie wykonania. Zaktualizowana karta i rejestr decyzji są w [karcie projektu](../materialy-dla-klienta/karta-projektu.md).

Najważniejsze ryzyka to nieoznaczone dane, zgodność środowiska Nano, jakość i szybkość obu metod, licencja modelu, brak kontraktu API i nieprzydzielone role. Pełne działania oraz role odpowiedzialne opisuje [stan projektu](../materialy-dla-klienta/stan-projektu.md). Progu 90% czułości i 10 klatek na sekundę oraz dopuszczalnego błędu klient jeszcze nie potwierdził.

Na spotkanie trzecie przygotowujemy rozwiązanie B na wspólnych danych, a na spotkanie czwarte obie tabele, wyjście bez wideo, raport i prezentację. Końcowe okno sprintu nie przesuwa tych rezultatów.
