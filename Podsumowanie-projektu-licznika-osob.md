# Podsumowanie realizacji projektu licznika osób

**Dla:** mgr inż. Szymon Guzik  
**Zespół:** Dominik, Daria, Ania, Arek, Mateusz  
**Wydanie:** 28 listopada 2026  

Projekt liczenia osób w jednej strefie został uruchomiony i znajduje się na etapie prototypu oraz przygotowania porównania metod. Powstał kod dwóch detektorów, dokumentacja zakresu, model architektury i plan zadań. Wykonano lokalną próbę przetwarzania filmu metodą HOG oraz testy modułu śledzenia. Kolejny etap obejmuje oznaczenie danych i pomiary na Jetson Nano, a następnie wykonanie wyjścia wyniku dla klienta.

Ten dokument podsumowuje cel, wykonane prace, aktualny stan, otwarte decyzje i dalszy plan. Na końcu znajdują się bezpośrednie linki do repozytorium, kodu, dokumentacji, architektury, zadań i źródła danych.

## Cel projektu i zakres

Rozwiązanie jest przeznaczone dla wystawcy lub organizatora pojedynczego stoiska konferencyjnego albo targowego. Bieżąca liczba osób w jego otoczeniu ma pomagać obsłudze reagować na tłok i planować obsadę. Docelowy scenariusz obejmuje jedną kamerę IP, lokalne przetwarzanie na Jetson Nano oraz wynik co sekundę: liczbę osób, czas, nazwę metody i sygnał przekroczenia ustalonego progu. Do systemu klienta ma trafiać wynik bez strumienia wideo.

Porównujemy detektor klasyczny HOG + SVM i sieć YOLOv8n na tych samych klatkach. Jetson Nano jest przyjętym przez zespół urządzeniem odbioru wydajności, a telefon drugim urządzeniem testowym. Kryteria i podstawa odbioru pozostają do potwierdzenia przez klienta.

Liczba opisuje obecność w strefie, także osób tylko przechodzących. Nie mierzy zainteresowania, sprzedaży, czasu pobytu ani unikalnych odwiedzających. Poza zakresem są rozpoznawanie tożsamości, twarzy i emocji, wiele kamer, trenowanie modelu od zera, zakup sprzętu, panel analityczny i stałe utrzymanie produkcyjne.

## Aktualny stan w skrócie

| Obszar | Wykonany rezultat | Praca pozostała |
| --- | --- | --- |
| Organizacja | temat, pięcioosobowy zespół, repozytorium i zadania | indywidualny przydział ról i potwierdzenie decyzji |
| Prototyp | HOG + SVM i YOLOv8n w kodzie; lokalny podgląd i CSV | sprawdzenie obu metod na Nano |
| Dane | wybrany i pobrany publiczny film testowy | co najmniej 50 oznaczonych klatek |
| Dokumentacja | brief, oferta, karta, protokół, plan i ryzyka | akceptacja protokołu i aktualizacja po pomiarze |
| Architektura | model, dokumentacja i pięć propozycji decyzji | zatwierdzenie założeń przez klienta |
| Integracja | opisany scenariusz wyjścia | cykl sekundowy, alarm, API i test odbiorcy |

## Wykonane prace

### Organizacja i planowanie

Ustalono temat liczenia osób w jednej strefie oraz skład zespołu. Uruchomiono repozytorium GitHub i projekt SCRUM w studenckiej Jirze. Zadania oraz sprinty obejmują zarządzanie projektem, środowisko, dane, prototyp, pomiary, integrację, testy akceptacyjne i raport końcowy. Uzupełniono i ujednolicono opisy zadań oraz uporządkowano plan prac. Przydział pięciu ról do konkretnych osób pozostaje do ustalenia.

### Kod i środowisko lokalne

W repozytorium znajduje się jedna aplikacja LicznikPrzechodniow z wyborem HOG + SVM lub YOLOv8n. YOLO jest domyślnym detektorem i ma implementację przez OpenCV DNN na procesorze. Aplikacja obsługuje kamerę lub plik filmu, zmianę szerokości obrazu, lokalny podgląd, ustawienia detekcji i śledzenia oraz zapis wyników CSV. Przygotowano instrukcję instalacji, uruchomienia, testów i ograniczeń.

Użytkownik może również wskazać na obrazie prostokątny obszar ROI (Region of Interest).

CSV zapisuje między innymi liczbę wykryć na klatce, narastającą sumę potwierdzonych śladów, czasy przetwarzania i część konfiguracji. Bieżąca liczba oraz suma śladów są różnymi wielkościami. Prototyp nie realizuje jeszcze uzgodnionego cyklu sekundowego, sygnału tłoku ani wysyłki przez API.

Śledzenie wykorzystuje tymczasowe numery, bez rozpoznawania tożsamości i bez zapisywania numerów do CSV. Niewidoczny ślad jest domyślnie podtrzymywany do 3 sekund po ostatnim wykryciu; widoczna osoba może mieć ten sam numer dłużej. Powrót do kadru może utworzyć nowy ślad, dlatego suma śladów nie oznacza liczby unikalnych osób.

