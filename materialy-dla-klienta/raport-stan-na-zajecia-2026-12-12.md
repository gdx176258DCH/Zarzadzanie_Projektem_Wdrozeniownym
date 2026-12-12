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

**Do końca semestru chcemy oddać rzecz, z której da się korzystać na co dzień:**  
aktualną **liczbę osób** w strefie oraz — jeśli uzgodnimy — prosty sygnał „jest tłoczno”.  
Bez oglądania wideo u Państwa, bez rozpoznawania konkretnych osób, bez bazy twarzy i bez emocji.

Po porównaniu obu sposobów Państwo wybieracie, który zostaje na co dzień.

## Gdzie jesteśmy dziś

**Sprzęt i działający prototyp już są.**  
Kamerę podłączyliśmy do Jetsona. Oba sposoby liczenia uruchomiliśmy na filmie testowym. Mamy też prosty przegląd przykładowych klatek w zespole (żeby zobaczyć, gdzie licznik się myli).

**Nie mamy jeszcze pomiaru jakości „na serio”.**  
Najpierw trzeba ręcznie oznaczyć co najmniej **50 klatek** (wpisać, ile osób naprawdę widać). Dopiero na takim zestawie porównamy oba sposoby według wspólnych zasad z protokołu pomiarów.

## Co już zrobiliśmy

| Temat | Stan |
| --- | --- |
| Uruchomienie na Jetson Nano | Gotowe — program startuje i przechodzi testy |
| Sposób klasyczny (HOG) | Działa na komputerze zespołu i na Nano, także na filmie testowym |
| Sposób z siecią (YOLO) | Działa na Nano na tym samym filmie; działa też z kamerą na żywo |
| Kamera | Podłączona, daje obraz; mamy opis, jak ją ustawić |
| Zbieranie przykładów | Program zapisuje wybrane klatki z zaznaczonymi osobami — bez ciągłego nagrywania pokoju |
| Przegląd w zespole | Panel w przeglądarce: galeria klatek, ocena „zgodna / za dużo / za mało”, krótkie notatki |
| Dokumenty dla Państwa | Brief, oferta, karta projektu, protokół pomiarów, warunki kamery, stan i ryzyka |

Na filmie testowym zmierzyliśmy też **szybkość** — ile czasu zajmuje policzenie jednej klatki. Przy tym ustawieniu Nano liczy na bieżąco w tempie kilku klatek na sekundę.

To **jeszcze nie oznacza**, że spełniamy zaproponowane wcześniej cele „10 klatek na sekundę” i „90% poprawnych wykryć”. Te liczby są **propozycją do uzgodnienia** — po pomiarze na oznaczonych klatkach.

## Czego jeszcze nie ma

- co najmniej 50 oznaczonych klatek (i sprawdzenie ich przez drugą osobę),
- tabel porównania obu sposobów: jak dobrze i jak szybko liczą na tych samych klatkach (w trzech szerokościach obrazu),
- gotowego podłączenia wyniku „tylko liczba / sygnał tłoku” do Państwa systemu oraz sprawdzenia, że ten wynik faktycznie dochodzi,
- ostatecznego podziału ról w naszym zespole,
- Państwa decyzji: jaki próg jakości i szybkości przyjmujemy oraz w jakiej formie ma wracać wynik na co dzień.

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
