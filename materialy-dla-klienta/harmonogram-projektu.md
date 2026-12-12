# Harmonogram i zakres — licznik osób

Widok pokazuje, który etap już jest za nami, co trwa i co dopiero przed nami.  
Kreska „dziś”: **12 grudnia 2026**.  
Terminy sprintów i spotkań biorą się z planu w Jirze oraz z kalendarza zajęć (13 XII 2026, 23 I 2027). Dat końca bez twardego terminu w planie nie wymyślamy — wtedy jest planowany zakres sprintu.

Legenda kolorów (w Wordzie i na slajdzie):

| Kolor | Znaczenie |
| --- | --- |
| Zielony | gotowe |
| Niebieski | w toku |
| Biały | niezaczęte (planowane) |

## Tabela etapów (zakres × czas)

| Etap | Stan | Planowany start | Planowany koniec |
| --- | --- | --- | --- |
| Uruchomienie środowiska na Jetson Nano | Gotowe | 29.11.2026 | 12.12.2026 |
| Metoda klasyczna (HOG) na filmie testowym | Gotowe | 28.11.2026 | 12.12.2026 |
| Metoda sieciowa (YOLO) na filmie i z kamerą | Gotowe | 12.12.2026 | 12.12.2026 |
| Warunki ustawienia kamery | Gotowe | 12.12.2026 | 12.12.2026 |
| Zbieranie przykładów i panel przeglądu | Gotowe | 12.12.2026 | 12.12.2026 |
| Oznaczenie min. 50 klatek (dane do pomiaru) | W toku | 13.12.2026 | 16.01.2027 |
| Porównanie HOG i YOLO (jakość i szybkość) | Niezaczęte | 14.12.2026 | 23.01.2027 |
| Wynik dla klienta (liczba / sygnał, bez wideo) | Niezaczęte | 10.01.2027 | 23.01.2027 |
| Raport końcowy, prezentacja, wybór metody | Niezaczęte | 16.01.2027 | 23.01.2027 |

Gdzie jesteśmy dziś: **środowisko, kamera, obie metody i narzędzia przeglądu są gotowe**. Następny etap, który otwiera pomiar „na serio”, to **oznaczenie klatek**. Porównanie i wynik dla klienta zależą od tych oznaczeń.

## Oś czasu (Gantt)

Podgląd w Cursorze tego diagramu nie pokazuje. Skopiuj blok do Mermaid (albo wklej na slajd), żeby go zobaczyć.

```mermaid
gantt
    dateFormat YYYY-MM-DD
    title Licznik osob — stan na 2026-12-12
    section Gotowe
    Srodowisko Jetson Nano :done, s1, 2026-11-29, 2026-12-12
    HOG na filmie testowym :done, s2, 2026-11-28, 2026-12-12
    YOLO film i kamera :done, s3, 2026-12-12, 2026-12-12
    Warunki kamery :milestone, s4, 2026-12-12, 0d
    Panel i zbieranie przykladow :milestone, s5, 2026-12-12, 0d
    section W toku
    Oznaczenie 50 klatek :active, s6, 2026-12-13, 2026-01-16
    section Planowane
    Porownanie HOG i YOLO :s7, 2026-12-14, 2026-01-23
    Wynik liczba dla klienta :s8, 2026-01-10, 2026-01-23
    Raport i wybor metody :s9, 2026-01-16, 2026-01-23
    section Spotkania
    Zajecia 13 grudnia :milestone, m1, 2026-12-13, 0d
    Zajecia 23 stycznia :milestone, m2, 2026-01-23, 0d
```

## Kolejność (co po czym)

```mermaid
flowchart LR
  nano["Srodowisko Nano"] --> hog["HOG na filmie"]
  nano --> yolo["YOLO na filmie i kamerze"]
  nano --> kamera["Warunki kamery"]
  yolo --> panel["Panel i przyklady"]
  hog --> ozn["Oznaczenie 50 klatek"]
  yolo --> ozn
  ozn --> porownanie["Porownanie HOG i YOLO"]
  porownanie --> wynik["Wynik dla klienta"]
  porownanie --> raport["Raport i wybor metody"]
  wynik --> raport
```

## Sprinty (tło planu)

| Okres | Ramy |
| --- | --- |
| Sprint 1 | 29.11.2026 – 13.12.2026 |
| Sprint 2 | 14.12.2026 – 23.01.2027 |
| Sprint 3 | 23.01.2027 – 30.01.2027 |

Ten plik jest widokiem na zajęcia. Gdy zmieni się stan etapu albo twardy termin, składamy widok od nowa z aktualnego stanu projektu.
