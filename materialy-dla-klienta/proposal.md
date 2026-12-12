# Oferta realizacji licznika osób przy stoisku

**Dla:** mgr inż. Szymon Guzik  
**Od:** zespół projektowy Dominik, Daria, Ania, Arek, Mateusz  
**Wydanie:** 9 grudnia 2026  

Po uruchomieniu projektu realizujemy porównanie dwóch detektorów osób oraz prototyp lokalnego licznika dla jednej strefy. Klient otrzyma wyniki pozwalające wybrać metodę do dalszego użycia. Dokument określa zakres dostawy; otwarte warunki odbioru zawiera karta projektu.

## Wartość dla klienta bez identyfikacji osób

Zakres zostaje przy bieżącej liczbie osób w strefie i sygnale przekroczenia progu tłoku. To odpowiada decyzji operacyjnej przy stoisku: gdzie skierować obsługę i kiedy zareagować na zagęszczenie. Rozpoznawanie tożsamości, twarzy ani ponowne rozpoznawanie tej samej osoby po wyjściu z kadru nie wchodzi do dostawy.

Korzyść z samego liczenia:

- szybka informacja o obłożeniu strefy, bez panelu analitycznego i bez bazy gości;
- porównywalny w czasie wskaźnik ruchu (szczyty, spadki, próg), także gdy absolutna dokładność jest ograniczona warunkami sceny;
- wynik bez obrazu: na zewnątrz urządzenia wychodzi liczba, czas, metoda i sygnał progu;
- mniejszy zakres obowiązków związanych z wizerunkiem i cechami pozwalającymi rozpoznać osobę niż przy systemie identyfikacji.

Identyfikacja osób byłaby innym zleceniem: inne pytanie biznesowe, inna ocena ryzyka prawnego i dłuższy plan. Nie poprawia automatycznie błędu liczenia przy tłumie i przesłonięciach, a dokłada trwałe przetwarzanie cech wyglądu. Szersze uzasadnienie zawiera [brief](brief.md).

## Rezultaty dostawy

| Rezultat | Sposób przekazania i sprawdzenia |
| --- | --- |
| Dwa warianty detekcji | HOG + SVM oraz YOLO z instrukcją uruchomienia i konfiguracją |
| Dane i oznaczenia | co najmniej 50 wspólnych klatek, oznaczenia osób, opis źródła, licencji i warunków |
| Porównanie na Nano | osobne wyniki obu metod dla szerokości 1024, 640 i 320 pikseli |
| Prototyp wyniku dla klienta | bieżąca liczba, czas, metoda i sygnał przekroczenia progu; test uzgodnionego API |
| Test pomocniczy na telefonie | opis środowiska, sposób uruchomienia i wyniki, odrębnie od odbioru na Nano |
| Raport i prezentacja | jakość, wydajność, ograniczenia, ryzyka i rekomendacja wyboru |
| Przekazanie techniczne | kod, wersja przekazania, instrukcja oraz komplet dokumentów i linków |

Oba warianty korzystają z tych samych klatek i reguł oceny. Dopuszczalne ustawienia detektorów mogą się różnić, lecz zostają zapisane i nie zmieniają się podczas pomiaru. Nie zakładamy z góry, która metoda osiągnie lepszy wynik.

## Plan i zależności

| Etap | Okno prac | Rezultat i zależność |
| --- | --- | --- |
| Uruchomienie projektu | 7–28 listopada 2026 | temat, zespół, kod prototypu, dokumentacja |
| Dane i środowisko | 29 listopada–13 grudnia 2026 | oznaczone klatki, środowisko Nano, pierwszy pomiar; wymagany dostęp do sprzętu |
| Porównanie i integracja | 14 grudnia 2026–23 stycznia 2027 | pomiar obu metod, ocena optymalizacji, wynik i testy; wymagany uzgodniony protokół i odbiorca API |
| Zamknięcie sprintu | 23–30 stycznia 2027 | porządkowanie dokumentacji i formalne zamknięcie według uzgodnień; bez przesunięcia rezultatów spotkania czwartego |

Okna prac odpowiadają planowi sprintów projektu. Oś czasu w Jirze służy do śledzenia harmonogramu i zmian. Daty okien nie stanowią potwierdzenia wykonania etapów. Terminu odbioru i sposobu przekazania nie zastępuje automatycznie koniec sprintu.

Na spotkanie trzecie przygotowujemy rozwiązanie B na tych samych danych co A i przegląd wyników. Na spotkanie czwarte przygotowujemy obie tabele, wyjście wyniku bez wideo, raport i prezentację; klient wybiera rozwiązanie. Koniec ostatniego sprintu nie przesuwa tych kamieni milowych. Opóźnienie pomiaru wymaga zgłoszenia wpływu na plan i uzgodnienia z klientem.

## Warunki odbioru

Proponowane kryteria to czułość co najmniej 90% i wydajność co najmniej 10 klatek na sekundę na Jetson Nano. Raport obejmie też precyzję i średni bezwzględny błąd liczenia. Dopuszczalne granice tych dwóch miar oraz warunki sceny uzgadniamy przed testami odbioru.

Raport porównawczy pokazuje wyniki obu metod, również poniżej progu. Odbiór raportu nie oznacza dopuszczenia niespełniającego kryteriów wariantu do użytkowania. Kryteria pracy wybranego wariantu oraz przyjęcie dostawy zatwierdza klient. Wynik z laptopa lub telefonu nie zastępuje pomiaru na Nano.

Odbiór wyjścia obejmuje poprawną liczbę i metodę w uzgodnionym formacie, czas wyniku, cykl sekundowy oraz zachowanie sygnału tłoku. Adres, zabezpieczenie połączenia, zachowanie przy utracie łączności i sposób potwierdzania odbioru ustalamy przed integracją. Nie dostarczamy panelu użytkownika systemu odbiorcy.

## Zaangażowanie i współpraca

Projekt realizuje pięcioosobowy zespół: Dominik, Daria, Ania, Arek i Mateusz. Przydział osób do ról pozostaje do ustalenia. Klientem biznesowym jest wystawca lub organizator stoiska, a rozmowy i decyzje projektowe prowadzimy z mgr. inż. Szymonem Guzikiem w roli opiekuna i przedstawiciela klienta.

Ramy dydaktyczne obejmują 16 godzin zajęć oraz 20 godzin pracy własnej studenta: 10 godzin literatury i 10 przygotowania projektu. Nie jest to wycena komercyjna ani deklaracja całej dostępnej zdolności wykonawczej. Zlecenie nie obejmuje zakupu sprzętu i stałego utrzymania produkcyjnego.

## Zmiany i ryzyka

Rozszerzenie o kolejną strefę, identyfikację osób, czas pobytu lub analitykę wymaga decyzji o zakresie i wpływie na plan. Zespół przedstawia skutek zmiany przed jej realizacją. Zakres bieżący opisuje [brief](brief.md), a odpowiedzialności i decyzje [karta projektu](karta-projektu.md).

Najważniejsze zależności to oznaczone dane, uruchomienie obu metod na Nano oraz określenie odbiorcy wyniku. Optymalizację dobieramy po pierwszym pomiarze i sprawdzeniu zgodności środowiska. Nie zakładamy z góry dostępności określonego trybu obliczeń ani osiągnięcia wymaganej wydajności. [Raport stanu i ryzyk](stan-projektu.md) opisuje działania zespołu.