### Dane i przeprowadzone sprawdzenia

Wybrano i pobrano film Calle preciados autorstwa OsvaldoGago z Wikimedia Commons na licencji CC BY-SA 3.0. Materiał przedstawia ruch pieszych na ulicy. Jest podstawą do porównania metod, ale nie odtwarza w pełni warunków docelowego stoiska. Klatki nie mają jeszcze ręcznych oznaczeń liczby i położenia osób.

W lokalnym środowisku uruchomiono dziewięć testów jednostkowych modułu śledzenia bez błędów. Próba HOG przetworzyła 456 klatek filmu przy szerokości 640 pikseli. Potwierdza to możliwość lokalnego odczytu i przetwarzania materiału. Nie potwierdza czułości, precyzji, błędu liczenia ani wydajności na Jetson Nano. Opis historycznego testu filmu w repozytorium jest materiałem pomocniczym, odrębnym od planowanego porównania obu metod.

### Dokumentacja projektowa i pomiarowa

Opracowano brief problemu i zakresu, ofertę realizacji, kartę projektu z rejestrem decyzji, kartę zespołu, protokół pomiarów, plan etapu trzeciego oraz opis stanu i ryzyk. Przygotowano też agendę, pytania i diagramy na przegląd z klientem. Dokumentacja rozdziela wykonane elementy prototypu od planowanej dostawy.

Protokół przewiduje wspólny zbiór co najmniej 50 ręcznie oznaczonych klatek oraz pomiar obu metod dla szerokości 1024, 640 i 320 pikseli na Nano. Obejmuje czułość, precyzję, błąd liczby i czas przetwarzania, opis sprzętu, ustawień i warunków sceny. Przygotowano szablony sześciu konfiguracji pomiarowych; wartości oczekują na pomiar. Szczegółowe reguły oceny pozostają do uzgodnienia z opiekunem.

### Architektura i przygotowanie urządzeń

Powstał model Structurizr opisujący kontekst, kontenery, aplikację, przetwarzanie klatki, wdrożenie na Nano i pomocniczy wariant telefonu. Przygotowano dokumentację oraz pięć propozycji decyzji architektonicznych: przetwarzanie przy kamerze, dwie metody i wspólny protokół, liczenie bez tożsamości, odbiór na Nano oraz test telefonu. Model przeszedł przegląd architektoniczny i kontrolę poprawności. Decyzje mają status propozycji do zatwierdzenia.

Zespół dysponuje Jetson Nano. Lokalnie przygotowano instrukcję przygotowania karty SD i skrypt instalacji aplikacji. Zapis karty, pierwsze uruchomienie i instalacja na Nano pozostają do wykonania. Te pomocnicze materiały nie zostały opublikowane w repozytorium. Nie stanowią potwierdzenia gotowego środowiska urządzenia. Wariant telefonu jest opisany w modelu; testu na telefonie jeszcze nie wykonano.

## Prace pozostałe i plan kolejnego etapu

1. Przypisać osoby do ról i wskazać kontakt z klientem; uzgodnić protokół, scenę oraz kryteria odbioru.
2. Oznaczyć i sprawdzić co najmniej 50 klatek wspólnego zbioru.
3. Uruchomić HOG i YOLO na Nano i wykonać porównanie w trzech szerokościach. Optymalizację dobierać po pomiarze bazowym i sprawdzeniu zgodności środowiska.
4. Uzgodnić granicę strefy, próg tłoku i kontrakt wyjścia; wykonać cykl sekundowy, alarm oraz API i test odbiorcy.
5. Wykonać test pomocniczy telefonu z opisem jego rzeczywistej roli i środowiska.
6. Przygotować raport wyników, prezentację oraz rekomendację wyboru rozwiązania do decyzji klienta.

Plan sprintów obejmuje przygotowanie danych i środowiska od 29 listopada do 13 grudnia 2026, porównanie i integrację od 14 grudnia 2026 do 23 stycznia 2027 oraz zamknięcie sprintu od 23 do 30 stycznia 2027. Na spotkanie trzecie przygotowujemy rozwiązanie B na wspólnych danych, a na spotkanie czwarte obie tabele, wyjście bez wideo, raport i prezentację. Końcowe okno sprintu nie przesuwa tych rezultatów.

## Otwarte decyzje i główne ryzyka

Propozycja odbioru pozostaje bez zmian: co najmniej 90% czułości i 10 klatek na sekundę na Jetson Nano. Klient nie potwierdził jeszcze kryteriów ani podstawy odbioru. Do uzgodnienia są również dopuszczalna precyzja i błąd liczby, warunki sceny, zasady granicy strefy, próg tłoku, format i odbiorca API, akceptacja architektury oraz sposób potwierdzenia dostawy. Zespół musi ustalić indywidualny podział ról.

