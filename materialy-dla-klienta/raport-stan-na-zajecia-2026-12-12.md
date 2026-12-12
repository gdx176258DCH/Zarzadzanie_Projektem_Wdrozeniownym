# Stan projektu licznika osób

**Dla:** opiekun projektu (klient na zajęciach)  
**Od:** zespół Dominik, Daria, Ania, Arek, Mateusz  
**Data:** 12 grudnia 2026  

## O co chodzi w projekcie

Chcemy wiedzieć, **ile osób stoi w jednej strefie** — na przykład przy stoisku.

Sprawdzimy dwa sposoby liczenia na tych samych obrazach z kamery:

1. sposób klasyczny (w skrócie: HOG),
2. sposób z siecią neuronową (w skrócie: YOLO).

Licznik ma działać na małym komputerze **Jetson Nano** podłączonym do kamery.

Do końca semestru chcemy oddać rzecz, z której da się korzystać na co dzień: aktualną **liczbę osób** w strefie oraz — jeśli uzgodnimy — prosty sygnał „jest tłoczno”. Bez oglądania wideo u Państwa, bez rozpoznawania konkretnych osób, bez bazy twarzy i bez emocji.

Po porównaniu obu sposobów Państwo wybieracie, który zostaje na co dzień.

## Gdzie jesteśmy dziś

Sprzęt i działający prototyp już są. Kamerę podłączyliśmy do Jetsona. Oba sposoby liczenia uruchomiliśmy na filmie testowym. Mamy też prosty przegląd przykładowych klatek w zespole (żeby zobaczyć, gdzie licznik się myli).

Nie mamy jeszcze pomiaru jakości „na serio”. Najpierw trzeba ręcznie oznaczyć co najmniej **50 klatek** (wpisać, ile osób naprawdę widać). Dopiero na takim zestawie porównamy oba sposoby według wspólnych zasad z protokołu pomiarów.

## Postęp prac — kolorami i terminami

Legenda: **zielony** = gotowe · **niebieski** = w toku · **biały** = niezaczęte.

Pełna tabela z planowanym startem i końcem oraz wykres Gantt są w osobnym pliku **Harmonogram i zakres** (`harmonogram-projektu.docx` / `.md`). Tu skrót:

| Etap | Stan | Planowany start | Planowany koniec |
| --- | --- | --- | --- |
| Uruchomienie środowiska na Jetson Nano | Gotowe | 29.11.2026 | 12.12.2026 |
| Metoda klasyczna (HOG) na filmie testowym | Gotowe | 28.11.2026 | 12.12.2026 |
| Metoda sieciowa (YOLO) na filmie i z kamerą | Gotowe | 12.12.2026 | 12.12.2026 |
| Warunki ustawienia kamery | Gotowe | 12.12.2026 | 12.12.2026 |
| Zbieranie przykładów i panel przeglądu | Gotowe | 12.12.2026 | 12.12.2026 |
| Oznaczenie min. 50 klatek | W toku | 13.12.2026 | 16.01.2027 |
| Porównanie HOG i YOLO | Niezaczęte | 14.12.2026 | 23.01.2027 |
| Wynik dla klienta (liczba / sygnał, bez wideo) | Niezaczęte | 10.01.2027 | 23.01.2027 |
| Raport końcowy, prezentacja, wybór metody | Niezaczęte | 16.01.2027 | 23.01.2027 |

Na filmie testowym zmierzyliśmy też **szybkość** — ile czasu zajmuje policzenie jednej klatki. Przy tym ustawieniu Nano liczy na bieżąco w tempie kilku klatek na sekundę.

To **jeszcze nie oznacza**, że spełniamy zaproponowane wcześniej cele „10 klatek na sekundę” i „90% poprawnych wykryć”. Te liczby są **propozycją do uzgodnienia** — po pomiarze na oznaczonych klatkach.

Mamy też komplet dokumentów dla Państwa: brief, ofertę, kartę projektu, protokół pomiarów, warunki kamery, stan i ryzyka.

## Czego jeszcze nie domknęliśmy

- dokończenie oznaczeń klatek (etap już otwarty),
- tabele porównania obu sposobów na tych samych klatkach,
- podłączenie wyniku „tylko liczba / sygnał tłoku” do Państwa systemu,
- ostateczny podział ról w zespole,
- Państwa decyzja o progu jakości i szybkości oraz o formie wyniku na co dzień.

## Co jest w projekcie, a czego nie robimy

**W projekcie w tym semestrze:**  
liczenie osób w jednej strefie, dwa sposoby liczenia, praca na Jetson Nano, porównanie na wspólnych oznaczonych klatkach, wynik bez obrazu.

**Poza projektem w tym semestrze:**  
rozpoznawanie kto to jest, baza twarzy, emocje, trwałe archiwum nagrań z miejsca prywatnego oraz wnioski o sprzedaży czy „zainteresowaniu” stoiskiem.

## Co dalej — kolejność

1. Oznaczyć wspólny zestaw klatek z filmu testowego (minimum 50) i sprawdzić oznaczenia.  
2. Uruchomić oba sposoby na Jetsonie na tym zestawie i wypełnić tabele z protokołu.  
3. Przejrzeć w panelu przykładowe klatki z kamery — żeby zobaczyć typowe pomyłki; to uzupełnienie, nie zamiennik oficjalnego pomiaru.  
4. Ustalić z Państwem próg jakości i szybkości oraz to, dokąd ma trafiać sama liczba.

## Ważne zastrzeżenie

Film uliczny i krótkie testy z okna (na przykład przy śniegu) pomagają nam zobaczyć błędy.  
**Nie zastępują** pomiaru na oznaczonych klatkach ani testu w docelowym miejscu stoiska.

Szerszy opis stanu i ryzyk jest w dokumencie „Stan realizacji i ryzyka”.  
Jak uruchomić sprzęt — w instrukcji testera Jetson w repozytorium zespołu.
