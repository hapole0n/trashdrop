<div align="center">

[English](README.md) | **Polski**

<img src="docs/assets/banner.gif" alt="TrashDrop: ręka widziana przez okulary Snap Spectacles i ramię robota, które za nią podąża" width="840">

<br>
<br>

**Ściskasz palce w powietrzu, a ramię robota podąża za ręką.**

Zdalne sterowanie ramieniem reBot B601-RS przez okulary Snap Spectacles oraz stanowisko z dwoma ramionami SO-101,
które sortuje odpady według materiału. Projekt z hackathonu Alien Bazaar 2026 w Warszawie, 4. miejsce na 20 zespołów.

</div>

## Co to jest

Operator ma na sobie okulary Snap Spectacles. Łączy w powietrzu kciuk z palcem wskazującym i przesuwa rękę, a chwytak
ramienia przesuwa się razem z nią. Dotknięcie kciuka innym palcem obraca chwytak, pochyla go albo otwiera i zamyka.
Obraz z kamery nad stołem wisi w okularach jako okno, które można przestawić. Dłoń odwrócona do góry otwiera menu.

| | |
|---|---|
| **Sterowanie przez okulary** | Program w okularach wysyła położenie obu dłoni do komputera Mac. Komputer zamienia gesty na ruch ramienia **reBot B601-RS**: sześć osi i chwytak, silniki RobStride na magistrali CAN. Kinematyka odwrotna planuje każdy krok, a ograniczenia prędkości i obciążenia go pilnują. Ten sam program sterował wcześniej dwoma ramionami SO-101. |
| **Stanowisko do sortowania** | Dwa ramiona **SO-101** stoją naprzeciw siebie, między nimi jest wspólne pole odbioru. Sortują odpady do pojemników `plastic`, `paper` i `metal`, a wszystko, co niepewne, trafia do `mixed`. Do tego kamera nad stołem, klasyfikator materiału, model całego stanowiska w MuJoCo i otwarte API dla robotów innych zespołów. |

| Widok z okularów | Na stole |
|:---:|:---:|
| <img src="docs/assets/glasses.gif" alt="Widok z wnętrza okularów" width="400"> | <img src="docs/assets/arm.gif" alt="Osoba w okularach porusza rękami, obok dwa ramiona SO-101" width="400"> |

Oba nagrania powstały na wydarzeniu 27 września 2026.

## Gesty

| Gest | Co robi ramię |
|---|---|
| **Kciuk i palec wskazujący**, potem ruch ręki | Chwytak podąża za ręką w trzech wymiarach, od miejsca, w którym był w chwili złączenia palców. |
| **Kciuk i palec środkowy**, potem ruch w bok | Chwytak obraca się wokół pionu, 5 stopni na centymetr. |
| **Kciuk i palec serdeczny**, potem ruch w bok | Chwytak pochyla się między poziomem a pionem, 5 stopni na centymetr. |
| **Kciuk i mały palec**, potem ruch w bok | Chwytak zamyka się przy ruchu w prawo i otwiera przy ruchu w lewo. |
| **Dłoń do góry** | Menu: włączenie ramienia, parkowanie, wyjście. |

## Jak to działa

- **Sprzęgło.** Złączenie palców włącza śledzenie. Ramię przesuwa się o tyle, o ile przesunęła się ręka, a po rozłączeniu palców zostaje na miejscu.
- **Równy ruch.** Dane o dłoniach przychodzą paczkami, mniej więcej po trzy na 100 ms. Bufor odtwarza je według zegara okularów.
- **Najpierw położenie, potem kąt.** Gdy kąt chwytaka jest trudny do osiągnięcia, ramię nie zbacza z toru.
- **Ograniczenia.** Żaden przegub nie porusza się szybciej niż 20 stopni na sekundę, a model grawitacji liczy moment każdego przegubu przed ruchem i odrzuca krok, który przekracza próg.
- **Błąd zatrzymuje ramię, ale go nie puszcza.** Silniki wyłącza dopiero parkowanie albo drugie Ctrl+C.

Pełny opis, instrukcja uruchomienia i lista tego, co poszło nie tak na prawdziwym ramieniu, są w [README po angielsku](README.md) i w katalogu [docs](docs).

## Testy i symulacja

```bash
uv sync --extra simulation --group dev
uv run python scripts/bootstrap_model.py    # model ramienia z MuJoCo Menagerie, około 7 MB
uv run python -m pytest tests/ -q           # 476 testów
uv run trashdrop sim                        # pełne sortowanie dwoma ramionami w symulacji
```

## Zespół

Oleh Kropyva (kierownik zespołu), Dmytro Verheles, Ihor Paukov, Valerii Prykhodzhenko i Vlad Mitrofanov.
Na wydarzeniu pomagał też Maksym Dvirnyi z zespołu Calm Angels.

Zespół pracował na jednym komputerze, MacBooku Dmytra, bo do niego były podłączone ramiona. Dlatego wszystkie commity
sprzed grudnia 2026 są podpisane jego nazwą. To repozytorium jest pełną kopią
[dtecx/trashdrop](https://github.com/dtecx/trashdrop) razem z historią, za jego zgodą. Nagrania, opis konstrukcji
i zmiany po wydarzeniu dodałem w tej kopii.

Kod nie ma jeszcze licencji, więc przed użyciem napisz: `mail@kropyva.com`.
