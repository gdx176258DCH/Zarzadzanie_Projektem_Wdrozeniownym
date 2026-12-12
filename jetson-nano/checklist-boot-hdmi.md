# Checklist — pierwszy boot z HDMI

Ustalenie: 12 grudnia 2026, boot z monitorem (nie headless).  
Źródło systemowe: [Get Started With Jetson Nano Developer Kit](https://developer.nvidia.com/embedded/learn/get-started-jetson-nano-devkit), sekcja „Initial Setup with Display Attached”.

## Zanim włączysz zasilanie

- [ ] Obraz NVIDIA jest już na karcie SD (po Etcher/`dd`)
- [ ] Karta włożona w slot od spodu modułu Nano
- [ ] HDMI: monitor podłączony i włączony
- [ ] Klawiatura i mysz USB
- [ ] (Opcjonalnie) moduł kamery podłączony
- [ ] Zasilacz Micro-USB 5 V / 2 A gotowy

## Pierwszy boot

- [ ] Podłącz zasilanie — zielona dioda przy Micro-USB
- [ ] EULA → język → klawiatura → strefa czasowa
- [ ] Użytkownik, hasło, nazwa komputera
- [ ] Partycja APP — maksymalny sugerowany rozmiar
- [ ] Wi‑Fi: wybierz sieć i połącz (ta sama co laptop)

## Po zalogowaniu (na Nano)

```bash
hostname -I
```

Skopiuj `jetson-nano/polaczenie.local.md.przyklad` → `polaczenie.local.md` i wpisz użytkownika oraz IP. Hasła nie wklejaj do czatu.

## Z Maca

```bash
ssh UZYTKOWNIK@ADRES_IP 'uname -a && python3 --version'
```

Gdy to wróci — napisz w czacie użytkownika i IP. Dalej idzie instalacja z `jetson-nano/paczka/`.