Najbliższy postęp zależy od oznaczeń danych i uruchomienia Nano. Jakość może pogarszać się przy tłumie, przesłonięciach, odległych sylwetkach i zmianach oświetlenia. Wielkość błędu oraz przydatność alarmu ocenimy po pomiarze. Przed dalszą dystrybucją trzeba potwierdzić warunki użycia materiału testowego i modelu. Rozszerzenie zakresu wymaga oceny wpływu na plan i decyzji klienta.

## Linki do rezultatów i prowadzenia projektu

Repozytorium zawiera opublikowany kod i wcześniejsze wydanie części dokumentacji. Niniejsze podsumowanie przedstawia bieżący stan, w tym prace przygotowane lokalnie. Dokumenty zakresu dostępne pod linkami nie oznaczają akceptacji klienta, a diagramy wdrożenia nie potwierdzają uruchomienia urządzeń. Jira wymaga uprawnień do projektu studenckiego.

### Repozytorium i praca zespołu

- [Repozytorium projektu](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym)
- [Kod aplikacji](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/tree/main/LicznikPrzechodniow)
- [Instrukcja uruchomienia](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/LicznikPrzechodniow/README.md)
- [Zadania projektu SCRUM](https://student-team-zpw.atlassian.net/jira/software/projects/SCRUM/boards/1)
- [Oś czasu i sprinty](https://student-team-zpw.atlassian.net/jira/software/projects/SCRUM/boards/1/timeline)

### Opublikowane materiały

- [README projektu](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/README.md)
- [Brief](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/materialy-dla-klienta/brief.md)
- [Brief w Wordzie](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/materialy-dla-klienta/brief.docx)
- [Oferta](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/materialy-dla-klienta/proposal.md)
- [Oferta w Wordzie](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/materialy-dla-klienta/proposal.docx)
- [Karta](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/materialy-dla-klienta/karta-projektu.md)
- [Karta w Wordzie](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/materialy-dla-klienta/karta-projektu.docx)
- [Spis materiałów do oddania](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/materialy-do-oddania/spis.md)
- [Karta i zespół do oddania](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/materialy-do-oddania/01-karta-i-zespol.md)
- [Protokół do oddania](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/materialy-do-oddania/02-protokol-pomiarow.md)
- [Plan etapu trzeciego do oddania](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/materialy-do-oddania/03-plan-etapu-3-i-ryzyka.md)
- [Karta do oddania w Wordzie](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/materialy-do-oddania/ZPW-01-karta-i-zespol.docx)
- [Protokół do oddania w Wordzie](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/materialy-do-oddania/ZPW-02-protokol-pomiarow.docx)
- [Plan do oddania w Wordzie](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/materialy-do-oddania/ZPW-03-plan-etapu-3-i-ryzyka.docx)
- [Spis materiałów przeglądu](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/przeglad-klienta-2026-11-28/spis.md)
- [Agenda przeglądu](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/przeglad-klienta-2026-11-28/agenda.md)
- [Pytania na przegląd](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/przeglad-klienta-2026-11-28/decyzje-na-spotkanie.md)

### Architektura

- [Opis architektury](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/architektura-licznik/README.md)
- [Model Structurizr DSL](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/architektura-licznik/workspace.dsl)
- [Model Structurizr JSON](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/architektura-licznik/workspace.json)
- [Kontekst](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/architektura-licznik/docs/01-kontekst.md)
- [Kontenery](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/architektura-licznik/docs/02-kontenery.md)
- [Aplikacja](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/architektura-licznik/docs/03-aplikacja.md)
- [Przetwarzanie klatki](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/architektura-licznik/docs/04-klatka.md)
- [Wdrożenie na Nano](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/architektura-licznik/docs/05-wdrozenie.md)
- [Decyzje architektoniczne](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/architektura-licznik/docs/06-decyzje.md)
- [Test na telefonie](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/architektura-licznik/docs/07-telefon.md)
- [ADR LP 0001 przetwarzanie lokalne](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/architektura-licznik/decisions/0001-LP-0001-przetwarzanie-przy-kamerze.md)
- [ADR LP 0002 wspólny protokół](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/architektura-licznik/decisions/0002-LP-0002-dwa-rozwiazania-jeden-protokol.md)
- [ADR LP 0003 bez tożsamości](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/architektura-licznik/decisions/0003-LP-0003-liczenie-bez-tozsamosci.md)
- [ADR LP 0004 Nano](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/architektura-licznik/decisions/0004-LP-0004-jetson-nano.md)
- [ADR LP 0005 telefon](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/architektura-licznik/decisions/0005-LP-0005-telefon-testy.md)
- [Diagram kontekstu](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/przeglad-klienta-2026-11-28/diagramy/LP-Kontekst.png)
- [Diagram wdrożenia Nano](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/przeglad-klienta-2026-11-28/diagramy/LP-Wdrozenie.png)
- [Diagram telefonu](https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/przeglad-klienta-2026-11-28/diagramy/LP-Telefon.png)

### Źródło danych

- [Calle preciados autorstwa OsvaldoGago](https://commons.wikimedia.org/wiki/File:Calle_preciados.ogv)
- [Licencja CC BY SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)

