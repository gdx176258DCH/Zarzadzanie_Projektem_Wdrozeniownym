# Stan projektu licznika osób

**Dla:** opiekun projektu (klient na zajęciach)  
**Od:** zespół Dominik, Daria, Ania, Arek, Mateusz  
**Data:** 12 grudnia 2026  

## O co chodzi w projekcie

Chcemy policzyć, **ile osób jest w jednej strefie** (na przykład przy stoisku).

Porównamy dwa sposoby liczenia na tych samych zdjęciach z kamery:

1. metoda klasyczna (HOG),
2. metoda z siecią neuronową (YOLO).

Licznik ma działać na małym komputerze **Jetson Nano**, przy kamerze. Na co dzień wynik ma być **sama liczba** (i ewentualnie sygnał „jest tłoczno”) — **bez wysyłania wideo** i bez rozpoznawania, kto to jest. Twarze, baza osób i emocje **nie wchodzą** w ten semestr.

Na końcu porównania Państwo wybieracie, który sposób liczenia zostaje na co dzień.

## Gdzie jesteśmy dziś

Krótko: **sprzęt i prototyp działają**. Mamy kamerę na Jetsonie, oba sposoby liczenia uruchomione na filmie testowym oraz narzędzie do oglądania przykładowych klatek w zespole.

Jeszcze **nie mamy** oficjalnego pomiaru jakości. Do tego potrzeba co najmniej **50 ręcznie oznaczonych klatek** (ile osób naprawdę jest na obrazie). Dopiero potem porównamy obie metody uczciwie, według wspólnego protokołu.

## Co już zrobiliśmy

| Temat | Stan |
| --- | --- |
| Uruchomienie na Jetson Nano | Gotowe — program startuje, testy przechodzą |
| Metoda klasyczna (HOG) | Działa lokalnie i na Nano, także na filmie testowym |
| Metoda sieciowa (YOLO) | Działa na Nano na tym samym filmie; działa też z kamerą na żywo |
| Kamera | Podłączona i czyta obraz; mamy opis, jak ją ustawić |
| Zbieranie przykładów | Program zapisuje wybrane klatki z ramkami (bez ciągłego nagrywania pokoju) |
| Przegląd w zespole | Jest prosty panel w przeglądarce: galeria klatek, ocena „zgodna / za dużo / za mało”, notatki |
| Dokumenty dla klienta | Brief, oferta, karta, protokół, warunki kamery, stan i ryzyka |

Na filmie testowym zmierzyliśmy też **szybkość** (ile czasu zajmuje jedna klatka). To pokazuje, że Nano liczy w czasie rzeczywistym w tempie kilku klatek na sekundę przy ustawieniu testowym. To **nie** jest jeszcze decyzja, czy spełniamy zaproponowany próg „10 klatek na sekundę” i „90% wykryć” — te liczby nadal są **propozycją do uzgodnienia**, po pomiarze na oznaczonych klatkach.

## Czego jeszcze nie ma

- co najmniej 50 oznaczonych klatek i sprawdzenie ich przez drugą osobę,
- tabel porównania obu metod (jakość i szybkość na tych samych klatkach, w trzech szerokościach obrazu),
- gotowego wyjścia „tylko liczba / sygnał tłoku” do Waszego systemu i testu odbioru,
- ostatecznego przypisania ról w zespole,
- Waszej decyzji o progu jakości i szybkości oraz o formie wyniku na co dzień.

## Co jest w zakresie, a czego nie robimy

**Robimy:** liczenie osób w jednej strefie, dwa sposoby liczenia, praca na Jetson Nano, porównanie na wspólnych oznaczonych klatkach, wynik bez obrazu.

**Nie robimy w tym semestrze:** rozpoznawania tożsamości, bazy twarzy, emocji, trwałego archiwum nagrań z miejsca prywatnego ani wnioskowania o sprzedaży czy „zainteresowaniu” stoiskiem.

## Co dalej (kolejność)

1. Oznaczyć wspólny zestaw klatek z filmu testowego (minimum 50) i sprawdzić oznaczenia.  
2. Puścić obie metody na Jetsonie na tym zestawie i wypełnić tabele z protokołu.  
3. Przejrzeć w panelu przykładowe klatki z kamery — jako uzupełnienie (gdzie model się myli), nie zamiast oficjalnego pomiaru.  
4. Ustalić z Wami próg jakości i szybkości oraz to, dokąd ma trafiać sama liczba.

## Ważne zastrzeżenie

Film uliczny i krótkie testy z okna (na przykład przy śniegu) pomagają nam uczyć się błędów modelu. **Nie zastępują** pomiaru na oznaczonych klatkach ani testu w docelowym miejscu stoiska.

Pełniejszy opis stanu i ryzyk: dokument „Stan realizacji i ryzyka”. Instrukcja uruchomienia na Jetsonie jest w repozytorium zespołu (`jetson-nano/instrukcja-dla-testera.md`).
