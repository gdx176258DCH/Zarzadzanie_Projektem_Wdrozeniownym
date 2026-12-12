# Protokół porównania detektorów osób

**Dla:** mgr inż. Szymon Guzik  
**Od:** zespół projektowy Dominik, Daria, Ania, Arek, Mateusz  
**Wydanie:** 9 grudnia 2026  

Ten protokół określa wspólny sposób oceny HOG + SVM oraz YOLO na Jetson Nano. Propozycje zasad oceny wymagają uzgodnienia z opiekunem przed testami odbioru. Wynikiem będzie porównanie jakości i szybkości obu metod oraz osobna ocena wyjścia liczby dla klienta.

## Warunki kamery przy pomiarze

Porównanie metod na filmie Calle preciados nie wymaga montażu kamery stoiskowej. Odbiór w miejscu docelowym wykonujemy według propozycji [warunków ustawienia kamery](warunki-ustawienia-kamery.md): wysokość 2,2–2,8 m, kąt ok. 30–45°, odległość 2–6 m, stałe światło hali, jedna strefa, obraz lokalnie. Noc, deszcz i poza zakresem odległości oznaczamy jako nieobjęte, dopóki nie ma osobnego zbioru.

## Dane i oznaczenia

Przygotowujemy co najmniej 50 klatek z filmu Calle preciados. Zapisujemy źródło, autora, licencję, numery klatek lub czasy filmu, rozdzielczość oraz opis sceny. Klatki wybieramy przed oceną metod, uwzględniając różne zagęszczenia, przesłonięcia, odległości i pustą scenę, jeśli występuje w materiale. Warunki nieobecne w zbiorze, takie jak noc lub deszcz, opisujemy jako nieobjęte oceną.

Każda klatka otrzymuje ręcznie oznaczoną liczbę osób i prostokąty ich położenia. Druga osoba sprawdza oznaczenia; rozbieżności rozstrzygamy przed biegiem. Do zatwierdzenia proponujemy: liczenie osoby, gdy środek dolnej krawędzi jej prostokąta znajduje się wewnątrz strefy lub na jej granicy. Zasada dla osób silnie zasłoniętych i wykluczanych oznaczeń musi być zapisana przed testem.

Dla biegu na filmie strefą może być cały kadr albo ROI zapisany przed oceną. Na stoisku docelowym obowiązuje granica z [warunków kamery](warunki-ustawienia-kamery.md). Dla obu metod używamy tych samych oznaczeń. Podział danych używanych do dostrajania i oceny zapisujemy przed pomiarem; testu odbioru nie dostrajamy do oczekiwanej końcowej sumy.

Materiał testowy i oznaczenia przechowujemy do odtworzenia oceny, z dostępem i okresem przechowywania uzgodnionym w projekcie. Ilustracje w raporcie mają zamazane rozpoznawalne wizerunki. Jeśli rozmycie lub kadrowanie zmienia wejście pomiarowe, obie metody otrzymują tę samą wersję, a zmianę odnotowujemy. Pliku filmu nie dołączamy do repozytorium.

## Miary jakości

Dopasowanie wykrytej ramki do oznaczonej osoby proponujemy wykonywać jednoznacznie, jeden do jednego, przy IoU co najmniej 0,5. IoU to stosunek pola wspólnego prostokątów do pola ich sumy. Reguła i próg są propozycją do zatwierdzenia, a nie już przyjętym wymaganiem klienta.

| Miara | Sposób obliczenia |
| --- | --- |
| Czułość | TP / (TP + FN), łącznie dla klatek testowych |
| Precyzja | TP / (TP + FP), łącznie dla klatek testowych |
| Średni bezwzględny błąd liczby | średnia z wartości bezwzględnych różnicy liczby wykrytej i oznaczonej na każdej klatce |
| Kierunek błędu | średnia różnica liczby wykrytej i oznaczonej; wynik dodatni oznacza zawyżanie |

TP oznacza poprawnie dopasowane wykrycia, FP dodatkowe wykrycia, a FN pominięte osoby. Przy zerowym mianowniku zapisujemy „nie dotyczy”; nie wpisujemy automatycznie 100%. Puste klatki oceniamy pod kątem fałszywych wykryć i błędu liczby. Sama zgodność sumy wykryć nie potwierdza jakości detekcji.

## Bieg wydajnościowy

Każdą metodę uruchamiamy na tym samym Nano i tych samych klatkach dla szerokości 1024, 640 i 320 pikseli, z zachowaniem proporcji. Zapisujemy rzeczywisty wymiar klatki i wejścia modelu. W obecnym kodzie YOLO ma wejście sieci 640 na 640 pikseli niezależnie od szerokości przetwarzanego kadru. Porównanie szerokości nie oznacza więc zmiany rozmiaru wejścia sieci YOLO.

