<div align="center">

[English](README.md) | **Polski**

<img src="docs/assets/banner.webp" alt="TrashDrop: ręka widziana przez okulary Snap Spectacles i ramiona robotów, które za nią podążają" width="840">

[![CI](https://github.com/hapole0n/trashdrop/actions/workflows/ci.yml/badge.svg)](https://github.com/hapole0n/trashdrop/actions/workflows/ci.yml)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-7F3E99?style=flat-square&logo=python&logoColor=white&labelColor=111111)
![Snap Spectacles](https://img.shields.io/badge/Snap%20Spectacles-2024-7F3E99?style=flat-square&logo=snapchat&logoColor=white&labelColor=111111)
![MuJoCo](https://img.shields.io/badge/sim-MuJoCo-7F3E99?style=flat-square&labelColor=111111)

</div>

**Łączysz palce w powietrzu, a ramię robota podąża za ręką.** Zakładasz okulary Snap Spectacles, łączysz kciuk z palcem
wskazującym i przesuwasz rękę, a chwytak ramienia przesuwa się razem z nią. Ten sam program sterował najpierw dwoma małymi
ramionami SO-101, a potem większym, sześcioosiowym reBot B601-RS. Dwa małe ramiona potrafią też pracować bez człowieka:
kamera znajduje odpady, klasyfikator rozpoznaje materiał, a ramiona je sortują, plastik i metal na lewo, papier na prawo.

Zbudowaliśmy to w pięć osób na hackathon Alien Bazaar w Warszawie (25-27 września 2026) i zajęliśmy **4. miejsce na 20 zespołów**.

## Widok z okularów

<div align="center">
<img src="docs/assets/glasses.webp" alt="Widok z wnętrza okularów: palce się łączą, a ramię na obrazie z kamery się porusza" width="636">
</div>

To widzi osoba w okularach. Jasny prostokąt u góry to nasza kamera nad stołem, pokazana w okularach jako okno zawieszone
w powietrzu, dlatego rękę i ramię widać na jednym obrazie w tej samej chwili. Żółte światło między palcami oznacza, że są
złączone. Napis przy nadgarstku mówi, co robi ramię: `FREE` (wolne), `DRAGGING` (podąża) albo `BLOCKED` (zablokowane)
z podanym powodem, na przykład stół albo drugie ramię.

<div align="center">
<img src="docs/assets/arms.webp" alt="Kolega z zespołu w okularach, chwytak SO-101 obok pudełka i oba ramiona na stole" width="840">
</div>

Ten sam dzień z zewnątrz: kolega z zespołu w okularach, chwytak obok pudełka i oba ramiona SO-101.

<div align="center">
<img src="docs/assets/build.webp" alt="Stół z trzema ramionami i okularami, reBot B601, jego rozpakowanie i podłączanie zasilania 48 V" width="840">
</div>

Nasz stół: reBot z zasilaczem 48 V, dwa ramiona SO-101, okulary na laptopie i arkusz ze znacznikami, według którego
kalibruje się kamerę. Niżej reBot wychodzi z pudełka i dostaje zasilanie.

## Gesty

Sterować może dowolna ręka. Po rozłączeniu palców ramię zostaje tam, gdzie jest.

| Gest | Co robi reBot |
|---|---|
| **Kciuk i palec wskazujący**, potem ruch ręki | Chwytak podąża w trzech wymiarach od miejsca, w którym był w chwili złączenia palców. Aby sięgnąć dalej, złącz palce jeszcze raz. |
| **Kciuk i palec środkowy**, potem ruch w bok | Chwytak obraca się wokół pionu, 5° na centymetr |
| **Kciuk i palec serdeczny**, potem ruch w bok | Chwytak pochyla się między poziomem a pionem, 5° na centymetr |
| **Kciuk i mały palec**, potem ruch w bok | W prawo chwytak się zamyka, w lewo otwiera, jedna dziesiąta zakresu na centymetr |
| **Dłoń do góry** | Otwiera się menu: włączenie ramienia, parkowanie, wyjście |

Kalibracji nie ma. „Do przodu” to kierunek, w którym patrzysz w chwili złączenia palców.

## Wyniki

| Co | Wynik | Skąd |
|---|---|---|
| Hackathon | 4. miejsce na 20 zespołów | Alien Bazaar 2026 |
| Sortowanie w symulacji, 30 losowych układów | 90 z 90 przedmiotów we właściwym pojemniku | `tools/measure.py` |
| Największy skok ręki między dwoma krokami sterowania, 50 razy na sekundę | 5,3 cm bez bufora odtwarzania, 1,1 cm z buforem | `tools/measure.py` |
| Koszt bufora | opóźnienie względem ręki rośnie z 80 do 120 ms | `tools/measure.py` |
| Materiał ze zdjęcia, 17 przedmiotów, których model nie widział | 98 % przedmiotów rozpoznanych, 74 % klatek posortowanych bez żadnej pomyłki | nasze zdjęcia, wrzesień 2026 |
| Testy automatyczne | 486 | `pytest` |

Wiersze z `tools/measure.py` są zapisane w pliku [results.json](results.json). Wiersz o klasyfikatorze to ocena
zespołu z 24 września: próg dobrano na tych samych 17 przedmiotach, więc z nowymi odpadami będzie gorzej. Zdjęć nie ma
w repozytorium, dlatego tego pomiaru nie powtórzyłem.

## Jak to działa

```mermaid
flowchart LR
    glasses["Snap Spectacles<br/>śledzenie dłoni, menu<br/>okno z obrazem kamery"]
    webcam["Kamera nad stołem"]
    subgraph mac["Mac, trashdrop web"]
        bridge["Odbiór danych o dłoniach<br/>bufor odtwarzania, gesty"]
        stream["Obraz z kamery"]
        ctl["Sterowanie ramieniem, 30 Hz<br/>kinematyka, 20°/s, limit obciążenia"]
        page["Strona, port 8000"]
    end
    arm["reBot B601-RS<br/>7 silników RobStride, 48 V"]

    glasses <-->|"dłonie i stan<br/>WebSocket przez USB"| bridge
    glasses <-->|"obraz"| stream
    webcam --> stream
    stream --> page
    bridge --> ctl
    ctl -->|"CAN 1 Mbit/s"| arm
```

- **Złap i puść.** Złączone palce łapią chwytak, który przesuwa się potem o tyle, o ile przesunęła się ręka. Można puścić,
  cofnąć rękę i złapać jeszcze raz, więc ogranicza nas tylko zasięg ramienia.
- **Najpierw położenie, potem kąt.** Kinematyka odwrotna to tłumiona metoda najmniejszych kwadratów na modelu producenta.
  Kąt chwytaka korzysta tylko z tej swobody, którą zostawia położenie, więc trudny kąt nie ściąga chwytaka z toru.
- **Dwa ograniczenia.** Żaden przegub nie obraca się szybciej niż 20° na sekundę, a cały krok jest skalowany razem, żeby
  tor pozostał prosty. Model grawitacji przewiduje moment każdego przegubu. Krok, który obciążyłby przeguby 1-3 powyżej
  9 Nm, jest odrzucany albo prowadzony wzdłuż granicy.
- **Błąd zatrzymuje ramię, ale go nie puszcza.** Spóźniona odpowiedź na CAN albo przegub, który nie nadąża, zatrzymują
  ruch, a silniki dalej trzymają. Wyłącza je dopiero parkowanie albo drugie Ctrl+C.

### Skąd wziął się płynny ruch

Okulary wysyłają położenie dłoni 30 razy na sekundę, ale wiadomości docierały do komputera po trzy naraz, co 100 ms.
Ramię, które jedzie do najnowszej wiadomości, skacze, czeka i znowu skacze. Dlatego program trzyma ostatnie wiadomości,
odczytuje czas zapisany w nich przez okulary i odtwarza je z opóźnieniem około 100 ms, licząc położenie między dwiema
sąsiednimi. Kiedy wiadomości przychodzą na czas, opóźnienie samo maleje do jednej klatki.

<div align="center">
<img src="docs/assets/bunches.png" alt="Wykres: najnowsza wiadomość zmienia się skokami, odtwarzana ręka porusza się po gładkiej krzywej" width="760">
</div>

Na wykresie ten sam ruch ręki trafia do prawdziwej klasy `Hands` z pliku [trashdrop/spectacles.py](trashdrop/spectacles.py),
raz odczytany z najnowszej wiadomości, raz odtworzony. Ruch jest wyliczony, a sposób, w jaki wiadomości przychodzą
paczkami, odpowiada naszym nagraniom.

## Stanowisko do sortowania

<div align="center">
<img src="docs/assets/cell.webp" alt="Model stanowiska w MuJoCo: dwa ramiona biorą trzy przedmioty ze środka i wrzucają je do pojemników" width="840">
</div>

Model stanowiska w MuJoCo, trzy razy szybciej niż w rzeczywistości. Po lewej dwa ramiona, po prawej kamera nad stołem
i znalezione przedmioty. Przedmiot jest puszczany tam, gdzie naprawdę jest chwytak, a o tym, gdzie spadnie, decyduje
fizyka. Wynik odczytujemy z jego końcowego położenia.

Symulacja dowodzi, że ramiona sięgają do każdego pojemnika, że we wspólnym polu pracuje naraz tylko jedno i że wynik
pochodzi z fizyki. **Nie** dowodzi chwytania, bo złapany przedmiot jest przyczepiany do chwytaka, ani rozpoznawania, bo
w symulacji przedmioty odróżnia kolor. Na prawdziwym stole chwyt liczy się dopiero wtedy, gdy kamera widzi potem puste pole.

Roboty innych zespołów mogły dostarczać odpady przez [otwarty interfejs HTTP](docs/API.md), który nie wymaga niczego
poza Pythonem.

## Co poszło nie tak i co zmieniliśmy

Lista pochodzi z opisów commitów z września 2026. Liczby w wierszach o ramieniu reBot pochodzą z jego zapisów sterowania
z 27 września, pozostałe z opisów commitów.

| Co zobaczyliśmy | Dlaczego | Co zmieniliśmy |
|---|---|---|
| reBot upadł na stół (27.09, 14:55) | Jeden odczyt położenia przekroczył czas, a obsługa błędu wyłączyła wszystkie siedem silników | Błąd zatrzymuje ramię i trzyma je, żaden odczyt nie czeka na odpowiedź |
| Upadł znowu 25 minut później | Przy wysięgu 60 cm przegub 2 przez 205 sekund trzymał 10-13 Nm, aż zadziałało jego zabezpieczenie. Silnik ma moment znamionowy 11 Nm | Limit obciążenia z modelu grawitacji i zapis temperatury silników |
| „Rusza się, ale bardzo krzywo” | 77 % kroków sterowania przy przeciąganiu kończyło się odmową, tylko 14 % poruszało ramię | Jeden mały krok w stronę ręki w każdym takcie. Na tym samym nagraniu ramię rusza się w 96 % kroków |
| „Jakoś szarpie” | Wiadomości przychodziły po trzy naraz | Bufor odtwarzania opisany wyżej |
| Ramię odchylało się do tyłu, zamiast sięgać do przodu | Ręka ze złączonymi palcami jest lekko uniesiona, a chwytak kopiował jej pochylenie | Pochylenie ma własny gest, położenie jest ważniejsze |
| Chwytak zamknął się obok paczki papierosów | Jeden piksel maski miał 4 mm, a dwa nierówne piksele wyglądały jak nakrętka butelki | Przed planowaniem obrys jest wyznaczany ponownie, 1,4 mm na piksel |
| Zgnieciony przedmiot wracał w chwytaku | Prawie zamknięty chwytak program uznawał za pusty | Chwytak zawsze otwiera się w miejscu zrzutu, a potem kamera sprawdza pole |
| Stojąca butelka zamiast się przewrócić, przesuwała się | Pchnięta poniżej 11-16 cm tylko się przesuwa, a palce sięgają 9 cm | Pchanie usunęliśmy tego samego dnia |
| Pierwsza butelka spadła między ramiona | Znak kąta obrotu podstawy był odwrotny | Poprawiony, a test sprawdza stronę na modelu, nie znak |
| Popołudnie ustawiania kamery nic nie dało | Ustawienia trafiały do kamery USB, a obraz pochodził z laptopa | Program na chwilę przybliża obraz kamery i wybiera ten strumień, który się przybliżył |
| Okulary straciły połączenie z komputerem | Mac przeszedł do innej sieci Wi-Fi | Połączenie idzie przez kabel USB |
| Symulacja zawsze dawała wynik 5 z 5 | Program sam przenosił przedmioty do pojemnika | Przedmioty spadają z miejsca, w którym jest chwytak |

Znalezione przy przygotowaniu tej wersji: uruchomiłem symulację na 30 losowych układach i ramiona 15 razy chybiły, a 4 z
90 przedmiotów zostały na stole. Jeden stały układ zawsze działał, więc nikt tego nie zauważył. Kąt przedmiotu był
odczytywany z obrazu z odwrotnym znakiem, nadgarstek obracał się razem z ramieniem zamiast przeciwnie, a całkiem otwarty
chwytak zahaczał o drugie ramię. Stały palec opuszczał się też na przedmiot zamiast obok niego. To poprawiłem ze względu
na geometrię, nie na wynik: gdy został tylko ten błąd, dwa układy, które wcześniej się nie udawały (10 i 22), ramiona
posortowały bez chybienia. Po wszystkich czterech poprawkach chybień jest 0, a we właściwym pojemniku ląduje 90 z 90
przedmiotów. Oba przebiegi są w [results.json](results.json). Prawdziwe ramiona używają innego kodu i te błędy ich nie dotyczyły.

## Uruchomienie

Symulacja nie wymaga sprzętu. Zainstaluj [uv](https://docs.astral.sh/uv/), a potem:

```bash
git clone https://github.com/hapole0n/trashdrop && cd trashdrop
uv sync --extra simulation --group dev
uv run python scripts/bootstrap_model.py    # model SO-ARM100 z MuJoCo Menagerie, około 7 MB
uv run trashdrop sim                        # dwa ramiona sortują trzy przedmioty, film trafia do out/
uv run python -m pytest tests/ -q           # testy
uv run python tools/measure.py --only playout
```

Na Linuksie bez ekranu poprzedź polecenia zmienną `MUJOCO_GL=egl`. Bez karty graficznej film zajął około 4 minut czasu
procesora i ponad 2 GB pamięci, szybciej działa `uv run trashdrop sim --no-video`. Strona stanowiska działa bez
ramion i kamery tylko wtedy, gdy w `out/` są zapisane zdjęcia, opis jest w [docs/COMMANDS.md](docs/COMMANDS.md).

<details>
<summary><b>Z okularami i prawdziwym ramieniem reBot</b></summary>

Potrzebne są okulary Snap Spectacles (2024) na kablu USB, `adb` na ścieżce `PATH` i
[Lens Studio 5.15.4](https://ar.snap.com/lens-studio) z otwartym projektem `spectacles/spectacles/`. Prawdziwe ramię
wymaga też [reBot SDK](https://github.com/Seeed-Projects/reBotArm_control_py) firmy Seeed we własnym środowisku
Python 3.11, a adapter CAN na macOS biblioteki MacCAN PCBUSB. Jeśli leżą gdzie indziej niż w `trashdrop/b601_motor.py`,
ustaw `TRASHDROP_B601_SDK` i `TRASHDROP_B601_PCBUSB`.

```bash
uv sync --inexact --extra rig                 # kamera, strona, połączenie z okularami
uv run trashdrop web --b601 --dry-run --open  # tylko okulary i obraz, ramię się nie rusza
uv run trashdrop web --b601 --open            # prawdziwe ramię
```

W Lens Studio naciśnij **Preview Lens**, na stronie **Enter Spectacles UI**, potem odwróć dłoń do góry i naciśnij **B601**.

> [!WARNING]
> Za pierwszym razem stój przy wyłączniku 48 V. Ramię nie wykrywa kolizji i nie ma ograniczonego obszaru pracy, przed
> uderzeniem w stół chroni je tylko operator. **NEUTRAL** powoli odprowadza je do pozycji spoczynkowej i wyłącza silniki.
> Pierwsze Ctrl+C zatrzymuje ramię, drugie wyłącza silniki: podeprzyj ramię, zanim je naciśniesz.

</details>

Nasze polecenia dla ramion SO-101, kamer, klasyfikatora i zdjęć są w [docs/COMMANDS.md](docs/COMMANDS.md).

## Struktura

| Ścieżka | Co tam jest |
|---|---|
| `trashdrop/b601*.py` | reBot: zamiana gestów na ruch, sterownik silników z ograniczeniami, połączenie z okularami |
| `trashdrop/spectacles.py` | wiadomości o dłoniach, bufor odtwarzania, sterowanie dwoma ramionami SO-101 |
| `spectacles/spectacles/` | program w okularach, projekt Lens Studio w TypeScripcie |
| `trashdrop/web/` | strona stanowiska, obraz z kamery, sortowanie automatyczne |
| `trashdrop/perception/`, `training/` | szukanie przedmiotów, planowanie chwytu, klasyfikator (CLIP i mała głowica, ONNX) |
| `trashdrop/simulator.py`, `station.py` | stanowisko w MuJoCo i wszystkie jego wymiary |
| `tools/` | pomiary i obrazki z tej strony |

Dalsza lektura, po angielsku: [konstrukcja i niezmienniki](docs/DESIGN.md), [okulary w szczegółach](docs/SPECTACLES.md),
[chwytanie](docs/GRASPING.md), [kalibracja](docs/CALIBRATION.md), [kamera](docs/CAMERA.md), [zbiór zdjęć](docs/DATASET.md),
[dlaczego bez wyuczonego sterowania](docs/APPROACH.md), [układ i osie](docs/ARCHITECTURE.md).

## Ograniczenia

- Sterowanie ramieniem reBot sprawdziliśmy sami, na jednym ramieniu, w jedno popołudnie. Dokładności ruchu nie zmierzono.
- Kolizje nie są wykrywane. Limit obciążenia chroni silniki, a nie stół i ludzi.
- Prawdziwe ramię działało tylko z macOS. CI sprawdza symulację i logikę na Linuksie, bez sprzętu.
- Sortowanie było dostrojone do jednego stołu i jednej kamery. Skuteczności nie zapisano.

## Zespół

<div align="center">
<img src="docs/assets/people.webp" alt="Zespół z humanoidem innego zespołu, wszystkie zespoły z flagami, zespół przy swoim stole" width="840">
</div>

Oleh Kropyva (kapitan), Dmytro Verheles, Ihor Paukov, Valerii Prykhodzhenko, Vladyslav Mytrofanov. Na wydarzeniu
pomagał nam kolega z zespołu Calm Angels.

**Kto co zrobił.** Prawie wszystkie commity są autorstwa Dmytra Verhelesa (`dtecx`): 120 ze 126 sprzed tej wersji.
Pozostałe sześć jest moich, z grudnia 2026: dokumentacja, nagrania i CI. Moja część na hackathonie to okulary Spectacles
oraz składanie i strojenie ramion. To repozytorium jest kopią [dtecx/trashdrop](https://github.com/dtecx/trashdrop)
razem z historią, a Dmytro się na nią zgodził.

<div align="center">
<img src="docs/assets/humanoid.webp" alt="Dwa cudze roboty humanoidalne na wydarzeniu: jeden w ogrodzie, biały w środku" width="840">
<br><sub>Nie nasze: humanoid innego zespołu w ogrodzie (27 września) i biały robot X-kom (26 września).</sub>
</div>

## Licencja i podziękowania

Kod nie ma jeszcze licencji, więc przed użyciem zapytaj zespół: `mail@kropyva.com`. Zdjęcia i nagrania należą do
zespołu, wszystkie prawa zastrzeżone. Czcionki w `tools/style/fonts` są na licencji SIL Open Font License.

Dziękujemy firmie [Seeed Studio](https://wiki.seeedstudio.com/rebot_b601_rs_getting_started/) za reBota i jego SDK,
[TheRobotStudio](https://github.com/TheRobotStudio/SO-ARM100) za SO-101,
[MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie) za jego model,
[pinocchio](https://github.com/stack-of-tasks/pinocchio) za kinematykę, a firmie Snap za Interaction Kit.
