# Brief liczenia osób w jednej strefie

**Dla:** mgr inż. Szymon Guzik  
**Od:** zespół projektowy Dominik, Daria, Ania, Arek, Mateusz  
**Wydanie:** 9 grudnia 2026  

Projekt odpowiada na potrzebę wystawcy lub organizatora pojedynczego stoiska: bieżący odczyt liczby osób w jego otoczeniu ma pomagać kierować obsługę tam, gdzie robi się tłoczno. Oferujemy porównanie dwóch sposobów liczenia oraz prototyp przekazujący wynik bez obrazu. Skuteczność w konkretnej scenie zostanie oceniona w pomiarach.

## Problem i korzyść

Bez licznika obsługa ocenia obłożenie wzrokowo. Trudno porównać poziom obecności w różnych porach wydarzenia i szybko zauważyć przekroczenie ustalonego progu. Bieżący wynik ma ułatwić reakcję obsługi. Historia liczb może być gromadzona przez system odbiorcy; budowa panelu analitycznego i trwałej bazy historii nie jest częścią tej dostawy.

### Co daje samo liczenie (bez rozpoznawania osób)

Decyzja przy stoisku dotyczy zwykle pytania „ile osób jest teraz w strefie” i „czy przekroczono próg tłoku”, a nie „kim jest ta osoba”. Na to pytanie wystarczy bieżąca liczba i sygnał progu. Obsługa może dorzucić osobę do rozmowy, otworzyć kolejne stanowisko albo uspokoić kolejkę, nie potrzebując tożsamości ani historii wizyt konkretnego gościa.

Nawet gdy błąd liczby nie jest zerowy, stała metoda daje porównywalny wskaźnik w czasie: widać szczyty i spadki oraz moment przekroczenia progu. Dla kierowania obsługą liczy się przede wszystkim kierunek i skala zmiany oraz sygnał alarmowy, a nie absolutna precyzja co do osoby. Po pomiarze raportujemy błąd i granice zastosowania, żeby wynik nie był mylony z pełną analityką frekwencji.

Rozpoznawanie osób (twarz, ponowne rozpoznanie po wyjściu z kadru, baza wizerunków) odpowiada na inne pytanie biznesowe: kto wrócił, kto jest unikalnym odwiedzającym, jak śledzić konkretną osobę. To osobny produkt, z obowiązkiem oceny ryzyka, zgód, ochrony biometrii i wizerunku oraz zwykle z trwałym przetwarzaniem cech wyglądu. Koszt i ryzyko tej ścieżki nie wynikają z potrzeby reakcji na tłok przy jednym stoisku i wykraczają poza ramy tej dostawy.

Zostanie przy samym liczeniu oznacza dla klienta: wynik użytkowy w semestrze (liczba i sygnał bez obrazu), przetwarzanie obrazu na urządzeniu bez wysyłki wideo i bez bazy osób, oraz uniknięcie rozszerzenia zakresu o identyfikację. Identyfikacja może wejść dopiero jako osobna decyzja zakresu, po ocenie obowiązków prawnych i wpływu na plan.

Liczba oznacza osoby fizycznie obecne w strefie w danej chwili. Nie oznacza zainteresowanych, klientów ani unikalnych odwiedzających. Nie rozróżniamy przejścia przez strefę od zatrzymania. Pomiar czasu pobytu oraz ocena opłacalności udziału w wydarzeniu wymagają osobnego zakresu i dodatkowych danych.

## Docelowy scenariusz

1. Jedna kamera IP obejmuje jedną uzgodnioną strefę przy stoisku.
2. Aplikacja na Jetson Nano przetwarza obraz na miejscu i wykrywa sylwetki.
3. Co sekundę przygotowuje bieżącą liczbę osób, czas i nazwę użytej metody.
4. Dołącza informację o przekroczeniu uzgodnionego progu tłoku.
5. Wysyła wynik do systemu odbiorcy wskazanego przez klienta. Strumień wideo nie jest częścią wyjścia.
6. Obsługa podejmuje decyzję na podstawie wyniku. Aplikacja nie steruje stoiskiem.

Jest to zachowanie docelowe. Obecny prototyp udostępnia lokalny podgląd i CSV; cykl sekundowy, alarm oraz API wymagają wykonania i sprawdzenia.

## Warunki kamery (propozycja)

Propozycja zespołu na stoisko docelowe: jedna kamera, wysokość 2,2–2,8 m, kąt ok. 30–45°, odległość robocza 2–6 m (preferowane 2,5–4 m), stałe światło hali, montaż stały, obraz przetwarzany lokalnie bez wysyłki wideo. Szczegóły i punkty do potwierdzenia: [warunki ustawienia kamery](warunki-ustawienia-kamery.md).

## Dostawa i granice

| W zakresie | Poza zakresem |
| --- | --- |
| Jedna kamera i jedna strefa wg propozycji warunków kamery | Wiele kamer, stoisk i lokalizacji |
| HOG + SVM oraz gotowy model YOLO | Trenowanie modelu od zera |
| Porównanie na wspólnych oznaczonych klatkach | Wnioskowanie o zainteresowaniu lub sprzedaży |
| Jetson Nano do odbioru i telefon do testów pomocniczych | Zakup sprzętu i zastąpienie odbioru testem z laptopa |
| Bieżąca liczba i sygnał progu bez obrazu | Rozpoznawanie twarzy, tożsamości i emocji |
| Wysyłka wyniku po uzgodnieniu integracji | Panel analityczny, trwała baza historii i stała obsługa produkcyjna |
| Kod, instrukcja, protokół, raport i prezentacja | Pomiar czasu pobytu i unikalnych odwiedzających |

## Dane i sposób pracy

Do pierwszych pomiarów wybraliśmy film Calle preciados autorstwa OsvaldoGago z Wikimedia Commons, na licencji CC BY-SA 3.0. Zbiór zostanie opisany i oznaczony ręcznie. Film uliczny nie odtwarza w pełni warunków stoiska. Wynik na nim nie stanowi potwierdzenia jakości w miejscu docelowym.

W działaniu bieżącym obraz ma być przetwarzany lokalnie bez utrwalania w aplikacji. Materiał testowy i oznaczenia są osobnym, kontrolowanym zbiorem potrzebnym do odtworzenia pomiaru. Do materiałów klienta nie dołączamy rozpoznawalnych wizerunków. Przed użyciem nagrania z miejsca docelowego uzgadniamy warunki jego pozyskania, dostępu i przechowywania.

Prototyp wykorzystuje tymczasowe numery śladów, bez rozpoznawania tożsamości i bez zapisu tych numerów do CSV. Niewidoczny ślad jest domyślnie utrzymywany do 3 sekund po ostatnim wykryciu. Widoczna osoba może mieć ślad dłużej. Suma potwierdzonych śladów jest wielkością pomocniczą i nie zastępuje bieżącej liczby osób.

## Podstawa odbioru

Proponujemy co najmniej 90% czułości i 10 przetworzonych klatek na sekundę na Jetson Nano. Oprócz nich raportujemy precyzję i błąd liczenia. Warunki sceny, dopuszczalne fałszywe wykrycia i błąd liczby wymagają uzgodnienia. Osobno sprawdzamy przekazywanie wyniku co sekundę i sygnał tłoku.

Porównanie obejmuje oba rozwiązania, nawet jeśli jedno nie spełni uzgodnionego progu. Przekazanie raportu porównawczego i dopuszczenie wybranego rozwiązania do pracy są odrębnymi decyzjami klienta. [Protokół pomiarów](protokol-pomiarow.md) opisuje sposób oceny.