Proponujemy rozgrzewkę 30 klatek i trzy powtórzenia na niezmienionych ustawieniach. Po każdym powtórzeniu zapisujemy czas i warunki urządzenia. Liczba powtórzeń i długość rozgrzewki są częścią protokołu do uzgodnienia. Zapis obejmuje wariant Nano, pamięć, zasilanie, chłodzenie, tryb wydajności, system, biblioteki, model, backend i ustawienia detektora.

Raportujemy średni i 95. percentyl czasu detekcji oraz całego przetwarzania. Wydajność przetwarzania liczymy jako 1000 podzielone przez średnią liczbę milisekund na klatkę. Osobno mierzymy szybkość całej pętli z odczytem i wyjściem oraz opóźnienie przekazania wyniku. Test pliku bez podglądu nie potwierdza szybkości działania kamery i API.

CSV prototypu zawiera wykrycia, sumę śladów, czasy i część konfiguracji. Osobna karta biegu uzupełnia datę, wersję kodu, model, sprzęt, identyfikator zbioru i ustawienia niewystępujące w CSV. Numery ramek i oznaczenia potrzebne do precyzji oraz czułości zapisujemy osobno; CSV sam ich nie wylicza. Wyjściowy plik każdego biegu ma osobną nazwę.

## Ocena odbioru

Propozycja: czułość co najmniej 90% oraz co najmniej 10 klatek na sekundę na Nano. Przed odbiorem klient wskazuje konfigurację i warunki, w których próg obowiązuje, oraz dopuszczalną precyzję i błąd liczby. Zapisujemy także zachowanie w trudniejszych warunkach, bez uogólnienia wyniku na nieprzetestowane sceny.

Dla każdej z sześciu konfiguracji raport zawiera: metodę, szerokość i wysokość obrazu, liczbę klatek, TP, FP, FN, czułość, precyzję, błąd liczby, czasy, wydajność i ocenę uzgodnionych kryteriów. Dopuszczalne oceny to spełnione, niespełnione lub nieocenione, gdy brakuje uzgodnionego kryterium albo danych. Dziś obie metody oczekują na wykonanie tej oceny.

## Tabele do pomiaru

Poniższe pozycje wypełniamy w biegu na Jetson Nano. „Do pomiaru” oznacza etap niewykonany, a nie zerową jakość. Wykryte i rzeczywiste to sumy po ocenianych klatkach; nie są liczbą unikalnych osób. Pełny raport uzupełniają miary opisane powyżej i karta biegu.

| Metoda | Szerokość obrazu | Wykryte i rzeczywiste | Średni czas przetwarzania w ms | Ocena kryteriów |
| --- | --- | --- | --- | --- |
| HOG | 1024 px | do pomiaru | do pomiaru | nieocenione |
| HOG | 640 px | do pomiaru | do pomiaru | nieocenione |
| HOG | 320 px | do pomiaru | do pomiaru | nieocenione |
| YOLO | 1024 px | do pomiaru | do pomiaru | nieocenione |
| YOLO | 640 px | do pomiaru | do pomiaru | nieocenione |
| YOLO | 320 px | do pomiaru | do pomiaru | nieocenione |

## Test wyjścia i telefonu

Sprawdzamy, czy wynik zawiera bieżącą liczbę, czas, metodę i sygnał tłoku. Test obejmuje pustą strefę, wynik poniżej progu, równy progowi i powyżej, powrót poniżej progu oraz utratę połączenia. Reguła bazowa sygnału to liczba większa od progu; ewentualną stabilizację, opóźnienie i zachowanie przy braku danych uzgadniamy z klientem.

Przykład: dla progu 5 liczbom 0, 4 i 5 odpowiada sygnał wyłączony, a liczbie 6 sygnał włączony. Sprawdzamy cykl sekundowy oraz faktyczne odebranie wyniku przez uzgodniony system. Brak aktualnej klatki nie może być bez uzgodnienia przedstawiany jako zero osób.

Telefon badamy pomocniczo. Zapisujemy model, środowisko, metodę i zakres testu. Jeśli telefon służy wyłącznie jako kamera lub klient odbierający wynik, opisujemy to wprost; taki test nie jest pomiarem detektora działającego na telefonie.

Suma potwierdzonych śladów pozostaje osobną miarą diagnostyczną. Nie używamy jej jako liczby obecnych ani liczby unikalnych osób. Ocena śledzenia wymaga oddzielnie oznaczonych trajektorii, jeśli zostanie włączona do kryteriów.
