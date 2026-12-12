# Karta SD pod Jetson Nano z licznikiem

Cel: włożyć kartę do Jetson Nano Developer Kit, uruchomić system, połączyć się przez SSH (Wi‑Fi) i zainstalować licznik osób.

Źródło kroków systemowych: [Get Started With Jetson Nano Developer Kit](https://developer.nvidia.com/embedded/learn/get-started-jetson-nano-devkit).  
Obraz SD: „Jetson Nano Developer Kit SD Card Image”. Aktualny finalny JetPack 4 dla Nano to [4.6.6](https://developer.nvidia.com/jetpack-sdk-466) (L4T 32.7.6); starsza wzmianka 4.4.1 w projekcie nie obowiązuje, dopóki Ania nie wskaże innej.

Paczka aplikacji do skopiowania po bootcie: `jetson-nano/paczka/` (katalog `LicznikPrzechodniow` bez `.venv` + `instaluj-licznik.sh`).

## Co jest potrzebne

Według strony NVIDIA „Items not Included”:

- microSD (minimum 32 GB UHS-1),
- klawiatura i mysz USB (przy setupie z monitorem),
- monitor HDMI lub DisplayPort (przy setupie z monitorem),
- zasilacz Micro-USB 5 V / 2 A **albo** zasilanie DC barrel + jumper J48.

Przy Tobie: Wi‑Fi na Nano oraz moduł kamery. Na Macu: internet, czytnik kart, Etcher albo `dd`.

## Kolejność

1. Pobrać oficjalny obraz SD (przez skan MEGA, po zgodzie).
2. Zapisać obraz na kartę (Etcher albo `dd` z dokumentacji NVIDIA dla macOS). To kasuje dotychczasową zawartość karty.
3. Włożyć kartę w slot od spodu modułu Nano.
4. Pierwsze uruchomienie: z monitorem **albo** headless przez USB serial.
5. Skonfigurować sieć (Ethernet albo Wi‑Fi) i zapisać dane SSH w `polaczenie.local.md` (ten plik nie idzie do czatu).
6. Skopiować paczkę i uruchomić `instaluj-licznik.sh` na Nano.
7. Test: `unittest` i bieg HOG.

## Zapis obrazu na Macu (skrót z dokumentacji NVIDIA)

Etcher:

1. Nie wkładaj jeszcze karty.
2. Wybierz pobrany zip obrazu.
3. Włóż kartę, wybierz właściwy dysk, Flash.

Albo linia poleceń z dokumentacji (uważaj na numer dysku):

```bash
diskutil list external | fgrep '/dev/disk'
# włóż kartę, ponów listę, zapamiętaj /dev/diskN
sudo diskutil partitionDisk /dev/diskN 1 GPT "Free Space" "%noformat%" 100%
/usr/bin/unzip -p /sciezka/do/jetson_nano_devkit_sd_card.zip | sudo /bin/dd of=/dev/rdiskN bs=1m
```

## Pierwszy boot — z monitorem

Źródło: sekcja „Initial Setup with Display Attached” na stronie Get Started.  
Ustalenie 12 grudnia 2026: Ania robi ten wariant (HDMI).

Checklist przed włączeniem zasilania:

1. Karta z obrazem w slocie od spodu modułu.
2. Monitor HDMI podłączony i włączony.
3. Klawiatura i mysz USB.
4. Moduł kamery możesz podłączyć teraz albo po setupie.
5. Zasilanie Micro-USB 5 V / 2 A (albo DC według User Guide) — dopiero na końcu.

Wizard przy pierwszym bootcie: EULA, język, klawiatura, strefa czasowa, użytkownik, hasło, nazwa hosta, rozmiar partycji APP (NVIDIA zaleca maksymalny). Przy sieci wybierz Wi‑Fi, jeśli adapter jest widoczny.

Po zalogowaniu zapisz użytkownika i IP (bez hasła w czacie) w `polaczenie.local.md`, potem z Maca: `ssh UZYTKOWNIK@IP`.

## Pierwszy boot — headless (bez monitora)

Źródło: sekcja „Initial Setup Headless Mode” na stronie Get Started.

Wymaga zasilania DC (barrel) z jumperem J48, bo Micro-USB służy do konsoli serial.

1. Karta w slocie.
2. Jumper na J48 (Power Select Header).
3. Kabel Micro-USB (dane) z Nano do Maca.
4. Zasilanie DC do J25.
5. Odczekaj ok. 1 minuty.
6. Na Macu znajdź nowe urządzenie: `ls /dev/cu.usbmodem*`
7. Konsola: `sudo screen /dev/cu.usbmodem… 115200` (gdy ekran pusty — spacja).
8. Ten sam wizard: EULA, język, użytkownik, hasło, APP max.
9. Wyjście ze `screen`: Ctrl+a, potem k, potwierdź y.

## Wi‑Fi i SSH

Po pierwszym setupie Nano musi być w tej samej sieci co laptop.

Jeśli adapter Wi‑Fi jest widoczny (`nmcli device` pokazuje `wlan0`):

```bash
nmcli device wifi list
sudo nmcli device wifi connect "NAZWA_SIECI" password "HASLO_SIECI"
hostname -I
```

Hasła sieci nie wpisuj do czatu ani do briefu.

SSH z Maca (po poznaniu IP albo nazwy hosta w sieci lokalnej):

```bash
ssh UZYTKOWNIK@ADRES_IP
```

Sprawdzenie startowe (po Twoim „działa SSH”):

```bash
ssh UZYTKOWNIK@ADRES_IP 'uname -a && python3 --version'
```

Dane połączenia zapisz lokalnie w `jetson-nano/polaczenie.local.md` (wzorzec: `polaczenie.local.md.przyklad`). Plik z prawdziwym IP/hasłem nie powinien trafić do Gita ani do wiadomości.

## Kamera

Złącza MIPI CSI-2 są na płycie (opis Get Started: „MIPI CSI-2 camera connectors”). Moduł kamery podłącz przed testem źródła kamery. Pierwszy test aplikacji może iść z filmu w `dane/` (bez kamery). Potem:

```bash
# na Nano, po instalacji — przykład z kamerą (numer źródła sprawdź na urządzeniu)
.venv/bin/python main.py --detector hog --width 640 --no-display --source 0 --max-frames 30 --csv wyniki/kamera-probe.csv
```

## Instalacja licznika na Nano

Z Maca (gdy SSH działa), z katalogu przedmiotu:

```bash
scp -r jetson-nano/paczka UZYTKOWNIK@ADRES_IP:~/
ssh UZYTKOWNIK@ADRES_IP 'bash ~/paczka/instaluj-licznik.sh ~/paczka/LicznikPrzechodniow'
```

Albo na Nano: `git clone` publicznego repozytorium zespołu, potem ten sam skrypt na `LicznikPrzechodniow`.

Test:

```bash
cd ~/paczka/LicznikPrzechodniow   # albo ścieżka klonu
.venv/bin/python -m unittest -v
./uruchom-hog.sh dane/Calle_preciados.ogv 640
```

## Stan

| Krok | Stan (12 grudnia 2026) |
|---|---|
| Świeży kod `origin/main` | `da54443`; lokalna poprawka wcięcia ROI w `main.py` (bez push) |
| Lokalny unittest + HOG | OK (dowód `dowody/2026-12-12-jetson-srodowisko/`) |
| Paczka pod Nano | `jetson-nano/paczka/` (~18 MB z filmem) |
| Obraz NVIDIA pobrany przez skan | CZYSTY, JP 4.6.1 (12 XII) |
| Karta zapisana | OK, dd kod 0 na disk6 (12 XII) |
| Pierwszy boot + SSH | OK, zgredek@192.168.42.153 |
| Licznik na Nano | OK: unittest + HOG film (12 XII) |
