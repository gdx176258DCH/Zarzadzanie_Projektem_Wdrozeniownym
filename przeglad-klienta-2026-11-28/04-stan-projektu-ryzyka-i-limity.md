# Liczenie osób w jednej strefie
## Stan projektu, ryzyka i ograniczenia dla klienta

**Dla:** mgr inż. Szymon Guzik  
**Od:** zespół projektowy (Dominik, Daria, Ania, Arek, Mateusz)  
**Data:** 28 listopada 2026  
**Status:** materiał do przeglądu na spotkaniu 2

Repozytorium: https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym

## 1. Klient i jego problem

**Klient:** wystawca lub organizator stoiska na konferencji albo targach. Odpowiada za jedno stoisko i chce wiedzieć, czy i kiedy przyciąga ono ludzi.

**Problem:** wystawca nie ma obiektywnej miary ruchu przy swoim stoisku. Dziś ocenia zainteresowanie „na oko” albo z pamięci obsługi. Nie wie, ile osób realnie zatrzymało się w strefie stoiska, w których godzinach był ruch, ani kiedy przy stoisku zrobiło się tłoczno lub pusto. Bez tego nie potrafi w trakcie wydarzenia zareagować (dostawić obsługę, włączyć zachętę), a po wydarzeniu nie ma liczby do oceny, czy udział w targach się opłacił.

Konferencja to trudne miejsce na wysyłanie obrazu do chmury: sieć gościnna bywa przeciążona lub niedostępna, a w kadrze są twarze uczestników, które nie powinny opuszczać urządzenia. Dlatego liczenie dzieje się przy kamerze, a na zewnątrz idzie sama liczba.

**Po co klientowi ta liczba — korzyść:**

1. **Reakcja na żywo (główne użycie).** Gdy liczba osób w strefie przekroczy próg, obsługa dostaje sygnał „tłok przy stoisku” i kieruje tam więcej ludzi; gdy strefa długo jest pusta, to sygnał, by zmienić zachętę. Decyzja zapada w trakcie wydarzenia, nie po nim.
2. **Miara obecności i ruchu przy stoisku.** Liczba i godziny obecności pokazują, kiedy w strefie jest ruch, co pozwala planować obsadę i orientacyjnie ocenić obłożenie. Jest to wskaźnik obecności, nie pomiar zainteresowania (patrz zastrzeżenie niżej).

**Minimalny wynik zlecenia:** liczba osób w strefie co sekundę oraz raport tej liczby do serwera, z sygnałem przekroczenia progu. Wynikiem jest liczba, nie tożsamość osoby.

## 2. Scenariusz, który obsługuje aplikacja

1. Jedna kamera IP patrzy na jedną strefę — obszar przed jednym stoiskiem.
2. Przy kamerze stoi mały komputer (NVIDIA Jetson Nano) z aplikacją licznika.
3. Aplikacja bierze kolejne klatki, wykrywa sylwetki osób i oblicza, ile osób jest w strefie stoiska w danej chwili.
4. Co sekundę powstaje wynik: liczba osób, czas oraz nazwa użytego rozwiązania liczenia.
5. Gdy liczba przekroczy ustalony próg, do wyniku dołącza sygnał „tłok w strefie”.
6. Wynik idzie do systemu odbiorcy (serwer wskazany przez klienta). Obraz i twarze zostają na urządzeniu; strumień wideo nie wychodzi na zewnątrz.
7. Obsługa stoiska odczytuje liczbę i sygnał z systemu odbiorcy, a nie z samego urządzenia przy kamerze.

### Co aplikacja robi, a czego nie robi

| Robi | Nie robi |
| --- | --- |
| Liczy osoby w jednej strefie przy jednym stoisku | Nie rozpoznaje twarzy, tożsamości ani emocji |
| Podaje liczbę co sekundę z czasem i nazwą rozwiązania | Nie zapisuje obrazu z rozpoznawalną twarzą |
| Wysyła sygnał, gdy liczba przekroczy próg | Nie decyduje za obsługę; nie steruje urządzeniami stoiska |
| Przetwarza obraz przy kamerze; na zewnątrz idzie liczba | Nie wysyła strumienia wideo do chmury |
| Raportuje liczbę do serwera klienta (API planowane) | Nie prowadzi w tym etapie trwałej bazy historii ani paneli analitycznych |
| Działa dla jednej kamery i jednej strefy | Nie obsługuje wielu kamer, wielu stoisk ani wielu lokalizacji |

### Co liczba oznacza, a czego nie mierzy

