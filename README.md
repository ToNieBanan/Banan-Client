# 🍌 Banan Client

Czarno-żółty launcher Minecrafta z własnym stylem: animowane tło z grafiki
Mateusza (zachód słońca nad wioską, postać w czarno-żółtym stroju, pszczoła
i banan), logo z koroną i bananem, latająca pszczoła, złote iskry
i animacje po najechaniu
na przyciski.

## Pobieranie

💻 **Komputer (Windows):** pobierz `BananClient.exe` z zakładki **Releases**
i uruchom — nic nie trzeba instalować.

## Co potrafi

- ▶ **Graj** — pobiera i uruchamia wybraną wersję Minecrafta
- 📶 **Wybór wersji** — 1.21.11 (najnowsza), 1.21.10, 1.21.9, 1.21.8,
  1.21.7, 1.21.6 i starsze;
  klient pamięta ostatnio wybraną wersję
- 👤 **Dodaj konto** — logowanie kontem Microsoft (legalnie, tylko konto
  z kupionym Minecraftem Java), można mieć kilka kont
- 👁 **Podgląd skina po nicku** — tylko podgląd postaci; gra nadal
  wymaga konta Microsoft z kupionym Minecraftem. Postać po lewej ma
  prawdziwy skin konta pixel do pixela (obie ręce przy ciele, bez
  machającej ręki, model classic/slim i druga warstwa jak w grze)
  i można ją obrócić o 360° przeciąganiem myszą
  (w lewym górnym rogu nick i główka skina)
- 👕 **Skórki** — galeria 8 skórek; po zalogowaniu skórka ustawia się też
  na koncie Minecraft
- 🧩 **Mody i dodatki** — Fabric Loader, optymalizacja FPS, Custom HUD,
  jasność max, szybkie ładowanie
- ⚙ **Ustawienia** — ilość RAM dla gry, motywy kolorystyczne, własne tło
  z obrazka, animowane tło, automatyczne sprawdzanie aktualizacji
- 📊 **Statystyki** — uruchomienia i czas w grze
- Dolny pasek: Twoje konto, wersja klienta, optymalizacja FPS,
  dodatkowe funkcje

## Logowanie Microsoft — jednorazowy krok

Żeby Microsoft pozwolił launcherowi logować konta, potrzebna jest aplikacja
Azure (tak działa każdy launcher):

1. Wejdź na portal.azure.com → **App registrations** → **New registration**.
2. Redirect URI (typ **Web**): `http://localhost:8765/callback`
3. Skopiuj **Application (client) ID** i wklej go w Banan Client
   w oknie **Dodaj konto**.
4. Aplikację trzeba też zgłosić do Mojanga (formularz dla launcherów),
   inaczej Microsoft zablokuje logowanie do Minecrafta.

Hasła Microsoft nigdy nie trafiają do klienta — logowanie odbywa się
w przeglądarce na stronie Microsoftu.

## Budowanie ze źródeł

```
pip install minecraft-launcher-lib Pillow
python bananclient.py            # uruchomienie
python bananclient.py --self-test
```

Exe buduje GitHub Actions (`.github/workflows/build-exe.yml`) i publikuje
w Releases jako v1.0.

© ToNieBanan
