# Karta projektu liczenia osób w jednej strefie

**Dla:** mgr inż. Szymon Guzik  
**Od:** zespół projektowy Dominik, Daria, Ania, Arek, Mateusz  
**Wydanie:** 12 grudnia 2026  

Projekt jest w toku. Celem jest porównanie dwóch detektorów i przygotowanie prototypu, który przekazuje bieżącą liczbę osób przy jednym stoisku bez wysyłania obrazu. Karta określa podstawę realizacji, odpowiedzialności i decyzje potrzebne do odbioru. Stan prac i ryzyka po uruchomieniu prototypu na Jetson Nano: [stan-projektu.md](stan-projektu.md).

## Cel i zakres

Klientem biznesowym jest wystawca lub organizator pojedynczego stoiska. Przedstawicielem klienta i opiekunem projektu jest mgr inż. Szymon Guzik. Wykonawcą jest zespół: Dominik, Daria, Ania, Arek i Mateusz.

Rezultat obejmuje HOG + SVM, YOLO, wspólny zbiór co najmniej 50 oznaczonych klatek, porównanie w trzech szerokościach obrazu, wyjście liczby i sygnału tłoku, test integracji, raport oraz prezentację. Jetson Nano jest przyjętym przez zespół urządzeniem odbioru wydajności. Telefon jest drugim urządzeniem testowym.

Nie obejmujemy rozpoznawania tożsamości, twarzy i emocji, wielu kamer, analizy zainteresowania, czasu pobytu, trenowania od zera, zakupu sprzętu, paneli analitycznych ani stałego utrzymania. Pełny opis granic zawiera brief.

## Organizacja

| Rola | Odpowiedzialność | Obsada |
| --- | --- | --- |
| Lider projektu | kontakt z klientem, plan, decyzje i koordynacja odbioru | do przydzielenia |
| Detektor klasyczny | HOG + SVM, konfiguracja i pomiar A | do przydzielenia |
| Sieć neuronowa | YOLO, zgodność modelu, optymalizacja i pomiar B | do przydzielenia |
| Aplikacja i sprzęt | Nano, kamera, cykl wyniku i API, test telefonu | do przydzielenia |
| Testy i dokumentacja | dane, oznaczenia, protokół, raport i przekazanie | do przydzielenia |

Zespół ustala obsadę przed rozpoczęciem kolejnego etapu i wskazuje jedną osobę kontaktową. Do tego czasu odpowiedzialność za koordynację pozostaje wspólna; nie zastępuje to indywidualnych przypisań w zadaniach.

## Plan realizacji

Prace prowadzone są w czterech sprintach: startowym 7–28 listopada 2026, przygotowania danych i środowiska 29 listopada–13 grudnia 2026, porównania i integracji 14 grudnia 2026–23 stycznia 2027 oraz zamknięcia 23–30 stycznia 2027. Szczegółowy plan i zależności opisuje oferta. Zadania i oś czasu są dostępne w Jirze wskazanej w spisie linków.

Na spotkanie trzecie zespół przedstawia rozwiązanie B na wspólnych danych. Na spotkanie czwarte przekazuje obie tabele, wyjście wyniku bez wideo, raport i prezentację; klient wybiera wariant. Końcowe okno sprintu służy domknięciu uzgodnionych prac i nie przesuwa tych rezultatów.

## Rejestr decyzji

| Decyzja | Podstawa zespołu | Do potwierdzenia przez |
| --- | --- | --- |
| Zakres bez identyfikacji | sama bieżąca liczba i sygnał tłoku; bez twarzy, tożsamości i bazy wizerunków — decyzja operacyjna przy stoisku nie wymaga „kim”, tylko „ile teraz”; identyfikacja = osobne zlecenie | klienta: potwierdzenie zakresu albo decyzja o rozszerzeniu |
| Scena i wynik | jedna strefa przy stoisku; bieżąca obecność, nie suma śladów | klienta: granica strefy i zasada liczenia osoby na granicy |
| Ustawienie kamery | propozycja zespołu (wydanie 12 XII): 2,2–2,8 m; kąt 30–45°; odległość 2–6 m; światło hali; CSI IMX219 na Nano; obraz lokalnie; bez twarzy/tożsamości ([warunki](warunki-ustawienia-kamery.md)) | opiekuna: wysokość, kąt, odległość, granica ROI/kadr, dostęp do Nano |
| Jakość i szybkość | propozycja 90% czułości i 10 klatek na sekundę; pierwszy bieg HOG na Nano (film, szerokość 640) ok. 4 kl/s — poniżej propozycji szybkości; bez pomiaru czułości do czasu oznaczeń | klienta: progi, precyzja, błąd liczby i warunki testu |
| Sprzęt | Jetson Nano uruchomiony (HOG + kamera CSI); telefon pomocniczo | klienta: podstawa odbioru; zespół: YOLO i dalsza konfiguracja |
| Dane | publiczny film Calle preciados, wspólne oznaczenia | opiekuna: akceptacja zbioru i protokołu |
| Sygnał tłoku | liczba większa od progu; wynik co sekundę | klienta: wartość progu, stabilizacja i opóźnienie sygnału |
| Integracja | wynik bez wideo; API do wykonania | klienta: odbiorca, format, adres, zabezpieczenie i utrata łączności |
| Architektura | przetwarzanie przy kamerze, ADR LP 0001 do LP 0005 | klienta: przyjęcie albo korekta propozycji |
| Role i kontakt | pięć ról dla pięciu osób | zespół: przypisanie osób i wskazanie kontaktu |
| Odbiór | raport obu metod i wybór wariantu do pracy | klienta: sposób potwierdzenia dostawy i termin odbioru |

Powyższe pozycje pozostają otwarte. Do ich zamknięcia potrzebne jest zapisane potwierdzenie, osoba decydująca i data. Brak odpowiedzi nie oznacza akceptacji. Uzgodnienie protokołu przekazujemy opiekunowi mailowo.

## Warunki zakończenia

Zespół przekazuje wyniki obu detektorów na wspólnych danych i Nano, ocenę kryteriów, instrukcję uruchomienia, test wyjścia wyniku, raport ograniczeń oraz prezentację. Klient wybiera wariant i potwierdza odbiór. Wymagająca osobnego sprawdzenia jakość konkretnej lokalizacji nie wynika automatycznie z testu publicznego filmu.

Rekomendacja opiekuna stanowi część zamknięcia projektu dydaktycznego. Zespół nie wystawia jej w imieniu klienta. Zmiana zakresu, kryteriów lub podstawy odbioru wymaga uzgodnienia i aktualizacji tej karty oraz zadań.