Zastrzegamy jednoznacznie: licznik podaje **liczbę osób fizycznie obecnych w strefie kadru w danej chwili**. Nie mierzy zainteresowania stoiskiem ani intencji. Osoba, która tylko przechodzi przez strefę w drodze gdzie indziej, jest liczona tak samo jak osoba, która zatrzymała się przy stoisku. Liczba jest więc **wskaźnikiem obecności i ruchu**, a nie liczbą „zainteresowanych”.

Kto chce z tej liczby wnioskować o zainteresowaniu, robi to pośrednio: utrzymująca się wysoka obecność i dłuższy czas w strefie sugerują zainteresowanie, ale sam licznik tego nie rozdziela. Odróżnienie „przechodzi” od „zatrzymał się” wymagałoby pomiaru czasu przebywania lub wyznaczenia węższej strefy zatrzymania — to jest poza obecnym zakresem i może wejść jako osobne rozszerzenie za decyzją klienta.

### Założenia i spodziewane odchylenia

Liczba jest przybliżeniem. Na dokładność wpływają:

- **tranzyt przez strefę:** osoby przechodzące zawyżają liczbę względem liczby osób realnie zatrzymanych przy stoisku;
- **przesłonięcia i tłum:** gdy osoby zasłaniają się wzajemnie, detektor je łączy lub gubi, co zaniża liczbę w zagęszczeniu;
- **krawędzie i tło kadru:** sylwetki na brzegu i w głębi bywają pomijane, zwłaszcza przy mniejszej rozdzielczości;
- **granica strefy:** osoba na granicy kadru może być raz liczona, raz nie, co daje drganie wyniku sekunda po sekundzie;
- **podwójne liczenie i zamiana śladów:** tymczasowy numer śladu zapobiega liczeniu tej samej osoby wielokrotnie, ale przy przecięciach ślady mogą się zamienić lub zdublować; błąd sumy przechodniów mierzymy osobno od błędu liczby na pojedynczej klatce;
- **warunki sceny:** oświetlenie, kąt kamery, odległość i rozdzielczość zmieniają wynik; dlatego mierzymy w trzech rozdzielczościach i opisujemy warunki.

Dlatego przyjmujemy, że wynik niesie **margines błędu**, a jego wielkość poznamy dopiero po pomiarze na oznaczonych klatkach (czułość, precyzja, błąd liczenia). Do decyzji na żywo (sygnał „tłok w strefie”) ta dokładność wystarcza; do twierdzeń o zainteresowaniu — nie, i tego nie obiecujemy.

W semestrze porównujemy dwa sposoby liczenia na tych samych klatkach, żeby klient mógł wybrać jeden do pracy:

- rozwiązanie A: detektor klasyczny HOG + SVM,
- rozwiązanie B: sieć YOLOv8n (OpenCV DNN; docelowo TensorRT/int8 na Jetson Nano).

Odbiór wydajności: Jetson Nano z kamerą. Drugie urządzenie testowe: telefon z kamerą; wynik może iść przez API. Proponowany próg wykrywania (do akceptacji klienta): co najmniej 90% wykrytych osób i co najmniej 10 klatek na sekundę na Jetson Nano.

## 3. Co zostało zrobione (stan na 28 listopada 2026)

| Element | Stan |
|---|---|
| Temat i zespół | ustalone; pięć osób; role do przydziału w zespole |
| Repozytorium z kodem licznika | publiczne; HOG i YOLO; testy jednostkowe przechodzą |
| Brief, oferta i karta projektu | przygotowane |
| Karta z zespołem, protokół pomiarów, plan etapu 3 | przygotowane |
| Architektura Structurizr (kontekst, kontenery, aplikacja, klatka, Nano, telefon) | przygotowana; ADR LP-0001–LP-0005 jako propozycje |
| Paczka na przegląd 28 listopada | agenda, decyzje, diagramy, dokumenty Word |
| Film testowy | „Calle preciados”, Wikimedia Commons, OsvaldoGago, CC BY-SA |
| 50 oznaczonych klatek | brak |
| Tabela pomiarów A i B | pusta |
| Pomiar na Jetson Nano | brak |
| Pomiar na telefonie | brak |
| Wysyłka wyniku przez API | planowana |
| Raport końcowy i prezentacja odbioru | brak — po pomiarach |

## 4. Linki do materiałów

### Repozytorium i kod

| Materiał | Adres |
|---|---|
| Repozytorium (strona główna) | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym |
| README projektu | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/README.md |
| Aplikacja licznika | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/tree/main/LicznikPrzechodniow |
| README aplikacji | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/LicznikPrzechodniow/README.md |

### Materiały dla klienta

| Materiał | Adres |
|---|---|
| Brief | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/materialy-dla-klienta/brief.md |
| Brief (Word) | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/materialy-dla-klienta/brief.docx |
| Oferta | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/materialy-dla-klienta/proposal.md |
| Oferta (Word) | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/materialy-dla-klienta/proposal.docx |
| Karta projektu | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/materialy-dla-klienta/karta-projektu.md |
| Karta projektu (Word) | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/materialy-dla-klienta/karta-projektu.docx |

### Materiały do oddania

| Materiał | Adres |
|---|---|
| Spis | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/materialy-do-oddania/spis.md |
| Karta i zespół | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/materialy-do-oddania/01-karta-i-zespol.md |
| Karta i zespół (Word) | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/materialy-do-oddania/ZPW-01-karta-i-zespol.docx |
| Protokół pomiarów | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/materialy-do-oddania/02-protokol-pomiarow.md |
| Protokół (Word) | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/materialy-do-oddania/ZPW-02-protokol-pomiarow.docx |
| Plan etapu 3 i ryzyka | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/materialy-do-oddania/03-plan-etapu-3-i-ryzyka.md |
| Plan (Word) | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/materialy-do-oddania/ZPW-03-plan-etapu-3-i-ryzyka.docx |
| Ten dokument (stan, ryzyka, limity) | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/materialy-do-oddania/04-stan-projektu-ryzyka-i-limity.md |

### Paczka na przegląd 28 listopada 2026

| Materiał | Adres |
|---|---|
| Spis paczki | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/przeglad-klienta-2026-11-28/spis.md |
| Agenda | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/przeglad-klienta-2026-11-28/agenda.md |
| Decyzje na spotkanie | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/przeglad-klienta-2026-11-28/decyzje-na-spotkanie.md |
| Diagram kontekstu | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/przeglad-klienta-2026-11-28/diagramy/LP-Kontekst.png |
| Diagram wdrożenia (Nano) | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/przeglad-klienta-2026-11-28/diagramy/LP-Wdrozenie.png |
| Diagram telefonu | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/przeglad-klienta-2026-11-28/diagramy/LP-Telefon.png |

### Architektura

| Materiał | Adres |
|---|---|
| README architektury | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/architektura-licznik/README.md |
| Model Structurizr (DSL) | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/architektura-licznik/workspace.dsl |
| Dokumentacja (kontekst) | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/architektura-licznik/docs/01-kontekst.md |
| Dokumentacja (kontenery) | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/architektura-licznik/docs/02-kontenery.md |
| Dokumentacja (aplikacja) | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/architektura-licznik/docs/03-aplikacja.md |
| Dokumentacja (klatka) | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/architektura-licznik/docs/04-klatka.md |
| Dokumentacja (wdrożenie Nano) | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/architektura-licznik/docs/05-wdrozenie.md |
| Dokumentacja (decyzje) | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/architektura-licznik/docs/06-decyzje.md |
| Dokumentacja (telefon) | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/architektura-licznik/docs/07-telefon.md |
| ADR LP-0001 — przetwarzanie przy kamerze | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/architektura-licznik/decisions/0001-LP-0001-przetwarzanie-przy-kamerze.md |
| ADR LP-0002 — dwa rozwiązania, jeden protokół | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/architektura-licznik/decisions/0002-LP-0002-dwa-rozwiazania-jeden-protokol.md |
| ADR LP-0003 — liczenie bez tożsamości | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/architektura-licznik/decisions/0003-LP-0003-liczenie-bez-tozsamosci.md |
| ADR LP-0004 — Jetson Nano | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/architektura-licznik/decisions/0004-LP-0004-jetson-nano.md |
| ADR LP-0005 — telefon do testów | https://github.com/gdx176258DCH/Zarzadzanie_Projektem_Wdrozeniownym/blob/main/architektura-licznik/decisions/0005-LP-0005-telefon-testy.md |

### Dane i prawo

| Materiał | Adres |
|---|---|
| Film testowy (źródło i licencja) | https://commons.wikimedia.org/wiki/File:Calle_preciados.ogv |
| Rozporządzenie UE 2024/1689 (AI Act), tekst skonsolidowany | https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng |

## 5. Ograniczenia zakresu (do potwierdzenia z klientem)

Te granice są częścią oferty. Zmiana którejkolwiek z nich to zmiana zlecenia.

1. **Wynik to liczba osób obecnych w strefie**, nie liczba zainteresowanych stoiskiem. Licznik nie rozróżnia osoby przechodzącej od zatrzymanej. Pomiar czasu przebywania lub strefy zatrzymania jest poza zakresem.
2. **Wynik to liczba osób**, nie tożsamość. Poza zakresem: baza twarzy, zapis cech wyglądu, rozpoznawanie emocji, pytanie „kto to był”.
3. **Jedna kamera, jedna strefa.** Wiele kamer, wiele lokalizacji i obraz w chmurze są poza zakresem.
3. **Obraz zostaje przy urządzeniu.** Na zewnątrz idzie wynik bez strumienia wideo.
4. **Odbiór wydajności wyłącznie na Jetson Nano.** Pomiar z laptopa lub telefonu jest pomocniczy i podpisany nazwą sprzętu.
5. **Telefon jest drugim urządzeniem testowym**, nie zamiennikiem Nano przy odbiorze wydajności.
6. **Bez trenowania modelu od zera** i bez zakupu sprzętu w ramach zlecenia.
7. **Budżet to czas semestru** (16 godzin zajęć i 20 godzin pracy własnej na osobę), nie wycena finansowa systemu produkcyjnego na lata.
8. **Systemu utrzymywanego miesiącami bez opieki w tym zleceniu nie ma.** Dostawą jest zmierzony pomiar, raport i wybór rozwiązania.
9. **Wysyłka wyniku przez API jest planowana**; adres, format i częstotliwość ustala klient.
10. **Próg 90% / 10 FPS** jest propozycją do akceptacji; nie jest jeszcze zmierzony na Nano.

## 6. Ryzyka, o których należy poinformować klienta

| Ryzyko | Skutek dla klienta | Co robimy |
|---|---|---|
| Liczba brana za „zainteresowanych”, a liczy obecnych | błędny wniosek: tranzyt przez strefę zawyża ocenę zainteresowania | w materiałach i raporcie opisujemy liczbę jako obecność w strefie, nie intencję; strefa zatrzymania to osobne rozszerzenie |
| Margines błędu liczby (tłum, przesłonięcia, krawędzie kadru, drganie na granicy) | wynik to przybliżenie, nie licznik dokładny co do osoby | wielkość błędu podajemy po pomiarze (czułość, precyzja, błąd liczenia); do sygnału progu to wystarcza |
| Brak 50 oznaczonych klatek | tabele pomiarów pozostają puste; nie ma odbioru dokładności | oznaczenie klatek przed pomiarem sieci; bez oznaczeń nie zamykamy protokołu |
| Jetson Nano niedostępny w dniu pomiaru | brak odbioru wydajności | pomiar pomocniczy na laptopie lub telefonie, z jawną nazwą sprzętu |
| Telefon niedostępny w dniu testu | brak drugiej tabeli testowej | odbiór na Nano zostaje; lukę zapisujemy w raporcie |
| Brak zgody na nagranie w miejscu montażu | brak klatek z docelowej sceny | publiczny zbiór z licencją i opis różnic względem miejsca montażu |
| Publiczny film różni się od miejsca montażu | wynik na zbiorze testowym nie przenosi się 1:1 na lokalizację klienta | opisujemy różnicę w protokole; docelowa scena wymaga zgody |
| HOG nie wykrywa osób przy małej rozdzielczości (np. 320 px) | szybszy obraz gubi ludzi | klient wybiera rozdzielczość na podstawie tabeli |
| Sieć nie osiąga 10 klatek na sekundę na Nano | rozwiązanie B nie spełnia proponowanego progu | TensorRT, int8, mniejsze wejście; wynik raportowany jawnie |
| Śledzenie zamienia lub dubluje ślady | błąd sumy przechodniów przy poprawnej liczbie w klatce | błąd sumy mierzymy osobno od błędu na klatce |
| Różne dane dla rozwiązań A i B | tabel nie da się porównać | jeden zbiór, jeden protokół, te same rozdzielczości |
| Obraz z rozpoznawalną twarzą w raporcie | ryzyko przetwarzania danych biometrycznych / RODO | kasowanie klatek po zliczeniu, rozmycie twarzy; do raportu nie wchodzi rozpoznawalna twarz |
| Prośba o identyfikację osób | inne zlecenie; obowiązki AI Act (UE 2024/1689), możliwe zakazy i kary | w semestrze zostaje liczenie osób |
| Licencja modelu YOLOv8 | ograniczenie dalszego użycia lub dystrybucji | sprawdzenie licencji przed dystrybucją |
| Rozszerzenie zakresu (druga scena, drugi produkt) | zagrożenie terminu i budżetu godzin | zmiana zakresu tylko decyzją klienta |
| Nieprzydzielone role w zespole | niejasna odpowiedzialność przy kontakcie i odbiorze | przydział ról na spotkaniu zespołu |
| API wyniku jeszcze nie działa | klient nie dostaje live panelu w tym etapie | najpierw lokalny wynik i CSV; API po ustaleniu formatu |

## 7. Prośba do klienta na tym spotkaniu

Prosimy o decyzje z listy w dokumencie decyzji na spotkanie oraz o akceptację albo korektę ograniczeń z sekcji 5 i ryzyk z sekcji 6. Po spotkaniu poprawimy dokumenty według ustaleń.
