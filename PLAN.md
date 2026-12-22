# PLAN.md — Auto-Science Studio v2

Plan przebudowy pipeline'u „skrypt JSON → zsynchronizowany film naukowy".
Dokument jest pisany tak, żeby słabszy model (Sonnet) mógł go wykonać krok po kroku
bez zgadywania. Kod, nazwy plików i pól są po angielsku; opis po polsku.

**Jak pracować z tym plikiem**

1. Przeczytaj całość raz. Potem rób **jeden kamień milowy naraz**, w kolejności M0 → M7.
2. Po każdym kamieniu: uruchom jego „Test akceptacji", odhacz go w sekcji 9, zapisz w sekcji 10
   wszystko, co odbiega od planu (jedna-dwie linijki), zrób commit.
3. Nie zmieniaj kontraktów z sekcji 3 i 4 bez zapisania zmiany w sekcji 10.
4. Jeśli ten sam błąd nie ustępuje po 2 próbach naprawy: zatrzymaj się, opisz w sekcji 10
   co próbowałeś, i zapytaj użytkownika. Nie obchodź problemu atrapą.
5. Dokumenty z paczki Gemini zostały usunięte lub przeniesione do `docs/`; nie są specyfikacją.

---

## 1. Cel i zasady produktu

Cel: z pliku `script.json` i nagrania głosu powstaje pionowy short (1080×1920, 30 fps, 40–85 s; 110–230 słów),
który nie wygląda jak automat. Long-form jest poza zakresem tego planu.

Zasady, których kod ma pilnować sam:

- **Obraz jest dowodem.** Każdy blok pokazuje konkretną rzecz, o której mowa. Zero generycznego stocku.
- **Każde twierdzenie ma źródło i cytat.** Bez tego build się nie uruchamia.
- **Brak assetu = błąd.** Żadnych plansz zastępczych w finalnym renderze.
- **Licencja i autor każdego obrazu są zapisane** i trafiają do kadru oraz do opisu filmu.
- **Cięcia i wejścia grafik trafiają w słowa**, nie w równe odstępy.
- **Głos:** docelowo własny głos użytkownika. Pipeline nie zakłada żadnego konkretnego TTS.
- **Tematy i struktura są własne.** Nie odtwarzamy filmów jednego twórcy; `CHANNEL_BLUEPRINT_DOKTOR.md`
  to wyłącznie notatka o formacie wizualnym.

## 2. Co zastano (stan paczki od Gemini)

Fakty sprawdzone, nie domysły:

- `build_video.py` nie parsuje się: `from src.1_fetch_assets import ...` to `SyntaxError`
  (nazwa modułu nie może zaczynać się od cyfry).
- `src/2_align_audio.py` dzieli bloki proporcjonalnie do liczby słów, nie dopasowuje tekstu do nagrania.
- `src/1_fetch_assets.py` bierze pierwszy wynik wyszukiwania Wikimedia, nie czyta licencji,
  a przy każdym błędzie rysuje planszę zastępczą.
- Zrzuty stron Science/Nature przez Playwright: te strony blokują automaty; do usunięcia.
- `remotion/src/Root.tsx`: `defaultProps` nie pasują do propsów komponentu; napisy dzielone sztywno po 3 słowa;
  `TalkingHeadPiP` odtwarza wideo od zera w każdym bloku.
- Przykładowy skrypt o aksolotlu ma błędy merytoryczne (sekcja 8).

## 3. Architektura docelowa

### 3.1 Układ katalogów

```text
auto-science-studio/
├── PLAN.md  CLAUDE.md  README.md
├── build_video.py                 # CLI: jedyne wejście
├── requirements.txt  .gitignore
├── schemas/script.schema.json     # schema v2 (sekcja 4.1)
├── studio/                        # pakiet Pythona (zastępuje src/)
│   ├── config.py                  # ścieżki, stałe, paleta
│   ├── script.py                  # wczytanie + walidacja schema + reguły (4.1)
│   ├── lint.py                    # zakazane słowa/konstrukcje, limity długości
│   ├── verify.py                  # sprawdzenie cytatów ze źródłami (M5)
│   ├── sources/wikimedia.py       # pobranie po DOKŁADNYM tytule pliku + licencja
│   ├── sources/europepmc.py       # ryciny i pełny tekst prac open access
│   ├── assets.py                  # orkiestracja pobierania, cutout, cache
│   ├── credits.py                 # credits.json, podpisy, description.txt
│   ├── align.py                   # głos → czasy słów → bloki i cue (4.3)
│   ├── audio.py                   # normalizacja głośności, sfx, miks
│   ├── timeline.py                # budowa timeline.json (4.2)
│   └── find_assets.py             # narzędzie pomocnicze: kandydaci na obrazy
├── tests/                         # pytest
├── prompts/                       # prompty do researchu, skryptu, recenzji
├── episodes/
│   └── axolotl/
│       ├── fact_sheet.md
│       ├── script.json            # WEJŚCIE (pisze człowiek/model)
│       ├── voiceover.wav|mp3      # WEJŚCIE (opcjonalne; bez niego podgląd niemy)
│       ├── manual/                # WEJŚCIE: pliki dodane ręcznie
│       ├── assets/                # WYJŚCIE pobierania (cache)
│       ├── credits.json           # WYJŚCIE
│       ├── timeline.json          # WYJŚCIE: kontrakt Python → Remotion
│       ├── review.md              # WYJŚCIE weryfikacji
│       └── output/                # final_short.mp4, description.txt, stills/
└── remotion/
    ├── package.json (wersje przypięte)  remotion.config.ts  tsconfig.json
    └── src/
        ├── index.ts  Root.tsx  types.ts  theme.ts
        ├── Episode.tsx            # główna kompozycja
        └── components/ (Background, Photo, Cutout, PaperFigure, QuoteCard,
                          Chart, TitleCard, Annotation, Captions, CreditLine)
```

Zasada podziału: **Python decyduje o wszystkim, co zależy od czasu i danych** (co, kiedy, skąd).
**Remotion tylko rysuje** to, co dostanie w `timeline.json`. Remotion nie czyta `script.json`.

### 3.2 Przepływ

```text
script.json ──► script.py (schema+reguły) ──► lint.py ──► verify.py
                                                   │
                         assets.py ◄───────────────┘
                 (wikimedia / europepmc / manual / cutout) ──► credits.json
                                                   │
voiceover ──► audio.py (loudnorm) ──► align.py ──► timeline.py ──► timeline.json
                                                                       │
                                     remotion render ◄─────────────────┘
                                             │
                          output/final_short.mp4 + description.txt
```

### 3.3 CLI

```bash
python build_video.py --episode axolotl            # pełny build
python build_video.py --episode axolotl --draft    # pomija bramkę weryfikacji, znak wodny DRAFT
python build_video.py --episode axolotl --stage validate|assets|align|timeline|render
python build_video.py --episode axolotl --stills 0,3.5,12   # klatki PNG w sekundach, bez renderu wideo
python -m studio.find_assets "Ambystoma mexicanum" --n 8    # kandydaci z licencjami
```

Kod wyjścia ≠ 0 i czytelny komunikat przy każdym błędzie. Żadnego cichego `except Exception: fallback`.

## 4. Kontrakty danych

### 4.1 `script.json` (schema v2)

> **Od v5 etap 4 (2026-12-15):** odcinek to `episode.json` (meta z `domain` i `format`, wspólne `sources`
> po id, kolejność `chapters`) + `chapters/<id>/script.json` z samymi `blocks` (numeracja od 1 w rozdziale).
> Schematy: `schemas/episode.schema.json`, `schemas/chapter_script.schema.json`. Opis poniżej to dawny
> kształt jednego pliku; reguły bloków i twierdzeń obowiązują bez zmian (wpis w §10).

```json
{
  "meta": {
    "slug": "axolotl",
    "title": "The salamander that regrows its brain",
    "format": "short",
    "language": "en",
    "reviewed": false
  },
  "sources": [
    {
      "id": "nowoshilow2018",
      "citation": "Nowoshilow et al., Nature 554, 50–55 (2018)",
      "doi": "10.1038/nature25458",
      "url": "https://doi.org/10.1038/nature25458",
      "pmcid": null,
      "open_access": false
    }
  ],
  "blocks": [
    {
      "id": 1,
      "chapter": "Cold open",
      "narration": "Spoken text for this block.",
      "claims": [
        {
          "text": "The axolotl genome is about 32 billion base pairs.",
          "source_id": "nowoshilow2018",
          "quote": "exact sentence copied from the source"
        }
      ],
      "visual": {
        "type": "commons_photo",
        "target": "File:Ambystoma mexicanum 1.jpg",
        "focus": {"x": 0.62, "y": 0.40, "zoom": 1.35},
        "motion": "push_in"
      },
      "on_screen_text": "32 BILLION BASE PAIRS",
      "cues": [
        {"anchor": "32 billion", "action": "show_text"},
        {"anchor": "32 billion", "action": "sfx", "name": "hit"}
      ]
    }
  ]
}
```

Typy `visual.type` i znaczenie `target`:

| type | target | uwagi |
|---|---|---|
| `commons_photo` | dokładny tytuł `File:...` z Wikimedia Commons | nigdy zapytanie wyszukiwania |
| `cutout` | jak wyżej | tło usuwane `rembg`, biały obrys |
| `paper_figure` | `PMC12345678/nazwa-pliku-ryciny.jpg` | tylko prace open access z licencją CC BY/CC0 |
| `quote_card` | `source_id` | plansza rysowana w Remotion: cytat + cytowanie; zastępuje zrzuty stron |
| `chart` | — | dane w `visual.chart` (niżej) |
| `title_card` | — | tekst z `on_screen_text` |
| `manual` | ścieżka względem `episodes/<slug>/manual/` | wymaga `visual.credit` i `visual.license` |

`visual.chart`: `{"kind": "bar"|"line"|"stat", "unit": "per km²", "points": [{"label": "1998", "value": 6000}], "source_id": "..."}`.
`visual.motion`: `push_in | pull_out | pan_left | pan_right | static` (domyślnie wybiera `timeline.py`, patrz M6).
`cues[].action`: `show_text | sfx | annotate | reveal` (`reveal` uruchamia główną animację kadru: zakreślacz
na karcie cytatu, rysowanie wykresu, licznik). Dla `annotate`: `{"shape": "arrow"|"circle"|"underline", "x": 0-1, "y": 0-1, "label": "gills"}`.
`sfx.name`: `hit | pop | whoosh`.
Dodatkowe pola `visual`: `crop` `{x,y,w,h}` w ułamkach obrazu (wycięcie panelu z ryciny), a dla `quote_card`:
`quote` (tekst na karcie, musi być częścią cytatu z `claims` tego bloku) i `highlight` (fraza do zakreślenia).

Reguły walidacji poza JSON Schema (w `script.py`, każda z testem):

1. `blocks[].id` unikalne i rosnące od 1.
2. Każdy `claims[].source_id` i `chart.source_id` istnieje w `sources`.
3. Każdy blok ma ≥1 claim **albo** `"claims": []` razem z `"no_claim_reason": "transition|joke|question"`.
4. `cues[].anchor` jest dosłownym podciągiem `narration` (porównanie bez wielkości liter).
5. `on_screen_text` ≤ 6 słów.
6. Short: łącznie 110–170 słów narracji, 6–12 bloków. Poza zakresem = błąd.
7. Maks. 3 cue typu `sfx` w całym shorcie.
8. Każda liczba w `on_screen_text` i w `chart.points` występuje w którymś `claims[].quote` lub `claims[].text` tego bloku.
9. `commons_photo`/`cutout`: `target` zaczyna się od `File:`.

#### 4.1a Wideo i sceny rysowane (dodane 2026-12-10)

Zdjęcia same nie wystarczą. Każdy short powinien mieć co najmniej jeden blok z prawdziwym nagraniem
i jeden ze sceną rysowaną, jeśli materiał istnieje.

- `visual.type: "paper_video"`, `target: "PMC123/Plik.wmv"` — film z materiałów dodatkowych pracy
  open access (ten sam ZIP Europe PMC co ryciny; licencja sprawdzana tak samo). `studio.find_assets
  --figures PMCID` pokazuje pliki w archiwum.
- `visual.type: "manual"` z plikiem wideo w `manual/` — własne nagranie użytkownika (`credit`, `license` wymagane).
- Oba wymagają `visual.segments`: `[{"start": s, "end": s}, {"start": s, "end": s, "anchor": "słowa"}]`.
  Pierwszy segment startuje z blokiem, każdy następny wchodzi na słowach `anchor`. Segment krótszy niż
  czas na ekranie jest zwalniany, najwyżej do 0,4×; poniżej tego build kończy się błędem.
- Adnotacje na wideo żyją ok. 1,3 s i znikają przy cięciu (obiekt się rusza). Pozycję ustaw na klatce
  z chwili cue (`--stills`), nie zgadując.
- `visual.type: "scene"`, `target: "<nazwa>"` — animacja rysowana w kodzie: komponent w
  `remotion/src/scenes/`, zarejestrowany w `scenes/index.ts`. Dostaje `frames`, `steps` (klatki kolejnych
  cue `reveal` bloku) i `caption` (cytowania claimów). Musi pokazywać napis „Schematic". Blok ze sceną
  musi mieć claim. Walidator odrzuca nazwę spoza rejestru.
- W `timeline.json`: wideo ma `type: "video"`, `segments: [{at_ms, from_ms, rate}]`, `label`, `figure`;
  scena ma `type: "scene"`, `scene`, `caption`.
- Nie używaj generowanego wideo (Higgsfield itp.) do pokazywania zwierząt, eksperymentów ani danych.

#### 4.1c Plan ujęć w `script.json` (2026-12-15)

- Każde ujęcie (`visual` i każdy element `shots`) ma `job`: `identify` (pokazuje rzecz, o której mowa), `prove`
  (dowód), `consequence` (skutek), `question` (trzyma pytanie), `mood` (nastrój; najwyżej co szóste ujęcie, nigdy
  pierwsze). Każde ujęcie po cięciu ma `why`: co widz w tej chwili chce zobaczyć.
- Zdjęcie domyślnie stoi (`motion: static`). `push_in`/`pull_out` wymagają `focus` (szczegół, do którego lub od
  którego jedzie kamera). `punch` (mocny najazd) to jedno zaskoczenie odcinka: najwyżej `config.MAX_PUNCH`.
- To przejściowy stan starego potoku blokowego. Docelowo plan ujęć przechodzi do `storyboard.json` (4.3).

#### 4.1b Sceny z parametrami (2026-12-11)

- Scena ogólna (wielokrotnego użytku) ma plik `schemas/scenes/<nazwa>.json`: JSON Schema jej `visual.params`.
  Scena z takim plikiem wymaga `params`; scena bez pliku ich nie przyjmuje. Sprawdza to `studio/script.py`.
- Pola sterujące w pliku sceny: `x-steps-per: "<pole>"` (tyle cue `reveal` w czasie ujęcia, ile elementów ma to pole),
  `x-steps-min: n`, `x-mute-captions: true` (napisy lektora znikają na czas ujęcia, bo scena sama pokazuje te słowa).
  Brak wymaganych cue to błąd w `timeline.build`.
- Czas w scenie pochodzi wyłącznie z cue `reveal` zakotwiczonych na słowach. Kolory i kroje tylko z `theme.ts`.
- Dostępne: `kinetic_headline` (`lines: [{text, size: xl|l|m, tone: text|dim|accent}]`, `strike: indeks`),
  `dot_count` (`total`, `highlight`, `title`, `label`, `sublabel`).
- W `timeline.json` scena dostaje dodatkowo `params` (kopię z `script.json`).
- Cue `stamp` (`label` do 12 znaków, `x`, `y` = środek w ułamkach kadru, w strefie `config.STAMP_ZONE`): pieczątka
  wbijana na słowie kotwicy, widoczna do końca ujęcia. Strony napisów, które tylko powtarzają słowa z pieczątki,
  są pomijane. W `timeline.json`: zdarzenie `{at_ms, action: "stamp", label, x, y}`.

### 4.2 `timeline.json` (Python → Remotion)

Wszystkie czasy w **milisekundach od początku filmu**. Remotion przelicza na klatki.

```json
{
  "version": 2,
  "format": "short",
  "fps": 30, "width": 1080, "height": 1920,
  "duration_ms": 58400,
  "draft": true,
  "audio": {"voice": "audio/voice.wav", "music": null},
  "blocks": [
    {
      "id": 1, "start_ms": 0, "end_ms": 6200,
      "visual": {
        "type": "commons_photo",
        "src": "assets/b01.jpg",
        "width": 1920, "height": 1280,
        "focus": {"x": 0.62, "y": 0.40, "zoom": 1.35},
        "motion": "push_in",
        "credit": "Stan Shebs / CC BY-SA 3.0"
      },
      "on_screen_text": "32 BILLION BASE PAIRS",
      "events": [
        {"at_ms": 2140, "action": "show_text"},
        {"at_ms": 2140, "action": "sfx", "src": "audio/sfx/hit.wav"}
      ]
    }
  ],
  "captions": [
    {"start_ms": 120, "end_ms": 900, "words": [
      {"text": "In", "start_ms": 120, "end_ms": 240},
      {"text": "1968,", "start_ms": 240, "end_ms": 900}
    ]}
  ]
}
```

- Ścieżki `src` są względne wobec katalogu odcinka; render dostaje ten katalog jako public dir.
- `captions` to gotowe strony napisów (1–4 słowa, podział po pauzach i interpunkcji), liczone w `timeline.py`.
- `captions[].words[].text` to słowa **ze skryptu** (poprawna pisownia i interpunkcja), z czasami z nagrania.
- `audio.music` to `manual/music.mp3` odcinka znormalizowane do głośności lektora (`audio/music.wav`).
  `audio.speech` to odcinki ciągłej mowy `[[start_ms, end_ms]]` (pauzy krótsze niż 450 ms są sklejane).
  Końcowy dźwięk powstaje w `studio/mix.py` po niemym renderze; `audio.speech` i dźwięk w renderze służą podglądowi.
- Bloki stykają się: `blocks[i].end_ms == blocks[i+1].start_ms`. Ostatni kończy się na `duration_ms`.
- `types.ts` w Remotion ma odwzorowywać ten kształt 1:1. Zmiana tu = zmiana tam w tym samym commicie.

### 4.3 Dopasowanie głosu (`align.py`)

Jedna ścieżka dla każdego źródła głosu (własne nagranie albo TTS):

1. `audio.py`: konwersja do WAV 48 kHz mono, `loudnorm` do −14 LUFS (ffmpeg, dwuprzebiegowo). Wynik: `audio/voice.wav`.
2. `faster-whisper` (model `small`, `device=cpu`, `compute_type=int8`, `word_timestamps=True`, `language` z `meta.language`).
3. Tokeny skryptu i transkrypcji normalizowane: małe litery, bez interpunkcji, liczby zostają jak są.
4. `difflib.SequenceMatcher(autojunk=False)` na listach tokenów. Słowa skryptu w blokach `equal` dostają czasy wprost.
5. Słowa niedopasowane (np. „32 billion" vs „thirty-two billion") dostają czasy z **interpolacji liniowej**
   między sąsiednimi dopasowanymi słowami.
6. Jeśli dopasowanych < 85% słów skryptu: błąd z listą największych dziur (nagranie nie zgadza się ze skryptem).
7. `start_ms` bloku = start jego pierwszego słowa minus 80 ms (nie wcześniej niż koniec poprzedniego słowa);
   pierwszy blok zaczyna się w 0.
8. `cue.anchor` → indeks pierwszego słowa kotwicy w bloku → `at_ms` = start tego słowa.
9. Transkrypcja jest zapisywana obok nagrania (`audio/voice_transcript.json`, klucz: SHA-256 pliku, model, język)
   i używana ponownie; zmiana skryptu dopasowuje się do niej od nowa bez Whispera.
10. Brak pliku głosu: estymator (ok. 150 słów/min, pauza 250 ms między blokami), `draft=true`, `audio.voice=null`.

Test jednostkowy bez Whispera: funkcja dopasowująca przyjmuje gotową listę `{word,start,end}` — testuj ją
na ręcznie zbudowanych danych (pominięte słowo, liczba słownie, powtórzone zdanie).

### 4.4 `storyboard.json` — plan obrazu (timeline v4)

Skrypt mówi, **co** jest powiedziane i czym to udowodnić. Storyboard mówi, **co widz widzi**: gdzie, kiedy i po co.

**Zasada nadrzędna (użytkownik, 2026-12-15): montaż ma płynąć za historią, nie wyglądać jak nałożone efekty.**
Każdy efekt, przejście i ruch wynika z tego, co w tej chwili mówi lektor, i kontynuuje poprzedni kadr
(ten sam stół, rzeczy wchodzą i schodzą tam, dokąd idzie historia). Efekt bez powodu w opowieści to błąd planu.
Gdy w katalogu odcinka jest `storyboard.json`, `build_video.py` buduje film z niego (wizualia ze skryptu są wtedy
pomijane, narracja, twierdzenia i źródła zostają w skrypcie). Schemat: `schemas/storyboard.schema.json`,
reguły i kompilator: `studio/storyboard.py`, testy: `tests/test_storyboard.py`.

- `world` — jeden wygląd na cały film, z biblioteki `worlds/<id>.json` (schemat `schemas/world.schema.json`):
  plany (`sets`, np. jasny stół i ciemny „dziś”), akcent, kolor pieczątki, styl odbitki, etykiet i paska źródła.
  Nowy kanał (nie tylko nauka) = nowy plik świata, bez zmian w kodzie.
- `opening` — pierwszy kadr: plan i kamera. Ostatni kadr ma do niego wrócić (cięcie `return_to_opening`).
- `cast` — wszystko, co może się pojawić, z miejscem na stole (`home: {x, y, w}` jako ułamki kadru):
  `print` (prawdziwe zdjęcie/rycina/rysunek z pracy jako odbitka, z podpisem „co i kiedy”), `footage` (nagranie,
  `segments` z kotwicami), `drawing` (figura rysowana w kodzie z rejestru `FIGURES`, ze stanami), `tally`
  (znaczniki i licznik), `route` (trasa skąd–dokąd), `chain` (łańcuch rozumowania, 2–4 hasła), `label`.
  Najwyżej jeden `hero`: nie zmienia miejsca, historię opowiadają zmiany jego stanu.
- `beats` — jeden wiersz na zdanie lub frazę: `at` (kotwica), `question` (pytanie widza), `job`
  (identify / prove / consequence / question / mood), opcjonalne `cut` z powodem i `actions`.
- Kotwica to zawsze słowo, nigdy liczba sekund: `"4:had babies"` = pierwsze wystąpienie w bloku 4, `"8:babies#2"` = drugie.
- Słownik efektów jest zamknięty; każdy ma jedno znaczenie (`VOCAB` w `storyboard.py`, animatyk je drukuje):

| `do` | znaczenie | na czym |
|---|---|---|
| enter / exit | nowa rzecz kładzie się na stole / zrobiła swoje i schodzi | wszystko |
| move | zmienia miejsce w historii | wszystko poza bohaterem |
| state | zmienił się sam obiekt | `drawing` ze stanami |
| draw | podróż albo łańcuch rozumowania | `route`, `chain` |
| stamp | ustalony fakt: miejsce i data | `print` |
| mark (koło, strzałka, podkreślenie, krzyżyk) | ten znak to dowód | prawdziwy materiał albo bohater |
| label | imię, data, liczba | `print`, `footage`, `drawing`, `tally` |
| count | liczba do zapamiętania | `tally` |
| push / pull | przyjrzyj się szczegółowi / oto kontekst | kamera |
| punch | to jest zaskoczenie (raz na film) | kamera |
| still | to jest pytanie: nic się nie rusza, muzyka opada | cały kadr |

- Cięcia mają powód z listy: `question_changes`, `viewer_wants_to_see`, `time_or_place_jumps`, `return_to_opening`.
  Tylko cięcie zmienia plan (`set`) albo przestawia kamerę skokiem; poza cięciem kamera rusza się wyłącznie przez push/pull/punch.
- Reguły, których złamanie blokuje kompilację: schemat; tekst na ekranie to najwyżej 4 słowa bez kropki;
  prawdziwy materiał ma podpis; pierwszy beat nie jest `mood`, `mood` najwyżej 1 na 6 i nie w pierwszych 10 s;
  najwyżej 1 punch; najwyżej 5 efektów dźwiękowych i tylko na widocznej zmianie; akcja tylko na elemencie, który
  jest na stole; akcja w oknie swojego beatu; nic nie dzieje się w trakcie `still`; najwyżej 4 s bez żadnej zmiany
  na ekranie (nagranie, które gra, to zmiana); najwyżej 2 teksty naraz poza napisami i paskami źródeł;
  każda zmiana kończy się w swoim beacie (najwyżej 150 ms zapasu);
  każda akcja ma `why` (co w opowieści ją wywołuje teraz); jedna zmiana naraz: „głośna” zmiana (enter, move, state,
  draw, stamp, mark, push, pull, punch) na jednej rzeczy nie zaczyna się, gdy inna rzecz jeszcze się rusza
  (najkrócej 400 ms); kilka zmian na tej samej rzeczy to jeden gest; wyjścia, etykiety, liczniki, paski źródeł
  i podmiany 0 ms przy cięciu są ciche.
- Kamera: element kadrowany (`whole`, `width`, push) ląduje środkiem na wysokości 700 px, nad pasem napisów;
  `cover` wypełnia kadr z 5% zapasem (przechylona odbitka nie pokazuje rogów). Punch to szarpnięcie o `zoom`
  od bieżącego kadru, push nigdy nie oddala.
- Plan scen co do sekundy: każdy etap `timeline` zapisuje `output/shot_plan.md` (`studio/shotplan.py`): na beat
  słowa lektora, pytanie widza, zadanie obrazu, cięcie z powodem, tabela zmian (sekunda, słowo, zmiana, na czym,
  znaczenie, po co, czas trwania, dźwięk), fragmenty nagrań i co jest na ekranie na końcu beatu.
- Animatyk: `python build_video.py --episode <slug> --draft --animatic` renderuje klatkę pod koniec każdego beatu
  i składa `output/animatic_N.png`: pod klatką czas, wypowiedziane słowa, pytanie widza, zadanie obrazu, powód
  cięcia i każda akcja z jej znaczeniem ze słownika. To jest plan do akceptacji przed pełnym renderem.
- `timeline.json` v4: `world`, `sets` (zmiany planu), `camera` (klatki kluczowe: punkt stołu w środku kadru i skala;
  `cut` = skok), `cast` (z plikami, proporcjami, `clips` nagrań), `beats`, `events` (akcje z czasami),
  `sfx`, `audio.drops` (okna `still`; `mix.py` ścisza tam muzykę o ok. 12 dB), `captions`.
  Remotion: kompozycja `Stage` liczy stan każdego elementu w danej klatce z listy zdarzeń.

## 5. Ustalenia techniczne z tej sesji (sprawdzone na żywo, 2026-12-09)

Środowisko: Python 3.13, Node 22, npm 10, ffmpeg 6.1, 4 CPU, 15 GB RAM. Sieć jest na liście dozwolonych hostów.

| Rzecz | Stan | Szczegół |
|---|---|---|
| Wikimedia API (`commons.wikimedia.org/w/api.php`) | działa | parametry przekazuj przez `params=` w `requests` (znak `\|` musi być zakodowany) |
| Licencja z Wikimedia | działa | `prop=imageinfo&iiprop=url\|size\|extmetadata`; pola `LicenseShortName`, `LicenseUrl`, `Artist`, `Credit`, `AttributionRequired`. `Artist` i `Credit` zawierają HTML → usuń tagi |
| Pobieranie pliku z Wikimedia | działa przez miniatury | oryginały z `upload.wikimedia.org` są dla adresu tej chmury stale blokowane (HTTP 429, `Retry-After: 600`). Miniatury z `thumb.wikimedia.org` działają. `wikimedia.lookup` zawsze prosi o standardową szerokość mniejszą od oryginału (lista w `STANDARD_WIDTHS`). Samo API też bywa chwilowo limitowane (429, czekanie 15–30 s): `http.get` czeka do 60 s i ponawia raz |
| Europe PMC wyszukiwanie | działa | `https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=...%20AND%20OPEN_ACCESS:y%20AND%20LICENSE:cc-by&format=json&resultType=core`; pola `pmcid`, `license`, `isOpenAccess`, `doi` |
| Europe PMC pełny tekst | działa | `.../rest/{PMCID}/fullTextXML` (JATS XML; ryciny w `<graphic xlink:href="...">`, podpisy w `<fig><caption>`) |
| Europe PMC pliki rycin | działa | `.../rest/{PMCID}/supplementaryFiles?includeInlineImage=true` zwraca ZIP z plikami `.jpg` rycin (ok. 3 MB, odpowiedź trwa do ~60 s → `timeout=180`) |
| Model Whisper | działa | `huggingface.co` przekierowuje na `us.aws.cdn.hf.co` (oba dozwolone) |
| Model `rembg` (u2net, 176 MB) | działa | pobierany z `github.com` |
| Głos Kokoro (`kokoro-v1.0.int8.onnx` 92 MB, `voices-v1.0.bin` 28 MB) | działa (2026-12-18) | wydanie `model-files-v1.0` w `github.com/thewh1teagle/kokoro-onnx`, pakiet `kokoro-onnx` z PyPI; do `.cache/kokoro/` |
| npm, PyPI | działa | |
| The Met (`collectionapi.metmuseum.org`, `images.metmuseum.org`) | dozwolone (zgoda użytkownika 2026-12-16, PR 3) | `studio/sources/met.py` (wyszukiwanie `/v1.1/search`, bo `/v1/search` = 410 od 2026-10-01): tylko obiekty `isPublicDomain: true` z `primaryImage` (CC0). Zawsze oryginał `primaryImage`, skalowany lokalnie do 2400 px (Pillow) przed zapisem w cache. Cache `.cache/met/` |
| Pexels (`api.pexels.com`, `images.pexels.com`, `videos.pexels.com`) | dozwolone, opcjonalnie (zgoda użytkownika 2026-12-16, PR 3) | tylko gdy `PEXELS_API_KEY` jest w `.env` (nagłówek `Authorization`, nigdy w URL ani w logach). `studio/sources/pexels.py`, cache `.cache/pexels/`. Licencja „Pexels License” (klasa „Pexels”), wyłącznie w domenach z `allow_stock_broll: true` (essay). Hosty mogą jeszcze nie być w allowliście środowiska: zablokowany = pytaj użytkownika |
| Internet Archive (`archive.org`; pliki z przekierowania `/download/` na serwery `ia<N>.us.archive.org`, `dn<N>.us.archive.org`, `dn<N>.ca.archive.org`) | dozwolone (zgoda użytkownika 2026-12-17, PR v5/archive) | `studio/sources/archive.py`: `advancedsearch.php`, `metadata/<id>`, `download/<id>/<plik>`. Host sprawdzany wzorcem `^(archive\.org|(ia\|dn)\d+\.(us\|ca)\.archive\.org)$`, także po przekierowaniu. Licencja z `licenseurl`: PD (Public Domain Mark, `licenses/publicdomain`), CC0, CC BY; nigdy NC/ND, brak licencji ani re-upload z YouTube/innych platform; BY-SA tylko z `meta.allow_share_alike`. Wyszukiwanie domyślnie w kolekcjach kuratorowanych (`prelinger`, `universal_newsreels`, `FedFlix`). Plik ≤ 150 MB. Cache `.cache/archive/`. Sprawdzone na żywo 2026-12-17: wyszukiwanie, metadane i pobranie (przekierowanie na `dn*.ca.archive.org`) działają |
| OpenAlex (`api.openalex.org`) | dozwolone (zgoda użytkownika 2026-12-17) | `studio/sources/openalex.py`: tylko `/works/doi:<DOI>` (abstrakt z `abstract_inverted_index`, otwarte wersje do przeczytania przez człowieka, niepobierane). `mailto=STUDIO_CONTACT` w każdym zapytaniu i kontakt w User-Agent; bez `STUDIO_CONTACT` brak zapytań. Cache `.cache/openalex/`. Domeny science, history, essay (`verification.lookups`) |
| Crossref (`api.crossref.org`) | dozwolone (zgoda użytkownika 2026-12-17) | `studio/sources/crossref.py`: tylko `/works/<DOI>` (tytuł, autorzy, lata, czasopismo, zdeponowany abstrakt). DOI nieznany Crossref = błąd buildu; rok z cytowania spoza lat Crossref = `NEEDS_HUMAN`. `mailto=STUDIO_CONTACT` i User-Agent jak wyżej. Cache `.cache/crossref/`. Domeny science, history, essay |
| Wikipedia (`en.wikipedia.org`) | dozwolone (zgoda użytkownika 2026-12-17) | `studio/sources/wikipedia.py`: **wyłącznie** oficjalne API `/w/api.php` (`prop=extracts`, `explaintext`, numer rewizji), jeden artykuł z adresu `en.wikipedia.org/wiki/<tytuł>`. Źródło **wtórne** (`tier: secondary`): cytat znaleziony w artykule = `AUTO_OK (secondary: ...)`, nigdy primary. Tylko domeny history i essay; science odrzuca Wikipedię także jako `url` (`check_sources`, `load_domain`). Kontakt w User-Agent wymagany. Cache `.cache/wikipedia/` (przeczytana rewizja zostaje do ręcznego odświeżenia) |
| `www.nature.com`, `science.org`, `svs.gsfc.nasa.gov`, `api.elevenlabs.io`, `fonts.googleapis.com` | **zablokowane** | nie projektuj niczego, co ich wymaga |

Zgoda na hosty z PR 3 obejmuje **wyłącznie** pięć domen Met i Pexels powyżej; zgoda z 2026-12-17 dodaje tylko
Internet Archive (`archive.org` i serwery pobierania `ia*/dn*.us.archive.org`, `dn*.ca.archive.org`); druga zgoda
z 2026-12-17 dodaje `api.openalex.org`, `api.crossref.org` i `en.wikipedia.org` (tylko API); żadnych innych
(np. `www.nber.org` z PDF-em pracy Frehena i in., `www.gutenberg.org`, `www.smithsonianmag.com` nie są dozwolone).
Testy (pytest) nie wołają sieci: Met, Pexels, Internet Archive, OpenAlex, Crossref i Wikipedia są zamockowane na
fixture'ach; `tests/conftest.py` odrzuca każde prawdziwe zapytanie i kieruje nowe cache do pustego katalogu.

Pułapki, na które słabszy model zwykle wpada:

- **Remotion i przeglądarka.** Remotion próbuje pobrać własny Chrome z hosta, który może być zablokowany.
  W tym kontenerze jest gotowy Chromium: `/opt/pw-browsers/chromium`. Przekaż go przez
  `--browser-executable` (sprawdź aktualną nazwę flagi w dokumentacji). **Nie** uruchamiaj `playwright install`.
- **Wersje Remotion.** Wszystkie pakiety `remotion` i `@remotion/*` muszą mieć **identyczną, przypiętą wersję**
  (bez `^`). Przed pisaniem kodu Remotion sprawdź API w Context7 (`resolve-library-id` → `query-docs`):
  `calculateMetadata`, `staticFile`, `--public-dir`, `--props`, `@remotion/captions` (`createTikTokStyleCaptions`,
  dostępne od 4.0.216), `OffthreadVideo`, `remotion still`.
- **Fonty.** `@remotion/google-fonts` ładuje z Google (zablokowane). Zainstaluj font z npm
  (`@fontsource/inter` lub podobny) i ładuj lokalnie przez `@remotion/fonts`/`@font-face`.
  Nie używaj `system-ui` — w kontenerze wygląda inaczej niż u widza.
- **Public dir.** Nie kopiuj assetów do `remotion/public/`. Renderuj z `--public-dir ../episodes/<slug>`.
- **Dane do kompozycji.** `timeline.json` przekaż przez `--props` (plik JSON); `calculateMetadata` wylicza
  `durationInFrames`, `width`, `height` z propsów. Żadnego `fetch` w `Root.tsx`.
- **Python 3.13.** Jeśli `rembg`/`onnxruntime`/`faster-whisper` nie mają koła dla 3.13, nie kompiluj:
  zapisz to w sekcji 10 i zapytaj użytkownika (możliwe `uv python install 3.12`).
- **Patrz na wynik.** Po każdej zmianie wizualnej wyrenderuj klatki (`--stills`) i **obejrzyj PNG narzędziem Read**.
  Kompilujący się kod nie znaczy, że kadr wygląda dobrze. Sprawdzaj: tekst nie wychodzi poza kadr,
  nic nie zasłania napisów, strefy bezpieczne shorta (góra 220 px, dół 420 px, prawa 140 px bez ważnych treści).
- **Czas renderu.** 60 s wideo to kilka minut na 4 CPU. Do iteracji używaj `--stills`, pełny render raz na kamień.
- **Trwałość.** Kontener jest tymczasowy. Wszystko, co ma przetrwać, musi być w gicie i wypchnięte (M0).

## 6. Kamienie milowe

Każdy kamień kończy się commitem. „Test akceptacji" to polecenia, które mają przejść.

### M0 — Porządek i uruchamialność

1. `git init`, `.gitignore` (`.venv/`, `node_modules/`, `episodes/*/assets/`, `episodes/*/audio/`,
   `episodes/*/output/`, `__pycache__/`, `.env`, modele).
2. Zapytaj użytkownika, czy utworzyć prywatne repo na GitHubie (narzędzia `mcp__github__*`) i wypchnąć.
   Bez zdalnego repo praca zginie razem z kontenerem.
3. `python3 -m venv .venv`, zainstaluj zależności. Z `requirements.txt` usuń `playwright` i `beautifulsoup4`,
   dodaj `pytest`. Przypnij wersje (`pip freeze` → `requirements.lock`).
4. Przenieś `src/` → `studio/` z nazwami z sekcji 3.1. Usuń: Playwright-highlight, Pexels, NASA SVS,
   `make_fallback_card`, eksport FCPXML (wróci, jeśli użytkownik poprosi).
5. Przenieś `sample_projects/axolotl_short_60s/` → `episodes/axolotl/` (na razie stary format skryptu).
6. `remotion/`: `npm install`, przypnij wersje, upewnij się, że `npx tsc --noEmit` przechodzi.
7. Gdy instalacja działa: zaproponuj użytkownikowi skrypt startowy środowiska (narzędzie `update_environment`,
   `setup_script`), który w nowej sesji tworzy `.venv`, instaluje `requirements.lock` i robi `npm ci` w `remotion/`.
   Skrypt musi pomijać kroki, gdy katalogu `auto-science-studio` nie ma (środowisko służy też innym projektom).
   Używaj tylko poleceń, które sam uruchomiłeś i które zadziałały.

Test akceptacji: `python -c "import studio"`; `python build_video.py --help`; `pytest -q` (0 testów OK);
`cd remotion && npx tsc --noEmit`.

### M1 — Schema v2 i walidacja

1. `schemas/script.schema.json` według 4.1 (`additionalProperties: false` wszędzie).
2. `studio/script.py`: wczytanie, JSON Schema, 9 reguł z 4.1. Błędy zbierane wszystkie naraz i wypisywane
   z numerem bloku.
3. Testy: po jednym pliku-przykładzie łamiącym każdą regułę + jeden poprawny.
4. Przepisz `episodes/axolotl/script.json` na v2 **bez poprawiania treści** (poprawki merytoryczne to M5).
   Pola `claims[].quote`, których nie da się uczciwie wypełnić, zostaw jako `"TODO"` — walidator ma je
   traktować jako błąd w trybie normalnym i ostrzeżenie w `--draft`.

Test akceptacji: `pytest -q`; `python build_video.py --episode axolotl --stage validate --draft` kończy się 0
i wypisuje listę ostrzeżeń TODO.

### M2 — Assety, licencje, credits

1. `sources/wikimedia.py`: `fetch_file(title, max_width=1920) -> AssetRecord` (plik, szerokość, wysokość,
   autor bez HTML, licencja, URL licencji, URL strony pliku). Polityka licencji w `config.py`:
   `ALLOWED = {CC0, Public domain, CC BY *, CC BY-SA *}`; inne = błąd. Pliki z wieloma licencjami lub bez
   `LicenseShortName` = błąd z prośbą o ręczne sprawdzenie.
2. `sources/europepmc.py`: `get_article(pmcid)` (licencja, tytuł, autorzy), `fetch_figure(pmcid, filename)`
   (ZIP cache'owany per PMCID), `fulltext(pmcid) -> str` (czysty tekst do weryfikacji cytatów).
   Akceptuj tylko `cc by` i `cc0`.
3. `assets.py`: dla każdego bloku pobierz/skopiuj asset do `assets/bNN.ext`; cache po kluczu `(type,target)`;
   `cutout` przez `rembg` + biały obrys 6 px; zapisz wymiary. **Brak lub błąd = wyjątek**, build staje
   z listą wszystkich brakujących assetów.
4. `credits.py`: `credits.json` (lista rekordów), krótki podpis do kadru (`"Autor / CC BY-SA 3.0"`),
   `output/description.txt` (sekcje: Sources z DOI, Image credits z linkami do licencji).
5. `find_assets.py`: wypisuje N kandydatów (tytuł, wymiary, licencja, autor, URL strony), filtruje po
   polityce licencji i minimalnej szerokości 1200 px. To narzędzie dla piszącego skrypt — pipeline z niego nie korzysta.
6. Zamień w skrypcie aksolotla wszystkie `target` na dokładne tytuły wybrane przez `find_assets`.
   Obejrzyj pobrane obrazy narzędziem Read: czy przedstawiają to, o czym mówi blok.
7. Testy: parsowanie `extmetadata` (z zapisanych odpowiedzi JSON w `tests/fixtures/` — są tam już prawdziwe
   odpowiedzi: `commons_search_ambystoma.json`, `europepmc_PMC12875611_fulltext.xml`, lista plików ZIP-a rycin), polityka licencji,
   czyszczenie HTML z pola autora. Testy nie mogą wymagać sieci.

Test akceptacji: `python build_video.py --episode axolotl --stage assets --draft` pobiera wszystko,
powstaje `credits.json` z licencją i autorem dla każdego obrazu; celowo błędny `target` zatrzymuje build z kodem ≠ 0.

Uwaga prawna do zapisania w README (bez udawania porady prawnej): CC BY-SA wymaga podania autora i licencji,
a skutki klauzuli „na tych samych warunkach" dla filmu są dyskusyjne — preferuj CC0, domenę publiczną i CC BY;
`find_assets` ma sortować kandydatów w tej kolejności.

### M3 — Remotion od nowa

Wygląd, rozmiary, fonty i czasy animacji bierz z `docs/design_spec.md`. Nie wymyślaj własnych.

1. `types.ts` = kształt z 4.2. `theme.ts`: paleta (`#0B151E` tło, `#F59E0B` akcent, `#38BDF8` drugi akcent,
   `#F8FAFC` tekst), rozmiary fontów, strefy bezpieczne.
2. `Root.tsx`: jedna kompozycja `Episode`, `calculateMetadata` z propsów. `Episode.tsx`: `Sequence` per blok,
   komponent wybierany po `visual.type`.
3. Komponenty: `Photo` (ruch z `motion` + `focus`, wypełnia kadr, rozmyte tło z tego samego zdjęcia gdy proporcje
   nie pasują), `Cutout`, `PaperFigure` (rycina na jasnej karcie + cytowanie pod spodem), `QuoteCard`
   (cytat, wyróżniona fraza, cytowanie), `Chart` (`bar|line|stat`, rysuje się w czasie, wartości z `points`),
   `TitleCard`, `Annotation` (strzałka/okrąg/podkreślenie rysowane przez `stroke-dashoffset`),
   `CreditLine` (mały podpis w rogu, zawsze gdy `visual.credit`), `Captions`.
4. `Captions`: `@remotion/captions`, strony budowane po pauzach (przerwa > 250 ms lub znak `.,?!` kończy stronę,
   maks. 4 słowa), aktywne słowo w kolorze akcentu, obrys zamiast szarego tła, pozycja nad dolną strefą bezpieczną.
5. `events`: `show_text` pokazuje `on_screen_text` od `at_ms`; `sfx` to `<Audio>` w `Sequence` od `at_ms`;
   `annotate` uruchamia `Annotation`.
6. Tryb `draft`: półprzezroczysty napis DRAFT w rogu.
7. `build_video.py --stage render` i `--stills`: wywołanie `npx remotion render|still` z `--props`,
   `--public-dir`, ścieżką przeglądarki. Rozdzielczość i fps z timeline.
8. Tymczasowo `timeline.py` używa estymatora czasu (bez głosu), żeby było co renderować.

Test akceptacji: `npx tsc --noEmit`; `--stills` dla początku, środka i końca każdego bloku — **obejrzyj każdą klatkę**
według listy kontrolnej z `docs/design_spec.md` sekcja 7 i popraw układ; pełny niemy render `episodes/axolotl/output/final_short.mp4` odtwarza się (`ffprobe`: 1080×1920, 30 fps).
Pokaż użytkownikowi 3–4 klatki i plik wideo (SendUserFile) i poproś o uwagi przed M4.

### M4 — Głos i synchronizacja

1. `audio.py` i `align.py` według 4.3, z testami funkcji dopasowującej.
2. Głos testowy. Zapytaj użytkownika, którą drogę woli:
   a) nagrywa `voiceover` sam i wgrywa plik do czatu (pojawi się w `/root/.claude/uploads/...`; skopiuj do odcinka),
   b) wersja robocza z konektora ElevenLabs (`creative_list_voices` → `creative_generate_speech`; kosztuje jego
      kredyty — jedno wywołanie, bez powtórek).
3. `timeline.py`: prawdziwe czasy bloków, cue i napisów. Sprawdź w logu: procent dopasowania, najdłuższa
   interpolowana dziura, czas trwania.
4. Kontrola synchronizacji: dla 5 losowych cue wyrenderuj klatkę 2 klatki przed i 2 po `at_ms` — przed nie ma
   grafiki, po jest. Dodatkowo użytkownik ogląda render z dźwiękiem.

Test akceptacji: `pytest -q`; dopasowanie ≥ 85%; render z głosem; użytkownik potwierdza, że napisy i wejścia
grafik trafiają w słowa.

### M5 — Weryfikacja treści (bramka przed publikacją)

1. `lint.py`: lista zakazanych słów i konstrukcji z `prompts/voice_profile.md` jako wyrażenia regularne
   (m.in. `not just`, `not only`, `it's not .* it's`, `whether you're`, `in a world`); wynik = błędy z numerem bloku.
2. `verify.py`, część deterministyczna: dla źródeł z `pmcid` cytat musi wystąpić dosłownie w `fulltext(pmcid)`
   (po normalizacji białych znaków i cudzysłowów). Dla źródeł bez pełnego tekstu status `UNVERIFIED_QUOTE`.
   Każda liczba w narracji musi wystąpić w `claims` tego bloku.
3. `verify.py`, część dla modelu: generuje `review.md` z tabelą blok / narracja / claim / cytat / status
   oraz kolumną „werdykt" do wypełnienia. `prompts/review_claims.md` instruuje recenzenta: dla każdego wiersza
   odpowiedz, czy narracja mówi **więcej lub co innego** niż cytat; oznacz `OK | OVERSTATED | CONTRADICTS | UNSUPPORTED`.
   Recenzję robi model w sesji (bez klucza API), a `UNVERIFIED_QUOTE` sprawdza użytkownik.
4. Bramka: build bez `--draft` wymaga `meta.reviewed == true`, zera błędów lint, zera statusów innych niż `OK`.
   `reviewed` ustawia wyłącznie użytkownik.
5. Popraw skrypt aksolotla według sekcji 8 i przeprowadź go przez całą bramkę.

Test akceptacji: stary skrypt (kopia w `tests/fixtures/axolotl_gemini.json`) dostaje co najmniej: 2 błędy lint
(`didn't just`, `Not just legs`) i flagę na bloku „cellular amnesia"; poprawiony skrypt przechodzi.

### M6 — Dopracowanie montażu

1. Dobór ruchu w `timeline.py`, gdy skrypt go nie podaje: nigdy ten sam `motion` w dwóch kolejnych blokach;
   kierunek zależny od `focus`.
2. Rytm: ostrzeżenie, gdy wszystkie bloki mają długość w przedziale ±20% średniej (wygląda jak slajdy)
   lub gdy jakikolwiek blok bez `cut`/`annotate` trwa > 7 s.
3. Pierwsze 2 s: walidator wymaga, by blok 1 miał `commons_photo`, `cutout`, `paper_figure` lub `manual`
   (nie `title_card`, nie `chart`).
4. Dźwięk: 3 krótkie sfx jako pliki w repo (syntetyczne, wygenerowane raz przez ffmpeg/numpy i zapisane),
   głośność −18 dB względem głosu. Opcjonalna muzyka `manual/music.mp3` ściszana pod głosem (−20 dB, gdy trwa słowo).
5. Jedna „ręczna" rzecz na film: `annotate` z odręcznym krojem (font z npm) — walidator ostrzega, gdy w shorcie
   nie ma ani jednej adnotacji.
6. Obejrzyj cały render klatka po klatce co 1 s (`--stills`), zapisz i popraw usterki.

Test akceptacji: użytkownik ogląda finalny short i akceptuje albo podaje listę poprawek.

### M7 — Dokumentacja i prompty

1. `README.md`: instalacja, obieg pracy na jeden odcinek, wymagane hosty sieciowe, polityka licencji.
2. `prompts/research.md` (zastępuje „clean room extractor"): research z ≥3 niezależnych źródeł pierwotnych,
   wynik = `fact_sheet.md` z tabelą twierdzenie / dosłowny cytat / DOI / PMCID / open access. Zakaz mapowania
   struktury czy żartów cudzego filmu.
3. `prompts/voice_profile.md`: bez zmyślonych anegdot z pierwszej osoby; reszta zasad zostaje.
4. `prompts/script_generator.md`: wyjście w schema v2, obowiązkowe `claims` z cytatami z fact sheet,
   `target` wybierane wyłącznie z listy kandydatów `find_assets`.
5. Usuń lub zastąp `AGENTS.md`, `PROJECT_MAP.md`; `CHANNEL_BLUEPRINT_DOKTOR.md` → `docs/format_notes.md`
   (tylko obserwacje o formacie wizualnym).

Test akceptacji: nowa osoba (lub model w świeżej sesji) po samym README buduje odcinek aksolotla.

## 7. Poza zakresem (nie rób bez prośby użytkownika)

Long-form 16:9, gadająca głowa, NASA SVS, stock wideo, eksport FCPXML, automatyczny upload, generowanie
obrazów lub wideo przez AI, klonowanie głosu.

## 8. Odcinek pilotażowy — znane błędy treści do naprawy w M5

Poniższe pochodzi z lektury skryptu i z pamięci modelu; **każdy punkt zweryfikuj w źródle**, zanim trafi do filmu.

1. Blok 5 („cellular amnesia", komórki „zapominają, czym były") powołuje się na Nature 2009
   (DOI 10.1038/nature08152, Kragl i in.). Ta praca pokazuje rzecz odwrotną: komórki blastemy **zachowują pamięć**
   tkanki pochodzenia. Fact sheet ma to poprawnie („lineage-restricted"). Blok do przepisania.
2. Blok 6: plansza `1,000X CANCER RESISTANCE` nie ma pokrycia w narracji ani w fact sheet. Usunąć.
3. Blok 9: punkt wykresu `2026=50` jest zmyślony; narracja mówi „under a thousand", wykres pokazuje 36.
   Dane z fact sheet (osobniki/km²): ~6000 (1998), ~100 (2008), ~36 (2014). Ujednolicić narrację, wykres i źródło;
   znaleźć pierwotne źródło tych liczb.
4. Bloki 1 i 6 łamią własną regułę stylu (`didn't just`, `Not just legs`).
5. Blok 1: sprawdzić w pracy z 1968 (Science 162:460, DOI 10.1126/science.162.3852.460) liczbę „65 weeks"
   i dokładny opis zabiegu. Praca nie jest open access → cytat potwierdza użytkownik.
6. Blok 4: „thyroid barely produces metamorphosis hormones" jest uproszczeniem; fact sheet mówi o niskim TSH/tyroksynie.
   Dopasować sformułowanie do źródła.

## 9. Postęp

- [x] M0 Porządek i uruchamialność (bez kroku 7: skrypt startowy środowiska — do zaproponowania użytkownikowi)
- [x] M1 Schema v2 i walidacja
- [x] M2 Assety, licencje, credits
- [x] M3 Remotion od nowa (niemy render gotowy; czeka na uwagi użytkownika do wyglądu)
- [x] M4 Głos i synchronizacja (sprawdzone na syntetycznym głosie testowym: 96% słów; czeka na prawdziwe nagranie użytkownika)
- [ ] M5 Weryfikacja treści
- [ ] M6 Dopracowanie montażu
- [ ] M7 Dokumentacja i prompty

Stan planu v3 (§12) na 2026-12-10:
- [~] Etap 0 Gemini/`agy` — wstrzymany na prośbę użytkownika.
- [ ] Etap 1 wzorce konkurencji — wymagał Gemini; zastępczo: transkrypcje doktor_z_tiktoka i research w `research_notes/`.
- [x] Etap 2 kontrakt ujęć (`shots`, timeline v3).
- [~] Etap 3 render — zrobione: pełny kadr, punch-in, napisy 88 px, cytat jako strona, ziarno, błysk rozdziału,
      sceny w stylu tablicy przyrodniczej. Zostało: mapa trasy Meksyk–Paryż, wykres i title card w nowym stylu.
- [ ] Etap 4 dźwięk (muzyka z przyciszaniem, efekty, LUFS).
- [~] Etap 5 zasoby — `http.py` naprawiony; brak wideo z Commons i 15–25 zasobów na odcinek.
- [ ] Etap 6 nowy pilot 45–60 s + tytuły, notatki montażowe, pakiet uploadu.
- [~] Etap 7 bramka — `watch.py` mierzy ujęcia i LUFS; brak wymogu werdyktów OK w `review.md`.
- [ ] Etap 8 porządki w dokumentach.

Stan na 2026-12-15: zbudowany system storyboardu (4.4) i pilot z niego. Dalsza kolejność prac: §13 (plan v4).
- [x] v4 Etap 1: transkrypcja Whispera w `audio/voice_transcript.json` (klucz: SHA-256 nagrania, model, język);
      `--stage timeline` bez zmian w nagraniu 6,9 s (zimno 24,8 s); animatyk 16 beatów 32 s (4 klatki naraz).

Stan na 2026-12-15: przejście na architekturę v5 (`PLAN_v5.md` §7), wdrażana ściśle etapami; wpis w §10.
- [x] v5 Etap 1: sprzątanie i bugfixy pilota — tryb skryptu usunięty, spacje w napisach, licencja bez łamania,
      CC BY-SA tylko na jawną zgodę odcinka. `pytest` 91 zielonych, `tsc` 0 błędów, klatki pilota sprawdzone.
- [x] v5 Etap 2: kontrakt v5, strefy i AABB — `studio/layout.py` (9:16 i 16:9, strefy, bramka AABB),
      `schemas/timeline.v5.schema.json` + `npm run gen:types`, `freeze_frame`, `camera_drift`. Ten sam storyboard
      (strefy) kompiluje się na oba kadry; celowa kolizja zatrzymuje build. Pilot 9:16 bez zmian pozycji.
- [x] v5 Etap 3: profile domenowe — `domains/science|history|essay.json` (`schemas/domain.schema.json`,
      `studio/domain.py`); `script.py` i `verify.py` biorą tryb weryfikacji, akceptowane źródła, limity i licencje
      z domeny. Odcinek `history` przechodzi walidację bez Europe PMC (test z siecią, która rzuca błąd);
      `science` zachowuje rygory (cytat wymagany i sprawdzany w pełnym tekście, liczby z twierdzeniem).
- [x] v5 Etap 4: rozdziały i `assemble.py` — `episode.json` + `chapters/<id>/`, `input_hash` per rozdział,
      sklejanie w ffmpeg (cięcie bez ponownego kodowania, przenikanie przez `xfade`), muzyka przez cały film
      z przyciszaniem, -14 LUFS, `subtitles.srt`, `chapters_yt.txt`, `--chapter` w `build_video.py` i `watch.py`.
      Pilot podzielony na 2 rozdziały. Zmiana zdania w `ch02`: renderuje się tylko `ch02` (1 min 40 s),
      `ch01` zostaje, sklejenie nowego `final` 5 s; bez zmian cały build 8,5 s.
- [x] v5 Etap 5: uniwersalne prymitywy i Foley.

Plan v5 zamknięty. Dalej punkty z §12/§13, które nie wymagają kredytów ani decyzji użytkownika:
- [x] Pakiet publikacji (v3 Etap 6, v4 Etap 8, część bez Gemini): `studio/package.py` -> `output/upload.md`
      i `output/editor_notes.md`; pilot tulipanów spakowany.
- [~] v4 Etap 3 (reguły płynności): `why` i „jedna zmiana naraz” już były; okno podniesione do 600 ms
      (`STACK_MS`), czasy akcji z `worlds/<id>.json` (`motion.dur_ms`). Aksolotl poprawiony (3 miejsca),
      render 9:16 65,0 s, `watch --continuous` pass. Napisy schodzą z bohatera przy ruchach kamery; paski autorów
      30 px. Zostało: 720x480 na telefonie (upload użytkownika), beat „paper” (hosty), przegląd Gemini.

## 10. Dziennik odstępstw i decyzji

(dopisuj tutaj: data, kamień, co zmieniono względem planu i dlaczego)

- 2026-12-09, przed M0: do środowiska „Claude-Coding" dodano hosty `commons.wikimedia.org`,
  `upload.wikimedia.org`, `thumb.wikimedia.org`, `www.ebi.ac.uk`, `huggingface.co`, `us.aws.cdn.hf.co`.
- 2026-12-09, przed M0: repo `Degi-ceo/auto-science-studio` podłączone; paczka Gemini + PLAN.md + CLAUDE.md + `.gitignore`
  są na gałęzi `claude/v2-plan`. Kroki 1–2 z M0 (git, zdalne repo) są zrobione — pomiń je. Kod Gemini jest niezmieniony.
  Pracuj dalej na tej gałęzi (albo na nowej od `main`, jeśli PR został scalony) i wypychaj po każdym kamieniu.
- 2026-12-09, przed M0: dodano `docs/design_spec.md`, tymczasowy `README.md` (stary przeniesiony do
  `docs/README_gemini_original.md`) i fixtures w `tests/fixtures/`. Osobnego CHANGELOG nie prowadzimy:
  historię zmian daje git, a decyzje ta sekcja.

- 2026-12-10, M3/M6: na prośbę użytkownika („same zdjęcia to za mało") dodano typy `paper_video` i `scene`
  oraz wideo w `manual` — opis w 4.1a. Zmiana kontraktów 4.1 i 4.2. Pilot: blok 3 to nagranie z Lazcano 2023
  (`Video_1.wmv`, przed i po przeobrażeniu), blok 5 to scena `lineage_memory`.
  Uwaga do recenzji: praca nie opisuje tego filmu podpisem; to, że pokazuje tego samego typu zwierzę przed
  i po przeobrażeniu, wynika z obejrzenia klatek i tematu pracy. Użytkownik powinien to potwierdzić w M5.
- 2026-12-10, M4: do środowiska dodano host `cas-server.xethub.hf.co` (pobranie modelu Whisper).
  `align.transcribe` dekoduje dźwięk przez ffmpeg, bo dekoder PyAV w faster-whisper nie działał z zainstalowaną wersją `av`.
- 2026-12-10: dodano `studio/watch.py` (arkusze klatek ze znacznikami czasu, wykrywanie zastojów obrazu, poziom dźwięku)
  i skill `.claude/skills/review-video`. Po każdym renderze uruchom ten przegląd, zanim pokażesz film użytkownikowi.
- 2026-12-10: `episodes/axolotl/voiceover.wav` użyty w testach to głos syntetyczny (espeak-ng), tylko do sprawdzenia
  synchronizacji. Nie jest w repo i nie nadaje się do publikacji.

- 2026-12-10 — kontrakt ujęć (zmiana `script.json` i `timeline.json`, PLAN §12 etap 2):
  - Blok ma `visual` (pierwsze ujęcie) i opcjonalnie `shots: [{anchor, ...pola visual}]`; każde kolejne ujęcie
    wchodzi, gdy pada jego `anchor`. Kotwice muszą być w narracji w kolejności mówienia.
  - Pliki zasobów: `b03.*` dla pierwszego ujęcia, `b03s2.*` dla drugiego. `fetch_all` zwraca klucze `(blok, ujęcie)`.
  - `timeline.json` w wersji 3: blok ma `shots: [{start_ms, end_ms, visual}]` zamiast `visual`. Zdarzenia zostają
    na poziomie bloku; adnotacje i kroki `reveal` trafiają do ujęcia, w którego czasie wypadają.
  - Ostrzeżenie, gdy na ekranie przez ponad `MAX_SHOT_MS` = 3,5 s nic się nie zmienia (było 7 s na blok).

- 2026-12-10 — render, etap 3 (PLAN §12):
  - `timeline.json`: blok dostaje pole `chapter` (z `script.json`), potrzebne do błysku światła na zmianie rozdziału.
  - Oznaczenia (`annotate`) na zdjęciach i nagraniach: `x`, `y` to teraz ułamki samego obrazu, nie okna na ekranie,
    i przesuwają się razem z przybliżeniem. Zdjęcie wypełnia cały kadr 1080×1920, bez rozmytego pasa.
  - `@remotion/effects` (noise, vignette, lightLeak) daje w tym kontenerze pusty obraz: z `--gl=angle` i z
    `--gl=swangle` (Chromium przechodzi na programowy WebGL, a efekt i tak nie rysuje). Po dwóch próbach
    zrezygnowałem. Ziarno, winieta i błysk światła są zrobione w CSS/SVG (`Grain.tsx`, `LightLeak.tsx`).
    Do sprawdzenia na komputerze z GPU, jeśli kiedyś będzie potrzebny efekt, którego CSS nie zrobi.
  - Napisy: strona 1–3 słowa, ≤ 18 znaków, 88 px, wejście sprężyną. Cytat: pełna strona papieru, 80 px.

- 2026-12-11 — decyzja użytkownika: bez prowadzącego i bez animacji postaci („Zostaniemy bez animacji póki co").
  Prototyp bez prowadzącego (gałąź `claude/animated-experiment`, `remotion/src/toon/seg/Seg.tsx`) jest przenoszony
  do głównego potoku małymi krokami. Krok 1 (zmiana kontraktów `script.json` i `timeline.json`, opis w 4.1b):
  `visual.params` dla scen, schematy w `schemas/scenes/`, sceny `kinetic_headline` i `dot_count`.
  Z rad Gemini wzięte: jedna scena = jeden plik ze ścisłym kontraktem, czas tylko z kotwic słów, kolory z motywu.
  Odłożone do wyników jego deep research: Zod po stronie Remotion, `channel_theme.json`, `SCENE_CATALOG.md`,
  mapa z d3-geo, automatyczne efekty dźwiękowe, nowe reguły lint. `dot_count` nie ma jeszcze karty z portretem
  (scena nie ma dziś dostępu do rekordów zasobów).

- 2026-12-11 — dźwięk (zmiana kontraktu `timeline.json`, opis w 4.2): pole `audio.speech`, muzyka normalizowana
  i przyciszana pod lektorem w renderze (wcześniej stała głośność 0,1). Decyzje użytkownika: głos pilota to Will
  (ElevenLabs `bIHbv24MWmeRgasZH58o`, model `eleven_v4`), muzyka z ElevenLabs Music. `episodes/axolotl/manual/music.mp3`
  to pierwsza próba (30 s, 375 kredytów), zaakceptowana po odsłuchu. Warunki licencji muzyki dla planu Starter
  trzeba potwierdzić przed publikacją.

- 2026-12-11 — po raporcie Gemini „Architektura automatyzacji wideo w Remotion" (źródeł nie weryfikowałem hurtowo;
  każdą radę sprawdzam przed wdrożeniem):
  - Dźwięk: obraz renderowany niemo (`--muted`), miks w `studio/mix.py` (FFmpeg): głos, muzyka przyciszana
    kompresorem sterowanym głosem, efekty z `timeline.json`, potem stałe wzmocnienie do −14 LUFS i limiter.
    Drugi przebieg `loudnorm` odrzucony: na próbie po cichu przeszedł w tryb kompresji (szczyt o 0,04 dB za wysoko).
    Pomiar na głosie Willa z muzyką: −14,0 LUFS, szczyt −2,0 dBTP. Dźwięk w `Episode.tsx` zostaje tylko do podglądu.
  - `studio.watch`: nowe bramki — czarny obraz ≥ 0,5 s, cisza ≥ 2 s; tolerancja głośności zawężona do ±1 LUFS.
  - Ziarno jako gotowe obrazki zamiast filtra SVG: sprawdzone, bez zysku (150 klatek: 21,5 s przed, 21,6 s po). Cofnięte.
  - Czasy słów z ElevenLabs `eleven_v4` (głos Will): zmierzone względem początku dźwięku po pauzach, mediana −10 ms.
    Ostrzeżenie z raportu o przesunięciu 0,7–1,0 s nie dotyczy tego nagrania.
  - Nie wdrażam: generator Pydantic→Zod (alfa, wymaga Pythona 3.13 i Bun), kolejki/Docker, strefy reklamowe.
  - Do decyzji użytkownika: zdjęcia CC BY-SA w filmie zarabiającym; oznaczenie muzyki z AI na YouTube.

- 2026-12-11 — krok 2 przenoszenia prototypu (zmiana kontraktów, opis w 4.1b): cue `stamp`. Pilot: blok 1 ma
  pieczątkę „PARIS 1865" zamiast nagłówka, blok 2 kończy się sceną `kinetic_headline`.
  Otwarte: pieczątka z rokiem leży na niedatowanym zdjęciu ogrodu; podpis zdjęcia powinien mówić, że jest niedatowane.

- 2026-12-11 — pilot z pełnym głosem (Will, `eleven_v4`, 886 znaków, 65,0 s) i muzyką 70 s z ElevenLabs Music
  (zgoda użytkownika: „zgadzam się na wszystko"; to test formatu, nie publikacja). Bloki 5–7 przecięte na krótsze
  ujęcia; co drugi fragment nagrania (`Video.tsx`) jest kadrowany bliżej.
  Otwarte po 2 próbach: `studio.watch` odrzuca ujęcie 32,0–38,6 s (6,7 s), bo wykrywanie cięć (próg 0,3) nie widzi
  dwóch skoków wewnątrz tego samego nagrania, choć na klatkach są wyraźne. Bramki nie poluzowałem.
  Do poprawy: podpis źródła pod nagraniem styka się z napisami lektora.

- 2026-12-15 — po raporcie `reports/Visual direction for science shorts.md` i ocenie użytkownika („wygląda jak AI slop"):
  plan ujęć jako wymagane pola (4.1c), koniec automatycznego zoomu na każdym zdjęciu i najazdu na każdym cięciu.
  Decyzja użytkownika: budujemy system storyboardu (scene builder zależny od odcinka i fabuły), opis w 4.4.

- 2026-12-15, storyboard: na prośbę użytkownika („scene builder zależny od odcinka i fabuły, storyboard, który planuje
  ujęcia, co się dzieje per scena, jaki efekt”) dodano kontrakt `storyboard.json` i timeline v4 (sekcja 4.4).
  Wizualia skryptu (4.1, 4.1b, 4.1c) zostają dla starszych odcinków; odcinek ze storyboardem bierze obraz z niego.
  Reguły z raportu `reports/Visual direction for science shorts.md` są teraz sprawdzane przy kompilacji.
  Limit „4 s bez zmiany” zastępuje dla storyboardu `MAX_SHOT_MS` (to decyzja projektowa, nie dane).
  `studio.watch --continuous` dla filmów ze storyboardu: bez limitu długości ujęcia od cięcia do cięcia
  (jeden ciągły stół, 4 cięcia z powodem), zamrożony obraz ≥ 2,5 s nadal jest błędem.
  Pilot aksolotla ma `storyboard.json` (16 beatów z raportu). Brak skanu pracy Duméril o regeneracji:
  beat „paper” używa etykiety na bohaterze i paska źródła (Reiß 2022), bez wymyślonego dokumentu.

- 2026-12-15 — doprecyzowanie decyzji z 2026-12-11: „bez animacji postaci” dotyczy prowadzącego, nie rysowanego
  bohatera-zwierzęcia. Użytkownik: „jeśli animacja pomaga w opowiadaniu historii jak aksolotl itp. to zostaw”.
  Rysowany aksolotl i jego stany zostają; propozycja usunięcia rysowanych zwierząt wycofana przed zmianą kodu.

- 2026-12-15 — etap 3 (część 1), reguły płynności: `why` obowiązkowe, zakaz nakładania zmian (opis w 4.4),
  plan scen `output/shot_plan.md` z dokładnymi sekundami. Storyboard aksolotla przepisany: 75 akcji z powodem,
  9 nałożonych par rozdzielonych (np. pull + wejście ryciny, kropla + zmiana bohatera), cięcie przy „A year earlier”,
  zbędny pull po cięciu „today” usunięty, push na zdjęciu Paryża usunięty (pasek źródła wchodził pod napisy).
  Jeden język ruchu już jest (jedna krzywa w `stage/state.ts`); przeniesienie do pliku świata przy drugim świecie (etap 7).

- 2026-12-15 — przejście na architekturę v5 (`PLAN_v5.md`), wdrażana etapami; zrobiony tylko etap 1
  (sprzątanie i bugfixy pilota). Zmiany kontraktów:
  - `script.json` (4.1) trzyma tylko narrację, twierdzenia i źródła: pola `visual`, `shots`, `cues`, `on_screen_text`
    usunięte ze schematu i z pilota (4.1, 4.1a–c nieaktualne; obraz wyłącznie w `storyboard.json`, 4.4).
    Reguła „liczba na ekranie musi mieć twierdzenie” przeniesiona ze `script.py` do `storyboard.check`.
  - Timeline v2/v3 i kompozycja `Episode` usunięte; `build_video.py` buduje tylko ze storyboardu (brak pliku = błąd).
    Usunięte: `studio/timeline.py`, `remotion/src/Episode.tsx`, `types.ts`, `scenes/`, `components/`, `schemas/scenes/`,
    `assets.fetch_all`/`remove_stale`, `config.MAX_SFX`/`MAX_SHOT_MS` i inne stałe trybu skryptu.
    Wspólne funkcje napisów przeniesione do `studio/captions.py`; `Captions`, `Grain`, `QuoteCard`, `Chart`
    do `remotion/src/stage/components/` (dwa ostatnie pod przyszły rodzaj Stage, etap 5).
  - Licencje: CC BY-SA domyślnie odrzucone (`config.ALLOW_SHARE_ALIKE=False`, także dla plików w cache i w
    `find_assets`), zgoda tylko jawnie per odcinek: `meta.allow_share_alike: true`. Pilot ją ma, bo
    `assets/cast_photo.jpg` (Commons, Уткина Дарья) jest na CC BY-SA 4.0.
    Polityka licencji sprawdzana jest teraz dla każdego pliku (też z prac i z cache); wersja licencji jest opcjonalna,
    bo Europe PMC podaje samo „CC BY” (wcześniej takie pliki omijały regułę, bo sprawdzano tylko Commons).
  - Bugfixy: napisy miały sklejone słowa (flex + `columnGap`, kontur 12 px zjadał odstęp) → prawdziwe spacje
    z `word-spacing`; licencja w pasku źródła nie łamie się (`white-space: nowrap`).
  - `.env.example`: bez Pexels, `WHISPER_MODEL=small`. Usunięte nieaktualne `episodes/axolotl/fact_sheet.md`
    i `docs/axolotl_gemini_voiceover.txt`.

- 2026-12-15 — v5 etap 2 (kontrakt v5, strefy, AABB). Zmiany kontraktów i odstępstwa:
  - `timeline.json` ma wersję 5: `format` to teraz nazwa kadru (`short_9x16` / `long_16x9`, z `config.FORMATS`;
    skrypt `short` → `short_9x16`), nowe pola `safe` i `captions_mode`, `camera_drift` w beacie; `home` w obsadzie
    jest zawsze rozwiązanym miejscem (ułamki szerokości i wysokości kadru). Jedynym źródłem prawdy jest
    `schemas/timeline.v5.schema.json`; `remotion/src/stage/types.ts` jest z niego generowany, pytest pilnuje obu.
  - `storyboard.json`: element ma `layout {zone|rel|beside, scale, tilt_deg, allow_overlap}` albo stare `home`
    (pilot zostaje na `home` do migracji w etapie 5). Siatki `grid_2x1/3x1` i `sidebar_right` idą za orientacją
    (na 9:16 jedno pod drugim) — decyzja projektowa, żeby jeden storyboard działał na oba kadry.
  - Odstępstwo od PLAN_v5 4: na 9:16 bezpieczna strefa kończy się na y 1260, nad napisami wypalanymi na y 1290
    (tak działa obecny render), a nie „dolne 320 px pod napisy”.
  - Bramka AABB znalazła w pilocie dwa nakładania; oba celowe (34 znaczki w akwarium, kropla hormonu wchodząca
    w zwierzę), oznaczone `allow_overlap`. Pilot na 16:9 się nie kompiluje (12 kolizji): jego `home` są w pikselach
    9:16 — to oczekiwane do migracji na strefy w etapie 5.
  - Pasek źródła trzyma się bezpiecznej strefy (wcześniej całego kadru, 30 px), tak samo w Stage i w `layout.py`.
  - `freeze_frame` liczony w Pythonie (podział klipu nagrania), bez nowego API Remotion; w pilocie nagranie stoi
    0,9 s przy strzałce w beacie „twist”. `camera_drift` liczony w `state.ts`: ciągły, wygasa w ruchu kamery,
    zeruje się po cięciu, nie rośnie w `still`, najwyżej 1,5%.
  - `build_video.py --format`: próba w innym kadrze zapisuje `output/timeline_<format>.json`, nie nadpisuje
    `timeline.json`. Plik filmu: `final_<format>[_draft].mp4`.
- 2026-12-15 — v5 etap 3 (profile domenowe). Zmiany kontraktów i odstępstwa:
  - `script.json` v4: wymagane `meta.domain` (plik w `domains/`; bez domeny domyślnej), źródło ma opcjonalne
    `type` (`europepmc`, `doi`, `url`, `web_archive`, `local_pdf`, `manual_citation`, `wikimedia`; bez pola —
    z `pmcid`/`doi`/`url`, inaczej `manual_citation`) i `path` dla `local_pdf`. `quote` w twierdzeniu jest
    w schemacie opcjonalny; wymaga go kod, gdy domena ma `require_quote_match` (tylko `strict_quote`).
  - Tryby: `strict_quote` (science) — jak dotąd, Europe PMC, brak cytatu w pełnym tekście blokuje;
    `source_required` (history) — bez sieci, każde twierdzenie z akceptowanym źródłem, w `review.md` statusy
    `SOURCE_NOT_CHECKED` / `NO_QUOTE` do sprawdzenia przez człowieka; `editorial` (essay) — blok może stać bez
    twierdzeń. Liczba w narracji wymaga twierdzenia we wszystkich trzech (`require_claim_for_numbers`).
  - Limity słów i bloków przeniesione z `config.SHORT_WORDS/SHORT_BLOCKS` do `limits.<kadr>` domeny (na razie
    tylko `short_9x16`, te same 110–230 słów, 5–12 bloków). Limity storyboardu zostają w `config.py`.
  - Licencje: domena podaje klasy (`PD`, `CC0`, `CC BY`) i domyślne share-alike; `meta.allow_share_alike`
    odcinka ma pierwszeństwo. Bramka `meta.reviewed` zależy od `require_human_review_for_release` (wszystkie
    trzy domeny: tak).
  - Odstępstwo od PLAN_v5: „wtyczki źródeł” to na razie tylko typy i reguły; pobieranie dla `web_archive`,
    `wikimedia` i `local_pdf` (poza sprawdzeniem, że plik istnieje) nie jest zrobione — history/essay opierają
    się na przeglądzie człowieka. Wszystkie domeny wskazują ten sam `prompts/voice_profile.md`.
  - `review.md` pilota przebudowany online: 15/15 cytatów w pełnym tekście (poprzednia wersja była z `--offline`).
- 2026-12-15 — v5 etap 4 (rozdziały i `assemble.py`). Zmiany kontraktów i odstępstwa:
  - Jeden układ odcinka: `episode.json` (wersja 5) + `chapters/<id>/{script.json, storyboard.json,
    voiceover.*}`. Stary `script.json` w katalogu odcinka nie jest już czytany (błąd wskazuje nowy układ).
    `meta.format` to teraz nazwa kadru (`short_9x16` / `long_16x9`); `config.SCRIPT_FORMATS` usunięte.
    Źródła są słownikiem po id w `episode.json`, wspólnym dla rozdziałów. Skrypt rozdziału ma tylko `blocks`
    (`schemas/chapter_script.schema.json`; `schemas/script.schema.json` usunięty).
  - Odstępstwa od PLAN_v5 4: `episode.json` nie ma `meta.world`, `fps`, `captions_mode` ani `set` w rozdziale —
    świat i plan są w storyboardzie rozdziału, `fps` i napisy wynikają z kadru (`config.FORMATS`); bez
    duplikatów, które mogłyby się rozjechać. `transition_in`: `none` albo `crossfade_<n>ms`.
  - Limity długości (domena) liczą słowa i bloki całego odcinka, nie rozdziału; lint głosu (pytanie, „you”,
    pierwsza osoba, otwarcie) też patrzy na cały odcinek, reguły bloków — per rozdział. `review.md` jest per
    rozdział (werdykty człowieka nie mieszają się przy tych samych numerach bloków).
  - `input_hash` (SHA256): widok rozdziału (meta, źródła, bloki), `storyboard.json`, plik świata, nagranie,
    pliki obsady, kadr, `--draft` oraz kod (`studio/*.py` i `remotion/src/`). Zgodny hash obok
    `output/chapter_<kadr>[_draft].mp4` (plik `.hash`) = rozdział pominięty. Zmiana kodu renderuje wszystko
    od nowa — świadomie, bezpieczniej niż hash tylko danych. `--force` wymusza render.
  - Dźwięk w dwóch krokach: rozdział = głos + efekty (`chapter.wav`, bezstratnie; mp4 rozdziału ma ten dźwięk
    jako podgląd), muzyka, przyciszanie, spadki przy `still` i głośność całości dopiero w `assemble.py`.
    Muzyka gra dalej przez kolejne rozdziały z tym samym utworem, przy zmianie przenika 1 s.
  - Wyrównanie głosu: nowa reguła `snap_to_pauses` — słowo po końcu zdania/zdania składowego zaczyna się
    na końcu pauzy w nagraniu (próg ok. -40 dBFS, ≥250 ms, okno 1 s; każda pauza i słowo najwyżej raz).
    Powód: Whisper na pociętym nagraniu przesuwał niektóre słowa o 0,6 s. Sprawdzone `silencedetect` na
    oryginale: „I'm” 2,18 s, „Larvae” 28,96 s, „So,” 61,46 s, „The” 55,38 s — stare wyrównanie miało tu błędy
    0,2–0,6 s, na których opierał się storyboard. Poprawki planu: `pull` w `hook` 550→400 ms; kropla w
    `answer` wchodzi na „out” zamiast „switch”, `move` 450→400 ms.
  - Pilot podzielony na `ch01_paris` (bloki 1–4) i `ch02_metamorphosis` (5–8), cięcie nagrania w ciszy na
    31,90 s; `ch02` otwiera się na kadrze z cięcia „twist” (bez wyjść elementów, których w rozdziale nie ma).
    Muzyka jedna (`main`), przejście `none` (to i tak było cięcie). Głosy rozdziałów są w `.gitignore`.
  - `animatic.py` nie jest osobnym poleceniem: `--animatic --chapter <id>` w `build_video.py` robi animatyk
    rozdziału. `--stills` bez `--chapter` przyjmuje czasy w filmie, z `--chapter` — w rozdziale.
- 2026-12-15, Etap 5 v5 (zamknięty):
  - Domeny `history`, `essay`, `science` dostały limity `long_16x9`: 300–2500 słów, 6–150 bloków
    (wcześniej tylko `short_9x16`; bez tego odcinek 16:9 nie przechodził walidacji).
  - Pilot 16:9 `episodes/tulips` (history, en, 2 rozdziały, 426 słów): skrypt ze źródeł Mackay 1841
    (Gutenberg 24518) i Smithsonian 2017 (kopia z web.archive.org); 22 cytaty sprawdzone dosłownie z tekstem źródeł.
    Storyboardy przechodzą reguły statyczne; animatyk na szacowanym czasie łamie reguły czasu (puste 4,5–10 s,
    za dużo tekstu, nakładanie w 16:9), bo brak rycin: API Commons zwraca 429. Czeka na: ryciny, zgodę na głos
    ElevenLabs, drugi utwór muzyczny (plik muzyki nie jest jeszcze ustawiony w `manual/`).
  - Regresja 9:16 aksolotla: pełny draft 65,0 s, -14,1 LUFS, -2,0 dBTP; `watch --continuous` przechodzi.
    `timeline.json` obu rozdziałów przebudowane (wpisy foley).
  - Context7 nie sprawdzony (limit zapytań); kod Remotion używa tylko API już obecnych w repo.
  - Głos pilota tulipanów (zgoda użytkownika): Will, `eleven_v4`, 2 wywołania, 2342 znaki, 90,7 s + 73,1 s.
    Pełny draft 16:9: 163,1 s, -14,0 LUFS, -1,9 dBTP, `subtitles.srt` i `chapters_yt.txt` są.
    `watch --continuous` NIE przechodzi: 14 odcinków zamrożonego obrazu (do 20 s). Przyczyna: sam tekst na pustym
    papierze, napisy 16:9 za małe, wejścia napisów zmieniają za mało pikseli. Bramki nie poluzowałem.
    Potrzebne ryciny (Commons nadal 429) albo rysowane figury; muzyka wciąż zastępcza (jeden utwór).
  - Druga próba (zgoda użytkownika na muzykę: ElevenLabs Music, 75 s, rozdział 2 `archives`): rysowane figury
    `tulip` (stan plain -> broken) i `bulb`, napisy rosną do swojego pola (min. rozmiar świata, maks. 2,2x; 9:16
    bez zmian). Render: 163,1 s, -14,0 LUFS, -2,0 dBTP, dwie muzyki z przejściem. `watch --continuous` nadal
    NIE przechodzi: 19 odcinków zamrożonego obrazu (2,5-9 s). Ten sam błąd po 2 próbach: zatrzymane, pytanie do
    użytkownika. Przyczyna: dryf kamery 1,5% na gładkim papierze nie zmienia pikseli (próg 0,6 średniej zmiany
    na 0,5 s); aksolotl przechodził dzięki fakturze zdjęć. Bramki nie poluzowałem.
  - Trzecia próba (użytkownik: „keep going”, bez wyboru wariantu; wybrałem wariant bez zmiany bramki).
    Zmiana kontraktu storyboardu i timeline: `camera_drift` ma nową wartość `glide` — równy najazd 0,6%/s,
    najwyżej +10%, od nowa po każdym ruchu kamery (`subtle` zostaje domyślne). Pomiar na klatkach 300 px:
    przy figurze w kadrze 0,4-0,6%/s daje zmianę >= 0,6; sam napis na papierze potrzebowałby 1,2%/s (za dużo).
    Pilot tulipanów: `glide` we wszystkich bitach, cebulka w scenach z samymi napisami.
  - Kolejne rendery: 8 -> 4 -> 2 -> 0 zamrożonych odcinków (ruchy kamery na dużych elementach, figury w scenach
    z napisami). Przegląd według `review-video` znalazł pustą kartkę ok. 2 s (137-139 s, „Some of it was real”);
    wyjście ulotek przesunięte na „Prices”. Render końcowy: 163,1 s, 2 rozdziały, zmiana muzyki z crossfade,
    -14,0 LUFS, -2,0 dBTP, `subtitles.srt`, `chapters_yt.txt`; `watch --continuous`: pass. Kryterium etapu spełnione.
  - Otwarte: brak rycin z epoki (Commons 429); rysunki nie mają napisu „Schematic” (brak takiego mechanizmu w Stage,
    dotyczy też aksolotla); muzyka rozdziału 1 to utwór aksolotla; licencję muzyki ElevenLabs potwierdzić przed
    publikacją; pierwsza sekunda filmu to pusta kartka (napis wchodzi na pierwsze słowo).

- 2026-12-15, pakiet publikacji (po zamknięciu v5):
  - Kontrakt `episode.json`: nowy opcjonalny blok `publish` (`summary`, `tags`, `synthetic` [{what, tool}],
    `altered_content`). Nie wchodzi do `input_hash` (nie zmienia obrazu); `studio/package.py` bez niego kończy
    się błędem. Wpisuje go autor odcinka, nic nie jest zgadywane.
  - Pięć propozycji tytułów i tekstów okładki z v3 Etap 6 pominięte: wymagają wzorców konkurencji (Gemini, Etap 1).
  - Pilot tulipanów: `upload.md` pokazuje „Not ready”: szkic, `reviewed: false`, oraz tylko 2 rozdziały —
    YouTube pokazuje rozdziały od 3 znaczników po co najmniej 10 s, więc znaczniki w opisie nie dadzą rozdziałów.

- 2026-12-16, v4 Etap 3 (reguły płynności), część:
  - `STACK_MS` 400 -> 600 ms (plan: najwyżej jeden głośny efekt w oknie 600 ms). Aksolotl łamał to w 3 miejscach:
    `hook` — `pull` przesunięty na „babies?” (zdjęcie osiada w pauzie po pytaniu, 600 ms), `move` zostaje na
    „because”; `belief` — podręcznik wchodzi na „Larvae” zamiast „textbooks” (0,6 s później, razem z werdyktem);
    `answer` (ch02) — usunięty `move` kropli do zwierzęcia: trzy efekty w 0,9 s, kropla zostaje obok z nazwą.
    Tulipany przechodzą bez zmian.
  - Kontrakt świata: wymagane `motion.dur_ms` (domyślny czas każdej akcji) w `worlds/*.json`; kod nie ma już
    własnych czasów. `dur` w storyboardzie zostaje, ale tylko do dopasowania do głosu. `motion` nie trafia do
    `timeline.json` (Remotion dostaje czasy w zdarzeniach), więc kontrakt timeline bez zmian. Krzywe ruchu
    nadal w `remotion/src/stage/state.ts` (przeniesienie wymagałoby zmiany timeline).
  - Reguła „kierunek wejścia zgodny z historią” niesprawdzalna automatycznie (kompilator nie wie, skąd rzecz
    przychodzi w opowieści); zostaje w przeglądzie.
  - Przegląd aksolotla: napis na chwilę zasłania bohatera przy punch-in (26 s, „babies.”) i przy ruchu kamery
    (27,5 s). Było tak wcześniej; napisy nie wiedzą o kamerze. Do poprawy osobno.

- 2026-12-16, v4 Etap 3 c.d.: napisy i paski autorów:
  - Kontrakt `timeline.json`: `CaptionPage` ma opcjonalne `y` (środek strony w pikselach kadru). Kompilator
    (`place_captions`) liczy kamerę tak jak `state.ts` (`camera_at`, bez dryfu) i miejsca rysunków, rycin i nagrań
    w czasie strony; gdy domyślna wysokość 1290 leży na nich średnio > 20% pola napisu, strona idzie na pierwszą
    z 1410 / 1170 / 330, która zmniejsza to do <= 40% i jest wolna przez większość strony. Tylko format z napisami
    wypalonymi (9:16). Aksolotl: przesunięte 2 strony („babies.” 26,1 s i „You see the” 27,3 s); druga zahacza
    o rycinę jaj w ostatnich ~0,15 s, wcześniej leżała na bohaterze całą stronę.
  - `source_strip.size` 26 -> 30 px w `naturalist_table`. Większy pasek dał kolizje 1-54 px w aksolotlu:
    `paris` niżej o 0,006 kadru i 0,95 w 16:9, `eggs` wyżej (0,175), `dumeril` w 16:9 w `top_center`.
  - Uwaga do przeglądów: kafelki `watch` są ok. 0,25 s późniejsze niż podpis (ruch kamery na kafelku „27,5 s”
    zgadza się z modelem w 27,75 s). Nie sprawdzałem przyczyny w `watch.py`.

- 2026-12-16, PR 1 (infrastruktura, cache, niezawodność; bez zmian wizualnych):
  - `code_hash` (cache renderu rozdziału) liczy już tylko moduły, od których zależą klatki:
    `episode.RENDER_MODULES` = `storyboard, layout, geo, captions, config, episode, domain` + `remotion/src/`.
    Zmiana `watch`, `package`, `lint`, `find_assets` itd. nie unieważnia renderów. Uwaga: `audio.py`, `align.py`,
    `mix.py` też są poza listą; ich zmiana nie wymusza nowego renderu (zmiany ich parametrów w `config.py` tak).
  - `config.FORMATS` ma nowe pole `tighten_pauses` (`short_9x16` True, `long_16x9` False). Przy True
    `audio.normalize_voice` skraca pauzy wewnątrz nagrania > 320 ms do 180 ms (`PAUSE_ABOVE_MS`, `PAUSE_TO_MS`,
    cisza < -40 dBFS, przenikanie 5 ms), cisza przed pierwszym i po ostatnim dźwięku zostaje. Dzieje się to przed
    Whisperem, więc cache transkrypcji (klucz = SHA pliku) dotyczy skróconego WAV. Aksolotl 9:16: ch01 −2,5 s
    (10 pauz), ch02 −3,7 s (15 pauz), film 58,6 s. Skrócone pauzy zjadły czas dwóch `still`:
    ch01 „Nobody” 2000 -> 1800 ms, ch02 „I don't” 900 -> 550 ms (pytanie trzyma się krócej).
  - `watch`: kafelki były ~0,23 s późniejsze niż podpis (filtr `fps` zaokrągla do najbliższego slotu i bierze
    ostatnią klatkę slotu, przy 30 fps klatkę 15k+7). Teraz `select` po znaczniku czasu: pierwsza klatka
    >= k/fps. Test z syntetycznym nagraniem z numerami klatek (30 i 25 fps).
  - Commons: ponowienia przy 429/5xx/timeoucie do 4 prób, `Retry-After` (liczba lub data) albo wykładniczy
    odstęp z losowym rozrzutem; User-Agent `AutoScienceStudioBot/2.0 (<STUDIO_CONTACT>) python-requests/x`
    (zasady Wikimedia). Bez `STUDIO_CONTACT` żadne żywe zapytanie do Commons (błąd), działa tylko cache.
    Cache dyskowy `.cache/wikimedia/` (odpowiedzi API `lookup`/`search` i pobrane pliki; odpowiedź z brakującym
    plikiem nie trafia do cache). Oryginał szerszy niż 2400 px -> miniatura `iiurlwidth=2000`, węższy -> oryginał
    (wcześniej zawsze miniatura 1920 z listy „standardowych” szerokości).
  - Usunięte nieużywane `remotion/src/stage/components/QuoteCard.tsx` i `Chart.tsx` (Stage ma własne wersje).

- 2026-12-16, PR 2 „Editorial Look & Feel” (Stage v5.2). Zmiany kontraktów `world.schema.json`,
  `storyboard.schema.json` i `timeline.v5.schema.json` (`types.ts` z `python -m studio.gen_types`).
  Bez nowych hostów (PLAN §5 bez zmian), bez kredytów, bez pobierania; `figures.tsx` zamrożony.
  - **Świat niesie styl.** `world.schema.json`: wymagane nowe obiekty
    - `motion.easing`: `smooth_cubic` (dotychczasowy ruch) | `editorial_snap` (`Easing.out(Easing.poly(4))` dla ruchu,
      `poly(5)` dla wejść; ten sam wzór w `storyboard.EASINGS`, więc kamera i podpisy liczone w Pythonie zgadzają się
      z klatkami);
    - `texture` {opacity, step_fps, blend, vignette}: druga warstwa włókien papieru; ziarno i włókna zmieniają się
      skokowo `step_fps` razy na sekundę (seed = numer kroku), bez `Math.random`;
    - `captions` {font, weight, size, case, halo_px, shadow, active pill|underline, active_fill, active_text}:
      napisy 9:16 bez 12-pikselowego obrysu — tekst w `set.ink`, miękka poświata w kolorze stołu i cień, aktywne
      słowo na pigułce albo podkreślone; `place_captions` liczy wysokość i szerokość strony z tego stylu
      (`caption_metrics`);
    - `cutout` {outline_px, outline_color, roughness, shadow, boil}, `depth` {blur_px, brightness, opacity, ms},
      `title_card` {font, weight, case, scrim, hold_ms {portrait, landscape}};
    - `sets.*.wash`/`gill` (kolory rysunków — wcześniej stałe w Stage), `print.ink`/`ink_soft` (tusz kart cytatu
      i animatyku), `label.font` jako enum `serif|sans|display`.
    `timeline.world` niesie te obiekty; z `motion` tylko `easing` (czasy zostają w kompilatorze).
  - **`cutout`** (rodzaj obsady): wycięty z prawdziwego zdjęcia/ryciny (`source` + `caption` wymagane, nie
    `paper_video`), może być bohaterem, przyjmuje `stamp`, `mark`, `label`. `assets.fetch_cast` wycina tło `u2net`
    (największy kształt; nieczyste wycięcie = błąd, jak dotąd) dla każdego typu źródła; klucz cache `|cutout`.
    Krawędź do AABB: `world.cutout.outline_px` zamiast ramki odbitki. Stage: filtr SVG (feMorphology dilate ->
    feTurbulence/feDisplacementMap = poszarpana biała krawędź -> pod obrazem), `drop-shadow` ze świata, opcjonalny
    „boil” (naturalist: 7 kl./s, ±0,4°, ±1,5 px; ziarno = hash id + krok; dossier: brak).
  - **`title_card`** (rodzaj): `title` ≤ 6 słów (liczba w tytule wymaga twierdzenia), bez layoutu, tylko `enter`
    i `exit`, nie może być celem kamery. Rysowana poza kamerą na całym bezpiecznym kadrze, przyciemnia stół
    (`scrim`). Bez `exit` w storyboardzie kompilator dodaje wyjście po `hold_ms` (9:16 1000 ms, 16:9 2500 ms),
    `why` „a title card holds N ms (world title_card)”. Nie bierze udziału w AABB (brak fałszywych alarmów).
  - **Focus / głębia ostrości**: `timeline.focus` [{at_ms, on, state: active|normal|background}] z
    `storyboard.focus_track`. `enter/push/punch/mark/stamp` na elemencie = on `active`, pozostałe na stole ->
    `background` (poza `map_route`/`route` jako tłem i paskami źródeł); każda inna akcja na elemencie przywraca
    go na `active`; `pull` i `still` -> wszystko `normal`; `exit` usuwa z listy. Stage: `blur(px/scale)`,
    `brightness`, `opacity` ze `world.depth`, przejście `depth.ms`. `punch` dodałem do listy z zadania (jest
    głośnym akcentem tak samo jak `push`).
  - **Drugi świat `worlds/modern_dossier.json`**: #14171C / #0B0D10, akcent #38BDF8, pieczątka #F43F5E, etykiety
    i napisy Inter Tight, `editorial_snap`, krótsze czasy (enter 320 ms), napisy z pigułką, cutout bez boil.
    Klucze zestawów zostają `light`/`dark`, więc ten sam storyboard kompiluje się w obu światach (test).
    Audyt: brak 6-cyfrowych kolorów i `Math.random` w `Stage.tsx`, `state.ts`, `Captions.tsx`, `Grain.tsx`
    (test); kolory światów nie występują w `studio/*.py` (test); animatyk bierze paletę z `print`/`stamp`/`accent`.
    Zostały stałe niezależne od świata: font cyfr/pieczątki (display), font pasków źródeł (body), gradient
    powierzchni, kolory w zamrożonym `figures.tsx` (tulipany).
  - Poprawka przy okazji (wyszła na klatkach z cutoutem): teksty obok elementu węższego niż 200 px miały stałe
    700 px i wychodziły poza kadr. Teraz zawijają się do krawędzi bezpiecznego kadru (`layout.BESIDE_TEXT_W`,
    ten sam rachunek w `boxes` i Stage).
  - Znane ograniczenie: `place_captions` omija ciała elementów, nie ich paski źródła; pasek tuż nad napisem
    może się z nim prawie stykać (klatka demo dossier 6,4 s). Bez zmian w tym PR. **Naprawione w PR 3.**
  - Weryfikacja: Context7 przekroczył limit — API (`Easing.poly/out/inOut/bezier`, `staticFile`) sprawdzone w
    lokalnych `.d.ts` Remotion 4.0.549. Pilot aksolotla przebudowany `--draft --offline` (9:16, naturalist),
    `watch --continuous`: Gate pass. Demo (storyboard z testu: odbitka + cutout Duméril z `u2net` + karta
    „6 MONTHS LATER” + tally) wyrenderowane w obu światach: `docs/previews/stage52/`.
- 2026-12-16, PR 3 „Multi-Niche Sourcing & Storyboard Auto-Planner” (Stage v5.3):
  - **Napisy omijają paski źródła.** `_subject_spans` dodaje do każdego elementu z paskiem (`looks[on].strip`)
    osobny zakres `"<id>#strip"` (ostatnie pole `layout.boxes`). `place_captions` liczy osobno udział próbek, w
    których pudełko napisu powiększone o `STRIP_GAP` = 12 px dotyka paska; wysokość „czysta” to ≤ `STRIP_TOUCH`
    = 15% strony. Pasek jest cienki, więc próg zasłonięcia (20%) go nie łapał. Napis zostaje na domyślnej
    wysokości, gdy ta jest czysta i mało zasłonięta; inaczej przechodzi na najlepszą czystą. Skutek w repo: 3 strony
    napisów pilota aksolotla (3,1–6,8 s) przeszły na y 1410 (klatki obejrzane); demo dossier 6,4 s:
    `docs/previews/stage53/dossier_t06.40_caption_clear_of_strip.jpg`.
  - **Nowe źródła obrazu** `met_object` (The Met, CC0), `pexels_photo`, `pexels_video` (cel = numeryczne id).
    Wspólny cache dyskowy `studio/sources/diskcache.py` (wikimedia też z niego korzysta). `http.get` przyjmuje
    `headers` i listę dozwolonych statusów (`ok=(200, 206)` dla zapytań Range). `config` wczytuje `.env`
    (prosty KEY=VALUE, nie nadpisuje zmiennych środowiska). Wideo z Pexels: plik HD mp4 najbliższy kadrowi
    (1080×1920 albo 1920×1080, porównanie dłuższego i krótszego boku) → `transcode_video`; klucz cache zawiera
    `|WxH`. Brak klucza = `AssetError` z instrukcją **przed** pobraniem czegokolwiek (`assets.required_keys`,
    także w `--stage validate`).
  - **Licencja Pexels** to osobna klasa „Pexels” (ranga 3, nie CC0): przechodzi tylko, gdy domena ma ją w
    `licensing.allowed`; bez domeny jest odrzucana jak każda licencja spoza CC0/PD/CC BY.
  - **Interpretacja zadania (do potwierdzenia przez użytkownika):** listy „providers” z zadania trafiły do
    nowego pola `domain.visual_policy.providers` (skąd wolno brać obraz), a nie do `verification.providers`
    (skąd pochodzą cytaty twierdzeń). Gdybym je wpisał do weryfikacji, science straciłaby ścisłe źródła cytatów.
    science: wikimedia, europepmc, doi, manual; history: + met; essay: + met, pexels (`allow_stock_broll: true`,
    licencja „Pexels”). `domain.check_visual_sources` w walidacji odrzuca źródło spoza listy; `load_domain`
    odrzuca pexels bez `allow_stock_broll` i bez klasy „Pexels”.
  - **`studio/find_assets.py`**: `--source commons|met|pexels`, `--video`, `--orientation`; każdy wynik kończy się
    gotowym `source: {...}` do wklejenia w obsadę.
  - **`studio/draft_storyboard.py`**: pierwszy storyboard ze skryptu i czasów słów (wyrównany głos albo estymata
    z `--draft`). Bity 3,5–5,5 s cięte po zdaniach, każdy z pytaniem, zadaniem, kotwicą i `why`; strefy na zmianę
    (grid_2x1_a/b, left_half/right_half, top_center/bottom_center); co 15–20 s karta tytułowa (zmiana sekcji)
    albo `pull`. Twierdzenia → `quote_card` (cytat słowo w słowo, obcięty na słowie) / `chart` (≥ 3 wartości z
    twierdzenia, wszystkie potwierdzone) / `tally`; liczby tylko potwierdzone. Pętla naprawcza ≤ 5 rund na
    prawdziwym `check()` + `compile_timeline()`: kolizja → strefa podpowiedziana przez kompilator; za dużo
    tekstów → bez drugiej etykiety; > 4 s bez zmiany → nowe słowo w wolnej strefie, rozwinięcie cytatu/wykresu
    albo mikro-`push` (zoom 1,15) cofany `pull` na początku następnego bitu; nakładanie się akcji → późniejsze
    słowo. Błędy, których nie umie naprawić = wyjście ≠ 0. Nie nadpisuje `storyboard.json` bez `--overwrite`.
    Słowa bez kotwicy (np. „He”, które `find_anchor` dopasowuje do „heard”) zostają w poprzednim bicie.
    Szkic jest tylko tekstowy; prawdziwy materiał i reżyserię dokłada skill `.claude/skills/plan-storyboard`.
  - Integracja (offline): kopia `episodes/tulips` → szkic `ch01_bulb` w `modern_dossier` na wyrównanym głosie:
    2 rundy, 0 błędów, 17 bitów; `--stage validate` i `--stage timeline` (16:9 i 9:16) bez błędów AABB.
    Oryginał w repo bez zmian; kopia usunięta.
  - Timeline'y tulipanów w repo przekompilowane (były sprzed PR 2: brakowało pól świata `wash`/`gill`/`ink`).
- 2026-12-16, test dymny PR 3 na żywo (bez kredytów):
  - Met: `GET /public/collection/v1/search` zwraca **HTTP 410** („retired on 2026-10-01”, odpowiedź samego Met, nie
    proxy). Wyszukiwanie przeszło na `/v1.1/search` (stronicowane `limit`/`offset`, odpowiedź `{total, objectIDs}`);
    `/v1/objects/<id>` działa bez zmian. Po poprawce: `find_assets "rembrandt portrait" --source met` → 8 obiektów
    CC0; `lookup` + Range + `download` z `images.metmuseum.org` działają; cache w `.cache/met/{search,objects,size,files}`.
  - Met stoi za Imperva: `curl` z domyślnym User-Agentem dostaje stronę blokady (403); nasza sesja `http` z
    własnym User-Agentem przechodzi (200).
  - `primaryImageSmall` ma ok. 500–600 px (np. 515×625 przy oryginale 3298×4000): za mało na odbitkę w kadrze 16:9.
    Reguła „> 2400 px → mała” pochodzi z zadania; do decyzji użytkownika. **Decyzja użytkownika (2026-12-16):**
    zawsze pełny `primaryImage`, skalowany w Pythonie (Pillow, Lanczos, JPEG q92) do 2400 px na dłuższym boku przed
    zapisem w `.cache/met/files/` (`met.shrink`). Odczyt rozmiaru zapytaniem Range usunięty (niepotrzebny).
    Na żywo: Hogarth „The South Sea Scheme” (396205) → 2400×1915.
- 2026-12-16, odcinek testowy `south_sea_1720` (essay, modern_dossier, 9:16, 1 rozdział, ~65 s, `--draft`, bez
  kredytów; Pexels pominięty — Pexels nie wydaje już kluczy automatycznie, `pexels.py` zostaje opcjonalny):
  - **Regresja z PR 1 w Commons (naprawiona):** PR 1 usunął `STANDARD_WIDTHS`, więc plik ≤ 2400 px szedł jako oryginał z
    `upload.wikimedia.org` (dla tej chmury HTTP 429, Retry-After 600). Do tego Commons zmienił zachowanie: dla
    niestandardowej szerokości (nasze 2000 px) zwraca oryginał oznaczony `utm_content=thumbnail_unscaled` zamiast
    miniatury. Teraz `THUMB_WIDTH = 1920` (szerokość standardowa), miniaturą jest tylko adres z `/thumb/`, a gdy jej
    brak, `lookup` pyta o kolejną standardową szerokość poniżej oryginału (najwyżej 2 zapytania). Testy w
    `tests/test_sources.py`. `STUDIO_CONTACT` = adres repozytorium (w `.env`, poza gitem).
  - Wycinanie postaci z ryciny Hogartha: 4 próby, wszystkie odrzucone przez `make_cutout` („not clean”) — kreska
    ryciny nie ma tła do oddzielenia. Bohaterem-wycinanką jest moneta „Two guineas of George I” (Met 211376).
  - Błąd znaleziony przy budowie: `storyboard._claimed_numbers` czytał `c["quote"]` — twierdzenie bez cytatu
    (dozwolone w essay) wywracało kompilator. Naprawione (`c.get`), test w `test_draft_storyboard.py`.
  - `draft_storyboard`: mikro-push przed kartą tytułową jest cofany `pull` w tym samym bicie (następny bit nie może
    zacząć się od `pull`).
  - Liczby kursu (128, 550, ~1000, 150 funtów) z artykułu Wikipedii o South Sea Company — nie do sprawdzenia z tego
    kontenera; w `review.md` jako do ręcznej kontroli (warto porównać z Frehen, Goetzmann i Rouwenhorst 2013).
  - Przegląd renderu (`watch --continuous` + arkusze): pasek źródła rósł razem z pushem kamery i wystawał przycięty
    u dołu kadru — `Stage.tsx` wygasza go między 1,25× a 1,6× i przywraca przy `pull`. Dwie puste przerwy w kadrze
    (przed salą South Sea House i przed monetą) skrócone wcześniejszym wejściem elementów.
  - Bramka `watch` na drafcie bez lektora: obraz przechodzi (brak zamrożonych odcinków), ale dźwięk pada na regule
    ciszy — draft jest celowo niemy (0 kredytów ElevenLabs). To oczekiwane, nie błąd; bramka zostaje bez zmian, bo
    dla wersji finalnej cisza ma być błędem. Uwaga: `assemble` podbija niemal pusty premiks (−47 LUFS) o ~33 dB do
    −14 LUFS, więc w drafcie słychać wzmocnione efekty świata — do rozważenia: nie normalizować głośności draftu bez głosu.
  - Pexels: `api.pexels.com` osiągalny (401 bez klucza, od Pexels). Brak `.env` w kontenerze, więc brak
    `PEXELS_API_KEY`: CLI kończy się instrukcją, kod 1, bez zapytania. Prawdziwe zapytanie czeka na klucz.

- 2026-12-17, PR `v5/archive-and-auto-assets` (gałąź od `claude/v2-plan`, bo PR #2 nie był jeszcze zmergowany do
  `main`, gdy praca się zaczęła):
  - **Miks niemego draftu** (`mix.finish(..., voiced=False)`, `assemble`): gdy żaden rozdział nie ma głosu, nie ma
    normalizacji do −14 LUFS — efekty świata zostają na swoich poziomach (zamiast +33 dB), limiter zostaje. Wynik ma
    `"normalized": false`. Test `test_a_silent_draft_keeps_its_effect_levels`. Na `south_sea_1720`: wzmocnienie
    0 dB, −46,9 LUFS (wcześniej +32,9 dB do −14,1). `watch` przy filmie `*_draft` z `"normalized": false` w swoim
    `.json` pomija LUFS i ciszę (cichy szkic nie ma ich jak spełnić) i pisze to w raporcie; obraz bez zmian w bramce.
  - **Internet Archive** (`archive_video`, nowy dostawca `archive` w `history` i `essay`; `science` bez zmian):
    kontrakt `storyboard.schema.json` (enum `source.type`) i `domain.schema.json` (enum `providers`) rozszerzone.
    - Licencja z `licenseurl`, ściśle (§5).
    - Na żywo okazało się, że otwarte uploady pełne są cudzych filmów z deklarowanym „CC0”/„CC BY”: re-upload
      z YouTube (`yt-5s.com-…`, `videoplayback…`) i film fabularny Shaw Brothers z „CC BY 4.0”. Dlatego:
      re-uploady z platform są odrzucane zawsze, a wyszukiwanie domyślnie idzie tylko w kolekcjach kuratorowanych
      (`prelinger`, `universal_newsreels`, `FedFlix`); `find_assets --any-collection` otwiera resztę z ostrzeżeniem
      przy każdym wyniku. To odstępstwo od zadania („filtr otwartych licencji” bez kolekcji) — zawęża wyniki.
    - Plik: MP4 przed WebM przed Ogg, 720–1080 px, ≤ 150 MB; oryginały MPEG2 nigdy. `transcode_video` dostał
      `limit_s`: z długiego filmu transkodowany jest tylko początek do końca ostatniego segmentu (+1 s).
    - Test na żywo: `find_assets "stock exchange 1920s" --source archive` → „What Makes Us Tick” (1952, Prelinger,
      Public Domain, 640×480, 69 MB). W latach 20. nic nie przechodzi (filmy fabularne > 150 MB), więc wyszukiwanie
      powtarza się bez zawężenia dekady. Pobranie + transkodowanie do niemego H.264 30 fps sprawdzone (15 s).
  - **`draft_storyboard --fetch-candidates`**: co 2–3 bity, w bicie z samą etykietą i nazwą własną, szuka u
    dostawców domeny (archive → met → wikimedia, z rotacją) i wstawia `print` / `footage` w tej samej strefie;
    proporcje znalezionych plików idą do kompilatora (AABB liczy się na prawdziwych rozmiarach, gdy są znane).
    Zapytanie: nazwy, potem słowo kluczowe, bez liczb i powtórzeń; bit bez nazwy nie jest szukany. Test na żywo
    na `south_sea_1720`: 6 kandydatów, 0 błędów po 2. rundzie naprawy, ale trafne tylko 2 z 6 (np. „George” →
    George Washington). To są kandydaci, nie wybór — skill `plan-storyboard` każe obejrzeć każdego.
- 2026-12-17 — `south_sea_1720` z głosem (zgoda użytkownika na jedno wywołanie): Will, `eleven_v4`, 970 znaków,
  488,5 kredytu, 72,9 s nagrania → 63,8 s po skróceniu pauz, dopasowanie 97%. Draft: −14,1 LUFS, −2,9 dBTP,
  `watch --continuous` przechodzi. Przegląd arkuszy znalazł błędy, których niemy draft nie pokazywał:
  - **Teksty rysowane poza kadrem.** Etykieta pod elementem, który wypełnia kadr, i pieczątka na górze ryciny po
    zbliżeniu na jej róg nigdy nie były widoczne („William Hogarth”, „LONDON 1720”; w tulipanach „Viceroy”).
    Nowa reguła kompilatora `texts_off_frame`: etykieta (środek jej linii) i pieczątka liczone kamerą z
    `camera_at`, poza kadrem = błąd. Storyboardy: pieczątka przeniesiona na całą rycinę; w tulipanach odjazd
    kamery przed etykietą.
  - **Znaczniki rosły z kamerą.** Grubość linii i promień były w jednostkach elementu: przy zbliżeniu ×9,65
    podkreślenie miało ~106 px i szerokość większą niż kadr, pieczątka — czcionkę ~480 px. `Stage.tsx`: na ekranie
    linia ≤ 26 px, znacznik ≤ 260 px, pieczątka ≤ 110 px; przy zwykłych zbliżeniach bez zmian.
  - Storyboard: trzy podkreślenia inskrypcji na swoich słowach zamiast jednego; wejścia przesunięte tak, by
    reguła 600 ms (STACK_MS) przechodziła na prawdziwych czasach.
  - Zostaje: napis na pełnoekranowej rycinie zachodzi na podkreślenie „SOUTH SEA” (place_captions nie ma
    wolnego miejsca); ostrzeżenie o bloku 1 powtarzającym cytat; 9 twierdzeń czeka na sprawdzenie w `review.md`.
- 2026-12-17 — Plan v6, etap B (B1, B2):
  - **B1: build offline nie kasuje sprawdzonych cytatów.** `verify_script(..., review=)` wczytuje kolumnę
    „Quote check” z ostatniego `review.md` i offline zostawia status QUOTE_IN_FULLTEXT / QUOTE_IN_ABSTRACT /
    QUOTE_NOT_IN_SOURCE, gdy blok, narracja, twierdzenie i cytat są te same. Zmieniony wiersz dostaje świeży
    status offline. Sprawdzone na aksolotlu i south_sea: `review.md` bez zmian po buildzie offline.
  - **B2: pusty stół po cięciu.** Nowa reguła kompilatora `empty_stretches` (`MAX_EMPTY_MS = 400`): dłużej
    niż 0,4 s bez żadnego elementu na stole = błąd z poleceniem, by następny element wszedł na słowie cięcia.
    Poprawione storyboardy: south_sea (fall, gold, outlived), tulipany ch01 (sailor, leiden, prices) i ch02
    (mackay, wyjścia goldgar/dug w bicie „none”, back). Wszystkie odcinki kompilują się bez błędów.
  - **Odstępstwo: `draft_storyboard` nie spełnia reguły B2.** Dwie próby, by planer trzymał stół pełny,
    rozbiły inne reguły (STACK_MS, 4 s bez ruchu, nakładanie AABB) i zostały cofnięte (zasada 2 prób).
    `compile_timeline(..., empty_limit_ms=None)` wyłącza regułę tylko we własnej kompilacji planera; planer
    wypisuje każdy pusty odcinek jako „[draft] to fix before building”. `build_video` reguły nie wyłącza,
    więc szkic z pustym stołem nie zbuduje się bez poprawki ręcznej. Do decyzji użytkownika: przebudowa planera.
  - **B3: napisy omijają znaczniki.** `place_captions(..., marks=mark_spans(...))`: znacznik żyje od akcji do
    końca bitu (jak w state.ts), a jego prostokąt liczony jest jak w `Stage.tsx` Marks (promień ≤ 260 px na
    ekranie). Strona napisu, która dotyka znacznika (z marginesem 16 px) przez > 15% czasu, idzie na inną
    wysokość; gdy wszystkie wysokości zasłaniają znacznik, kompilacja kończy się błędem. W south_sea zmieniły
    się 3 strony (11,3–12,6 s: „Sea,” pod podkreśleniem, „in 1720.” na górę); inne odcinki bez zmian.
  - **B4 (część): `studio/grid.py`.** Siatka współrzędnych na elemencie, w ułamkach całego pudełka tak jak
    `point` w `Stage.tsx` (obraz `object-fit: cover`, ramka papieru wliczona; wycinanka bez ramki, z marginesem
    obrysu). Linie co 0,05 / 0,10 (w `--region` gęściej), etykiety na czterech brzegach z obrysem. `--with-marks`
    rysuje znaczniki z `storyboard.json` o rozmiarze z chwili, w której gra je timeline (liczba znaczników w
    storyboardzie i timeline musi się zgadzać, inaczej błąd „compile the timeline first”). Footage: `--time` =
    sekundy w pliku źródłowym. Odstępstwo od §14: nie dodaje opcji `--grid` do `--stills`; zamiast tego osobny
    moduł, bo punkt czyta się z obrazu elementu, nie z kadru po ruchu kamery. Pole `size` dla znaczników
    (krótsze podkreślenie pod krótkim słowem) nie jest zrobione — zostaje w B4.
    Użycie na south_sea: podkreślenie „1720” z (0,8425; 0,5285) na (0,852; 0,523), tuż pod cyframi; klatka
    13,2 s z Remotion zgodna z siatką, kompilacja (z regułą B3) bez błędów.
  - **B4 (druga część): pole `size` znacznika — zmiana kontraktu.** `storyboard.schema.json`: akcja `mark`
    dostaje opcjonalne `size` (0,03–0,8; szerokość znacznika jako ułamek szerokości elementu, ta sama skala co
    siatka). `timeline.v5.schema.json`: zdarzenie niesie `size`; `types.ts` wygenerowany na nowo. Bez `size` —
    dotychczasowy rozmiar (r = szósta część elementu, ≤ 260 px na ekranie), więc stare storyboardy się nie
    zmieniają. Z `size` znacznik ma dokładnie tę szerokość, niezależnie od kamery (bez limitu 260 px):
    r = size·w / rozpiętość kształtu (podkreślenie 3,2r, kółko i krzyżyk 2r, strzałka 2,4r). Jedno źródło:
    `storyboard.mark_radius` (B3 i `studio.grid --with-marks`) i ta sama formuła w `Stage.tsx` (`MARK_SPAN`).
    Zakres sprawdza schemat w `storyboard.check`; `size` przy akcji innej niż `mark` = błąd.
    south_sea: „1720” size 0,055 w (0,855; 0,523); „DESTRUCTION OF” 0,14; „SOUTH SEA” 0,13 w x 0,862 (te dwa
    wyglądały tak samo, ale ich długość zależała od zbliżenia); kółko przy diable 0,16 — wcześniej wychodziło
    za lewą krawędź ryciny. Kółko karuzeli bez zmian. Kompilacja z B3 bez kolizji, `watch` przechodzi.
- 2026-12-17 — Etap A `south_sea_1720`, decyzje właściciela (0 kredytów):
  - Blok 1 zostaje: „Read it:” celowo odczytuje inskrypcję. **Zmiana kontraktu skryptu:** twierdzenie może mieć
    `read_aloud: true` (`chapter_script.schema.json`); lint nie prosi wtedy o przeredagowanie cytatu. Bez tego
    pola build bez `--draft` zablokowałby się na ostrzeżeniu wbrew decyzji.
  - **Bramka werdyktów (Etap A pkt 3):** build bez `--draft` wymaga `OK` w każdym wierszu `review.md`
    (`verify.rows_not_ok`), nie tylko `meta.reviewed`. `studio.package` wypisuje te wiersze w „Not ready”.
  - Muzyka: `manual/archives.mp3`, kopia `tulips/manual/archives.mp3` (ElevenLabs Music, 75 s, już opłacona).
    **Licencja ElevenLabs Music dla planu Starter nadal niepotwierdzona — przed publiczną publikacją potwierdzić
    albo podmienić podkład na YouTube Audio Library.** Zapisane w nowym opcjonalnym polu
    `publish.before_public` (`episode.schema.json`): każda pozycja jest w `upload.md` pod „Not ready”, nigdy w
    opisie. `publish.synthetic`: głos (ElevenLabs) i muzyka (ElevenLabs Music) — wcześniej lista była pusta.
  - `review.md`: podpis Dividend Hall z datą „1808–10” (nie sugeruje 1720); twierdzenie #5 poprawione z
    „Whel Ride” na „Who'l Ride” (odczyt z `studio.grid`). Werdykty OK: wiersze 1, 2, 3, 5, 8, 9. Wiersze 4, 6, 7
    (ceny 128/550/1000, Diabeł i Fortuna, 150 £) czekają na właściciela; `meta.reviewed` zostaje `false`.
  - Draft z głosem i muzyką: 63,8 s, −14,1 LUFS, −2,3 dBTP, `watch --continuous` przechodzi (głośność i cisza
    sprawdzane, film jest normalizowany).
- 2026-12-17 — przegląd draftu `south_sea_1720` przez właściciela (5 poprawek, 0 kredytów):
  - **Napisy omijają etykiety i wjazd elementu.** `_subject_spans` modeluje teraz wjazd z boku (Stage.tsx: 700 px od
    dołu, krzywa `appear` świata, kroki 40 ms) i etykietę pod elementem (`<id>#label…#strip`, od `label` do kolejnej
    etykiety lub wyjścia). `STRIP_TOUCH` 0,15 → 0: napis nie dotyka paska ani etykiety nawet w trakcie wjazdu.
    18 s: „nation's debt for” idzie na 1410, etykieta DEBT FOR SHARES zostaje czysta. 17 s: pasek monety
    przejeżdżał przez każdą wysokość napisu, więc moneta przy „trick:” wchodzi przez `from: fade`.
  - 52 s: pieczątka `1717` ma własny beat `date` od „First”; znaczniki żyją do końca beatu, więc kółko znika, zanim
    pieczątka spadnie.
  - 43 s: wykres `fall` wchodzi pod kartą THE FALL (na „stopped”), słupki rosną od „By” (220 ms po zejściu karty)
    do „150” (`dur` 2200). Wcześniej przez 1,6 s była sama pusta siatka.
  - **Zmiana kontraktu:** nowa akcja `hush` (`storyboard.schema.json`; domyślnie 1500 ms, bez `on`): muzyka
    schodzi do ciszy (rampy 0,35 s), obraz idzie dalej, inaczej niż `still`, który zatrzymuje obraz i ścisza tylko
    o 12 dB. Timeline dostaje opcjonalne `audio.hushes` (`timeline.v5.schema.json`, `types.ts`). Użyte na
    „Then the music stopped.” (41,42–42,92 s; podkład tam −59 dB).
  - Miks dla wszystkich odcinków: `MUSIC_DB` −6 → −5, przyciszanie pod głosem `ratio` 3 → 2. Na tym filmie muzyka
    pod głosem +3,3 dB (−31,5 → −28,2 dB), w pauzach +2,8 dB. Integracja nadal −14,1 LUFS.
  - Podsumowanie w `episode.json` bez „A test episode…”.
- 2026-12-17 — `south_sea_1720` zatwierdzony przez właściciela: werdykty #4 OK, #6 „OK (skrótowy opis sceny na
  rycinie)”, #7 OK; `meta.reviewed: true` ustawione na jego polecenie. Bramka wydania przyjmuje `OK` i
  `OK (dopisek)` (`verify.OK_VERDICT`). 0:41: moneta schodzi ze stołu na „Down” (beat `devil`), więc przy odjeździe
  kamery na „crowd” jej pasek nie przecina napisu. Finalny build bez `--draft`: `final_short_9x16.mp4`, 63,8 s,
  −14,1 LUFS, −2,0 dBTP, `watch --continuous` przechodzi. PR #4 nadal niezmergowany: gałąź wypchnięta, draft PR #5
  na bazie `v5/archive-and-auto-assets`.
- 2026-12-17 — **Potok sprawdza fakty i kolizje sam; człowiek dostaje tylko wyjątki.** (zmiana kontraktów: domena,
  `review.md`)
  - `studio/facts.py` + `verify.machine_check`: kolumna `review.md` „Quote check” → „Check” z `AUTO_OK (jak)` albo
    `NEEDS_HUMAN (dlaczego)`. AUTO_OK: cytat w pełnym tekście/abstrakcie (Europe PMC), który niesie liczby
    twierdzenia; albo rekord Met / Commons (cache `.cache/met/`, `.cache/wikimedia/api`; online tylko hosty z §5),
    w którym jest tytuł obiektu, każda liczba twierdzenia (daty), cytat i każde słowo treści twierdzenia, oraz
    licencja. Reszta NEEDS_HUMAN z powodem. Werdykty właściciela przeżywają przebudowę (klucz bez kolumny Check).
  - Bramka wydania (`rows_not_ok`): `OK` / `OK (dopisek)` albo pusty werdykt przy `AUTO_OK`. Blokują: NEEDS_HUMAN bez
    werdyktu, `OVERSTATED`, `CONTRADICTS`, `UNSUPPORTED` i każdy inny tekst (także przy AUTO_OK).
  - Domena: nowe wymagane pole `verification.require_quote_for_numbers` (true w science, history, essay).
    `script.numbers_without_quote` w `check_script`: liczba z narracji, którą niesie tylko twierdzenie bez cytatu
    (poza rekordem Met/Commons, sprawdzanym maszynowo), to błąd `--stage validate`, także w `--draft`, czyli przed
    głosem. `prompts/research.md`: liczba zawsze w cytacie; Wikipedia to trop, nie źródło liczby.
  - `place_captions`: paski źródeł i etykiety próbkowane co klatkę z dryfem kamery (port `driftAt` ze `state.ts`),
    ukryte przy zoomie ≥ 1,5 (stripFade); przejściowy dotyk przesuwa napis, a bez wolnej wysokości kompilacja staje.
    Stary storyboard south_sea (moneta schodzi na „6:Then”) daje teraz błąd „40.40s: the caption 'to the crowd.'
    touches a source strip or label at every height (first at 40.97s…)”; poprzedni kod go przepuszczał.
  - Skutek: `south_sea_1720` nie przechodzi już `--stage validate`: ceny 128, 550 i 150 (bloki 3 i 6) stoją na
    `wiki_south_sea` bez cytatu. Potrzebny cytat ze źródła pierwotnego (np. Frehen, Goetzmann i Rouwenhorst 2013)
    albo zgoda na nowy host. Finalny MP4 zbudowany wcześniej zostaje, ale nowy build wymaga tej poprawki.
    Z 9 wierszy offline: AUTO_OK 2 (moneta Met 211376, rycina Met 396202), NEEDS_HUMAN 7 (z werdyktami właściciela).
    `axolotl`: 14 z 15 AUTO_OK (wiersz 1: rok 1865 nie stoi w cytacie). `tulips`: wszystkie NEEDS_HUMAN (książka i
    artykuł bez tekstu w dozwolonych hostach).
  - Propozycje hostów (tylko do zgody właściciela, nie dodane): `en.wikipedia.org` (tekst artykułu: znalezienie
    zdania z ceną), `api.crossref.org` (metadane DOI prac historycznych), `api.openalex.org` (abstrakty i otwarte
    wersje prac spoza Europe PMC).
- 2026-12-17 — **OpenAlex, Crossref i Wikipedia w weryfikacji; ranga źródła; liczebniki słowne.** (zmiana kontraktów:
  domena, `episode.json`, kolumna Check w `review.md`)
  - Domena: nowe wymagane pole `verification.lookups` (science: europepmc, openalex, crossref; history i essay:
    + wikipedia) i provider `wikipedia` w history/essay. `load_domain` odrzuca `strict_quote` z Wikipedią.
  - `episode.json`: typ źródła `wikipedia` (wnioskowany z adresu `en.wikipedia.org/wiki/`) i opcjonalne `tier`
    (`primary`/`secondary`; domyślnie Wikipedia = secondary, reszta = primary; Wikipedia jako primary to błąd).
    `check_sources` odrzuca Wikipedię w science, także oznaczoną jako `url`.
  - `verify.py`: DOI bez pełnego tekstu → abstrakt z OpenAlex, potem Crossref; Crossref: DOI niezarejestrowany = błąd,
    rok z cytowania spoza lat Crossref = `NEEDS_HUMAN`; brak Crossref (offline, brak cache) niczego nie przesądza.
    Wikipedia: tekst artykułu, cytat znaleziony = `QUOTE_IN_ARTICLE`. Komórka Check: `AUTO_OK (primary: …)` (praca,
    abstrakt DOI, rekord Met/Commons) albo `AUTO_OK (secondary: QUOTE_IN_ARTICLE)`. Cytat nieobecny w tekście, który
    dało się przeczytać, blokuje build w każdej domenie. Bramka wydania przyjmuje oba AUTO_OK.
  - `require_quote_for_numbers` widzi też liczby słowne (`script.spoken_numbers`: skale hundred…trillion, „and a
    half”, „half a million”, dozen, -fold, „thousands of” jako rząd wielkości). Liczba słowna bez żadnego twierdzenia
    też jest błędem (verify widzi tylko cyfry).
  - `south_sea_1720`: cofnięte `meta.reviewed` (false) i werdykty #4, #6, #7. `wiki_south_sea` = typ `wikipedia`,
    `tier: secondary`, rewizja 1390391563. Abstrakt Frehena, Goetzmanna i Rouwenhorsta (OpenAlex, wersja NBER
    w15332; Crossref dla JFE 2013 bez abstraktu) nie podaje cen, a PDF jest na `www.nber.org` (poza §5), więc ceny
    mają cytaty z Wikipedii. Twierdzenia bloków 2, 3 i 6 przepisane pod cytaty (narracja bez zmian, głos zostaje):
    blok 3 rozbity na dwa (128/550 i 1000), z bloku 6 usunięty rok 1720, którego cytat nie zawiera.
    Wynik na żywo: 10 wierszy, AUTO_OK primary 2 (Met 211376, Met 396202), AUTO_OK secondary 4 (Wikipedia), NEEDS_HUMAN 4
    (rok 1720 i inskrypcja tylko na rycinie; „headquarters” spoza opisu Commons; dwa opisy sceny ryciny bez tytułu
    obiektu w twierdzeniu). Werdykt brakuje w wierszu 7 (diabeł i Fortuna), więc odcinek nie przechodzi bramki
    wydania, dopóki właściciel go nie oceni i nie ustawi `reviewed`. Bramka źródeł przed głosem przechodzi.
    `tulips`: 22 wiersze NEEDS_HUMAN (Mackay na `www.gutenberg.org`, Smithsonian na `www.smithsonianmag.com`).
    `axolotl` (na żywo): 14 z 15 AUTO_OK primary.
- 2026-12-17 — **south_sea_1720 zamknięty, silnik zamrożony.** Właściciel ocenił wiersz 7 (diabeł i Fortuna):
  „OK (skrótowy opis sceny na rycinie)” i ustawił `meta.reviewed: true`; finalny render bez `--draft` z tym samym
  głosem i `manual/archives.mp3` (0 kredytów ElevenLabs). Hostów `www.gutenberg.org`, `www.nber.org`,
  `www.smithsonianmag.com` nie dodajemy; po tym kroku nie zmieniamy silnika weryfikacji bez nowej decyzji właściciela.
  - **Zasada na przyszłość:** host nie nadaje rangi. Gdyby kiedyś doszedł `gutenberg.org`, tekst z niego dostaje
    rangę z deklaracji źródła (`tier` w `episode.json`), nie z adresu: Mackay (1841) opisuje wydarzenia z lat 30.
    XVII w. z drugiej ręki, więc pozostaje `secondary`, choć to stara książka. Adapter takiego hosta nie może
    wnioskować `primary`; domyślną rangę z adresu ma dziś tylko Wikipedia (zawsze `secondary`).
- 2026-12-17 — **Test `long_16x9` na zamrożonym silniku (`longform_test_atlantic_cable`): twardy błąd w `assemble`,
  build zatrzymany, silnik bez zmian.** 4 rozdziały, 684 słowa, `--draft`, 0 kredytów.
  - **Błąd blokujący (nie łatany):** `assemble._join_video` robi cięcie (`transition_in: none`) w filmie, który ma
    też xfade, jako `xfade` 1 ms z `offset = start_s` rozdziału. To dokładnie koniec dotychczasowego łańcucha, a
    ffmpeg 6.1.1 przy `offset + duration` choćby o ułamek klatki dalej niż koniec pierwszego wejścia po cichu pomija
    drugie wejście. Wynik: `final_long_16x9_draft.mp4` ma 189,67 s zamiast 258,6 s, brak całego ch04, a `assemble`
    zgłasza 258,6 s, wpisuje ch04 do `chapters_yt.txt` (3:10) i kończy kodem 0 (cichy błąd). Granica ch02→ch03 przeszła
    przypadkiem zaokrąglenia. Odtworzenie bez silnika: dwa klipy testsrc 2 s + 1 s, `xfade=duration=0.001:offset=2.000`
    (i 1.999) → wynik 2,0 s; `offset=1.95` → 2,97 s. Propozycja poprawki (czeka na zgodę): cięcia łączyć `concat`
    (lub `trim` + `concat` po xfade), a po złożeniu porównać długość pliku z `place()` i przy różnicy > 1 klatki
    kończyć błędem.
  - `subtitles.srt`: ostatnia strona napisów ch01 (62,402–63,032 s) nachodzi na pierwszą ch02 (od 62,767 s) o 265 ms
    na granicy xfade; `srt()` nie przycina stron do `start_s` następnego rozdziału.
  - `map_route` w 16:9 (strefa `center`): mapa wyrenderowana zbyt blisko — widać tylko Nowofundlandię, trasa wychodzi
    za prawą krawędź, Irlandii nie widać w ogóle (ch01 i ch02). `timeline_bar` w `center` rysuje się w lewej
    trzeciej części kadru.
  - Bez `voiceover` szkic nie jest normalizowany (−18,9 LUFS; `voiced=False`, zgodnie z kodem); `watch` pomija wtedy
    głośność i ciszę, ale zgłasza 15 „zamrożeń” 2,5–3,5 s (etykiety i karty bez ruchu kamery).
- 2026-12-17 — **Poprawki silnika po teście `long_16x9` (PR #6, odblokowane przez Kamila).** Build `--draft`
  `longform_test_atlantic_cable` po poprawkach: 4 rozdziały wyrenderowane od nowa (1177 s) + assemble 98 s = 1275 s,
  0 kredytów. Plik końcowy: wideo i audio po 258,600 s (plan 258,6 s), ch04 obecny, `subtitles.srt` 287 stron bez nakładek,
  `chapters_yt.txt` 0:00 / 1:03 / 2:08 / 3:10, `studio.package` OK.
  - `assemble`: cięcia (`transition_in: none`) łączone `concat` w grafie filtrów (`video_graph`), `xfade` tylko przy
    przenikaniu; same cięcia nadal przez concat demuxer bez kodowania. Po złożeniu `check_length` (ffprobe, osobno wideo
    i audio, plan ± 0,25 s): rozbieżność to `AudioError` i kod ≠ 0 (pośredni `picture.mp4` sprawdzany tylko pod kątem
    wideo). Test regresji z prawdziwym ffmpeg: ch01 --xfade--> ch02 --cut--> ch03 --cut--> ch04 (stary kod gubił 1,9 s).
  - `srt_cues`: ostatnia strona rozdziału kończy się 30 ms (`SRT_GAP_MS`) przed pierwszą stroną następnego.
  - Mapa ucięta w ch01/ch02 to **nie był błąd `geo.py`**: po `push` na rycinę kamera zostawała przybliżona (2×, 2,7×)
    przez cięcie, a mapa wchodziła pod to zbliżenie. Kompilator śledzi teraz, na czym stoi kamera: cięcie bez własnej
    kamery, gdy przybliżony element już zszedł, wraca na stół; wejście nowego elementu pod takie zbliżenie bez cięcia
    to błąd z podpowiedzią. W axolotl, south_sea i tulips tor kamery bez zmian. Osobno `geo.PAD` 0,22 → 0,3, żeby
    nazwa Trinity Bay mieściła się nad punktem (wcześniej leżała na linii trasy).
  - `timeline_bar`: wbrew poprzedniemu wpisowi jest wyśrodkowany (arkusz `watch` 171,5–175,5 s, kamera scale 1);
    „lewa trzecia” była złym odczytem klatki w trakcie rysowania osi. Dodany test, że w 16:9 stoi w środku bezpiecznego kadru.
  - Ryciny w 16:9: `layout.too_small` — `print`/`footage`/`cutout` sam w strefie `center` musi zająć ≥ 55% szerokości
    albo ≥ 78% wysokości bezpiecznego kadru, w `grid_2x1_*` ≥ 42% / 58%; inaczej błąd kompilacji. Storyboardy testu bez
    `scale` < 1 (ryciny teraz 57–60% szerokości zamiast 39–53%), axolotl w 16:9 bez `scale 0.8` na zdjęciu.
    Wykres (`chart`) w `grid_2x1_a` nadal mały, słupek 0,1 ledwie widoczny — poza tą regułą, do decyzji.
  - Fakty: ch02 claim bez „12 August” (cytat ma tylko 10 August), ch04 cytat rozszerzony o „on the 1858 cable”.
  - Zamrożenia (progi `watch.py` bez zmian): 16 alertów na pełnych 258,6 s. Wszystkie przy kamerze scale 1 bez ruchu,
    beat `camera_drift: subtle`; w kadrze same etykiety (9), mapa (2), wykres (3), plansza tytułowa (1), etykiety + wykres (1);
    odstęp między zmianami 2,8–10,8 s. To prawdziwe bezruchy, nie artefakt pomiaru: `subtle` to ≤ 1,5% przybliżenia
    gasnące wykładniczo (5 s), po ~2 s to ułamek piksela na 0,5 s. Przyczyna systemowa: kompilator dopuszcza 4 s bez
    zmiany (`MAX_STILL_MS`), a `watch` zgłasza od 2,5 s. Rekomendacja (niewdrożona): w `long_16x9` beaty z samym tekstem
    lub danymi domyślnie `camera_drift: glide` i `MAX_STILL_MS` zrównane z `FROZEN_MIN_S`, a rysowanie wykresu/mapy
    rozciągnięte na całą frazę.

- **2026-12-18 — PR #6: lektor, glide i limit bezruchu równy `watch` (`longform_test_atlantic_cable`).**
  - Lektor: ElevenLabs, głos Will (`bIHbv24MWmeRgasZH58o`), model `eleven_v4`, 4 rozdziały (66,8 / 70,6 / 70,0 /
    75,5 s) za zgodą Kamila; koszt 1 931 kredytów (0,5 kredytu za znak, nie 1 jak w moim szacunku). Pliki
    `chapters/*/voiceover.mp3` są poza repo (`.gitignore`). Wyrównanie Whispera 95–97% słów.
  - Pomiar przed zmianą: na beacie z samą etykietą średnia różnica miniatur `watch` w 0,5 s to 0,20 przy `subtle`
    i 0,28 przy `glide`; próg zamrożenia to 0,6. Sam `glide` nie wystarcza — bramką jest limit bezruchu.
  - `config.FROZEN_MIN_S = 2.5` wspólne dla `watch.py` i kompilatora. Gdy na stole są tylko teksty lub dane (bez
    `print`/`footage`/`cutout`/`drawing`), przerwa bez zmiany musi być < 2,5 s (`MAX_BARE_STILL_MS`); z obrazem
    zostaje 4 s (`MAX_STILL_MS`), bo szczegółowe ryciny `south_sea` przeszły `watch` z przerwami 2,6–3,6 s.
    `still` liczy się jako zmiana tylko w chwili startu (wcześniej cały czas trwania). `draft_storyboard` kompiluje
    luźno (`bare_still_ms=None`, jak `empty_limit_ms=None`) i wypisuje przerwy do poprawienia jako `[draft]`.
  - `glide` domyślny w kadrze poziomym dla beatów bez obrazu i bez własnego `camera_drift`; w 9:16 bez zmian.
  - Najazd (`push`) na etykietę wypełniał kadr jednym napisem (zoom liczony od dopasowania elementu do kadru)
    i ucinał drugi napis w siatce 2×1 — w arkuszach wyglądało to jak mechaniczne pompowanie. Teraz `push` na
    `label` (`LEAN_KINDS`) to przybliżenie bieżącego kadru o `zoom` (zalecane 1,08), środek przesunięty
    najwyżej w pół drogi do etykiety, o ile wszystkie elementy zostają w kadrze; inaczej błąd. Szkic
    `draft_storyboard` (mikro-push 1,15) dostaje to samo zachowanie. Zmiana znaczenia pola `zoom` dla etykiet.
  - Plansza tytułowa: tylko `enter`/`exit`; długie wejście (`dur` 2000) wypełnia limit w kompilatorze, ale
    animacja wygasa wcześniej — w ch02 `watch` zgłosił 2,5 s. Plansza schodzi teraz wcześniej (na „failure”).
    Kompilator liczy zmianę przez cały `dur` akcji, a obraz zmienia się głównie na początku krzywej; tak samo
    rysowanie wykresu: słupek 0,1 obok 8 przez połowę `draw` jest niewidoczny. Wykres w ch04 wypełnia kadr
    (`push` zoom 1,0), słupki rosną od „about 0.1” do „1866”.
  - Napisy: Whisper daje nakładające się o kilka ms słowa wewnątrz rozdziału; `srt_cues` obcina każdą stronę
    `SRT_GAP_MS` przed następną (wcześniej tylko na granicy rozdziałów).
  - Storyboardy `longform_test` przepisane pod prawdziwe czasy głosu, `tulips` poprawione w 5 miejscach
    (przerwy 2,7–3,7 s z samymi tekstami).
  - Wynik: film 282,1 s (z głosem; szkic bez głosu 258,6 s), −14,0 LUFS, true peak −2,0 dBTP, 289 stron napisów bez
    nakładania, rozdziały 0:00 / 1:06 / 2:17 / 3:27. `watch --continuous`: 0 zamrożeń (szkic bez zmian: 16; po
    pierwszym przepisaniu storyboardów: 3 — plansza ch02, wykres ch04 dwa razy; potem 1 — sama etykieta
    „732 messages” w ch03, teraz etykieta pod wycinanką kabla z najazdem). Muzyka nadal tymczasowa (z `tulips`).

### 2026-12-18 — Preset `blackfiles`: opcjonalny backend 3D w Blenderze (gałąź `feat/blackfiles-blender`)
- Prośba Kamila: styl „3D documentary” z filmu referencyjnego (archiwum w ciemnej przestrzeni 3D, jeden czerwony
  akcent, lektor, 4 warstwy dźwięku, `audit_scene` przed renderem, arkusz stillsów, 4 miniatury). Gałąź od końca
  PR #6 (`test/longform-16x9`, b40959d), bo PR #6 nie jest zmergowany.
- Środowisko: 4 CPU, 15 GB RAM, bez GPU. Blender 4.0.2 z apt (`blender`, `libegl1`, `libgl1-mesa-dri`,
  `libglx-mesa0`, `libegl-mesa0`) i `espeak-ng` (szkicowy głos, lokalnie). Bez nowych hostów w §5: wszystko z
  repozytoriów apt. Poly Haven / blender.org niepotrzebne (modele proceduralne, Blender z apt).
- Benchmark (1 klatka, prosta scena): Workbench 0,87 s (720p) / 1,42 s (1080p); EEVEE 2,95 / 4,77 s (z kompilacją
  shaderów); Cycles 16 spp 10,1 / 21,6 s (bez OIDN w tej kompilacji). Animacja 24 kl.: EEVEE 720p 1,84 s/kl.,
  1080p 3,74 s/kl.; Cycles 720p 9,76 s/kl. Wybór: **EEVEE** (przez EGL/Mesa, bez xvfb), szkic 1280×720 24 kl./s,
  pilot ≤ 20 s. Prawdziwe sceny pilota: ok. 4,4 s/kl. (720p, osobne wywołanie renderu na klatkę).
- Kontrakt (nowy, Remotion bez zmian): `meta.renderer` (`remotion`|`blender`, domyślnie remotion), `meta.world`,
  `meta.test_clip` (krótki test silnika: limity długości formatu tylko ostrzegają, build tylko z `--draft`) w
  `episode.schema.json`; rozdział Blendera ma `scenes.json` (`schemas/scenes.schema.json`) zamiast
  `storyboard.json`: obsada (print/cutout, te same źródła i licencje co Remotion), ujęcia `map` | `document` |
  `hero` | `cutaway` z kotwicą `at` (słowo lektora), kamerą (push/pull/orbit/truck/rise/hold), etykietą `hud`,
  ambientem i trafieniami; opcjonalny profil `cold_open` (miejsce, data, stawka, `withheld`).
- Moduły: `studio/blender/scene_builder.py` (w Blenderze: podłoga z siatką, jedno zimne światło, glina, akcent
  `#E53935` tylko na kluczowym elemencie, 4 typy ujęć z kodu), `geom.py` (czysta matematyka, testowana bez bpy),
  `pipeline.py` (scenes → assets → audit → głos → plan → arkusz stillsów → klipy → xfade → dźwięk → miniatury),
  `audit_scene.py` (CREDITS.md + manifest; brak licencji/źródła/liczby bez twierdzenia = błąd),
  `studio/sound_gen.py` (muzyka, ambient ×5, trafienia ×3, deterministycznie, cache `.cache/sfx/`),
  `mix.duck_layers` (3 warstwy tła −10 dB pod głosem) + `mix.finish` (−14 LUFS), `prompts/cold_open.md`.
- Rozbieżności liczb: twierdzenia z dwóch różnych źródeł o tym samym (≥ 60% wspólnych słów) z różnymi liczbami
  trafiają do `review.md` („Sources disagree”, werdykt `DECIDE`); build bez `--draft` staje, dopóki są otwarte.
- Grain, winieta i etykieta dossier są nakładane w Pythonie na klatki (deterministycznie), nie w Remotion:
  jeden backend na film, bez drugiego renderu przeglądarką.

### 2026-12-18 — `blackfiles` runda 2: bliżej filmu wzorcowego (uwaga Kamila „not that good as on attached video”)
- Porównanie klatek wzorca (31–55 s) z pilotem: wzorzec ma jaśniejszą glinę i świat, ukośną siatkę, ciemny ląd z
  białą linią brzegu, nazwę kraju na lądzie, koncentryczne pierścienie na celu, przelot kamery z planu ogólnego na
  miasto, proceduralne miasto w deszczu z wielkim tytułem za nim, manekiny w pozach, czerwony obrys budynku,
  naturalny głos. Pilot miał prawie czarny świat, cztery ujęcia „obiekt na podłodze” i robotyczny espeak.
- Głos szkicu: **Kokoro-82M** (`kokoro-onnx` 0.6.1, Apache-2.0, ONNX na CPU, ok. 0,3 s liczenia na 1 s mowy) zamiast
  espeak-ng. Model `kokoro-v1.0.int8.onnx` i `voices-v1.0.bin` z wydania `model-files-v1.0` repozytorium
  `thewh1teagle/kokoro-onnx` na `github.com` (host z §5) do `.cache/kokoro/`; pakiet z PyPI. Brak modelu = błąd z
  instrukcją pobrania, bez cichego powrotu do espeak. Głos i tempo w `worlds/blackfiles.json` (`voice`: `am_michael`,
  0,94, oddech 0,35 s między blokami). 0 kredytów ElevenLabs. Wiersz w CREDITS.md. Nadal tylko `--draft`.
- Kontrakt `scenes.json` (rozszerzenie, stare pliki ważne): typ ujęcia `place` (wymaga `title`; pola `rain`, `haze`,
  `seed`, `key`, `figures`, `ship_x`, `ship_y`, `pier`, `pier_x`, `night`, `rows`, `max_storeys`, `title_x`, `camera_eye`, `cable_draw`), ruch kamery `fly`
  (z planu ogólnego na zbliżenie, które podaje typ ujęcia; dziś `map`), `fstop`, w mapie `labels` (nazwy na lądzie,
  nie poszerzają kadru mapy) oraz `label_rot_deg` / `label_offset` miejsc. Ujęcie `place` dostaje auto-trafienie
  `whoosh` na wejściu.
- Wygląd: podłoga #141619 z siatką obróconą o 45°, glina #A4A9B0, manekiny #E4E6E9, mocniejsze wypełnienie świata,
  głębia ostrości EEVEE we wszystkich ujęciach (ostrość na celu kamery albo na punkcie `focus` z typu ujęcia),
  mgła wolumetryczna w `place`, deszcz (gdy ujęcie go ma) dorysowywany w gradingu (dwie warstwy smug, ziarno per klatka), linia brzegu
  bez krawędzi przycięcia (`geom.open_paths`).
- Pilot: 5 ujęć (mapa z przelotem → Knightstown → odbitka RMG → przekrój → okaz z Met), ok. 20 s.
- Zgodność obrazu z historią (uwaga Kamila: „make sure what is happening on screen corresponds to the actual
  story”). Każde ujęcie sprawdzone z artykułem `wiki_cable` (rewizja w cache), metadanymi Met 7708 i opisem
  odbitki RMG PU6212 na Commons. Poprawione: pierwsza wersja portu miała noc, deszcz, molo ze statkiem przy nabrzeżu
  i miasto z kamienicami — tego nie ma w źródle (mówi tylko: Agamemnon dopłynął 5 sierpnia, koniec kabla wyładowano
  w Knightstown i doprowadzono do domu kablowego). Teraz: szary dzień, mała wieś, statek na kotwicy przy brzegu,
  kabel przez wodę do rąk ludzi i do drzwi domu kablowego; etykieta „reconstruction”. W `place` noc, deszcz, molo
  i druga linia domów są domyślnie wyłączone (`night`, `rain`, `pier`, `rows`, `max_storeys`); włącza się je tylko,
  gdy źródło to mówi. Odbitka (wyd. 1861, statki na środku oceanu) podkreśla teraz „laying the cable at mid-ocean”,
  bo lektor mówi wtedy „crosses the Atlantic”. Przekrój ma cztery warstwy gutaperki (źródło: „four layers”), a nie
  jedną. Okaz z Met jest datowany 1856–65, więc etykieta nie przypisuje go do 1858 („gift of Cyrus W. Field”).

### 2026-12-18 — `blackfiles` runda 3: czas renderu, wymowa Kokoro, rim light (uwagi Kamila do `video_1.mp4`)
- Diagnoza renderu (47,6 min za 20 s 720p): silnik to **EEVEE** (nie Cycles) na programowym GPU Mesa llvmpipe
  (4 rdzenie CPU, brak karty), 16 próbek TAA, miękkie cienie, GTAO, bloom, DOF, bez denoisera. Na ujęcie:
  route 154 kl. 888 s (5,6 s/kl.), shore 72 kl. 407 s, print 110 kl. 630 s, core 66 kl. 359 s, specimen 122 kl. 504 s
  (3,9 s/kl.). Koszt to próbki TAA i ok. 1,1 s narzutu na każde wywołanie `render.render` (klatka po klatce).
- Zmiana: ciąg klatek renderuje się jednym `render(animation=True)` (ruch z handlera `frame_change_pre`; klatki
  identyczne z renderem pojedynczym, test), próbki szkicu 16 → 4, finału 32 → 8. Pomiar: 1,0–1,4 s/kl. przy
  720p ze wszystkimi efektami (porównanie 4 vs 16 próbek: różnica niewidoczna poza lekkim pasmowaniem cieni, które
  ziarno przykrywa). 1080p: ok. 2,5–2,7 s/kl. Ustawienia EEVEE (`soft_shadows`, `gtao`, `bloom`, `shadow_cube`,
  `shadow_cascade`, `dof`, `volumetrics`) można wyłączać w `render.eevee` świata lub zadania.
- Wymowa lektora szkicu: nowy `studio/tts_text.py` przed Kokoro — lata jako pary („eighteen fifty-eight”), daty
  („the fifth of August”, „August fifth”), dekady („the eighteen fifties”); liczby, które nie są latami, bez zmian.
  Nowy plik odcinka (kontrakt) `episodes/<slug>/pronunciation.json`: `{"Słowo": "IPA"}`; słowa z niego idą do
  Kokoro jako fonemy (`is_phonemes`). Słowo, którego narracja nie zawiera, albo zły wpis = błąd. Pilot: Valentia →
  `vəlˈɛnʃə` (va-LEN-sha; do potwierdzenia uchem). `script.json` się nie zmienia: wyrównanie dalej po tekście skryptu.
- Rim light w ujęciu `hero` (wycinanka): sylwetka świecąca chłodną bielą tuż za zdjęciem, przesunięta w górę i w
  prawo (cienka krawędź od strony światła) + plama światła za cokołem. Pole `rim` w `scenes.json` (domyślnie tak).
- Ujęcia z ludźmi i miejscami (`place`): Kamil — „nie budujemy ludzi, statków ani architektury z prostych brył bpy”.
  Kod `place` zostaje do decyzji A/B (modele CC0 z nowych hostów albo archiwalne ryciny w głębi); pilot go jeszcze używa.

### 2026-12-18 — `blackfiles` runda 4: `parallax_scene` zamiast brył `place` (decyzja Kamila: wariant B)
- Zasada (Kamil): „nie budujemy ludzi, statków ani architektury z prostych brył bpy”. Blender `bpy` zostaje tylko do
  map 3D, przekrojów technicznych, dokumentów w perspektywie i obiektu na cokole. Ludzie i miejsca = archiwalna
  rycina w głębi 3D. Typ ujęcia `place` usunięty (kod, schemat, testy); stary plik z `place` = błąd z podpowiedzią.
- Nowy moduł `studio/depth_layers.py` (CPU, bez nowych hostów i płatnych API): ton noir z kolorów świata
  (`parallax.grade`), 2–4 pasy głębi przecinane szwami o minimalnej energii (programowanie dynamiczne po gradiencie):
  górny szew jedzie po linii horyzontu/wzgórz (prawdziwy skok głębi), niższe przez spokojne fragmenty (woda, łąka);
  pierwszy plan z maski u2net (opcjonalne pole szukania), dziury za bliższymi planami wypełniane z otoczenia
  (normalized convolution), każdy plan sięga trochę pod bliższy. Cache po treści obrazu, parametrach i wersji algorytmu.
- Kontrakt `scenes.json`: typ `parallax_scene` (wymaga `cast` rodzaju `print`), pola `bands`, `splits`, `subject`,
  `subject_box`, `focus`, `overlap`, `depth`, `frame_y`, `title_y`, `title_width`, `beam`, `overscan`; czerwony akcent
  przez istniejące `mark`/`mark_at` (rysowany na planie, który pokazuje to miejsce); usunięte pola `place`
  (`figures`, `key`, `ship_x`, `ship_y`, `pier`, `pier_x`, `night`, `rows`, `max_storeys`, `cable_draw`, `seed`,
  `camera_eye`). Świat `blackfiles`: blok `parallax` (ekspozycja, ton).
- Blender: plany jako emisja w odległościach równomiernych w odwrotności głębi, każdy przeskalowany tak, by z pozycji
  startowej składały się w oryginalną rycinę; mgła, snop światła, tytuł między najdalszym a następnym planem.
- Pilot, ujęcie 2: litografia R. C. Dudleya „Valentia in 1857-1858 at the Time of the Laying of the Former Cable”
  (The Met 364366, CC0, 1865) — port Knightstown z epoki. Odrzucona 383807: obraz nie zgadza się z tytułem rekordu.
  Czerwone podkreślenie pod Knightstown, VALENTIA na niebie, bryg z pierwszego planu wjeżdża w kadr (truck).
  Podpis bez dat (audyt: daty na ekranie muszą mieć twierdzenie w skrypcie).
- Ujęcie 1: etykieta ATLANTIC OCEAN (lon −13,4, lat 49,3, rozmiar 0,3) leży na oceanie tuż pod Valentią, więc
  zostaje cała w kadrze przez cały przelot (sprawdzone na klatkach 0 %, 75 %, 100 %).

### 2026-12-19 — `blackfiles` runda 5: montaż reaguje na słowa, plansze, pokaz ~1 min (prośba Kamila)
- Prośba: „popraw format i montaż, burza mózgów, pokaż dłuższy przykład ~1 min”. Zrobione systemowo, 0 kredytów.
- Kontrakt `scenes.json` (nowe pola, stare pliki bez zmian):
  - typ `card`: duży napis stojący w pokoju 3D (plansza tytułowa sprawy albo jedna liczba z narracji), pola `kicker`
    (mały czerwony nad), `sub` (szary pod), `impact` (`boom`/`click`/`whoosh`, domyślnie `click`). Bez obrazu, więc
    niesie tylko to, co mówi lektor; liczby na planszy przechodzą przez ten sam audyt co podpisy.
  - `punches: [{at, zoom, x, y}]`: na słowie obraz (bez podpisu) doskakuje w 0,18 s i trzyma; klik w dźwięku.
    Kotwica musi być słowem z bloku i leżeć w czasie ujęcia, inaczej błąd.
  - `transition_in: "black"`: przejście przez czerń na zmianę aktu (`xfade fadeblack`).
  - `intro_s` (0–4 s) na poziomie rozdziału: cisza przed pierwszym słowem pod planszę na początku rozdziału;
    głos przesunięty przed wyrównaniem, więc czasy słów zgadzają się same.
- Podpis dossier ma miękki cień (`hud.shade`, domyślnie 0,65): czytelny na jasnej rycinie (śnieg, niebo).
- Pilot: drugi rozdział `ch02_signal` (6 bloków, 12 twierdzeń, cytaty dosłowne z tej samej rewizji Wikipedii):
  pierwsze sygnały, 100 salw i pożar ratusza w Nowym Jorku, 2 minuty na literę, do 2000 V Whitehouse'a,
  śmierć kabla we wrześniu 1858 po 732 depeszach, Great Eastern i stałe połączenie od 1866. Nowe ryciny CC0 z The Met:
  383808 (Telegraph House, Trinity Bay), 655617 (Currier & Ives, pożar ratusza), 383835 (pokład Great Eastern).
  Wikipedia sama sobie przeczy o depeszy królowej (67 min vs 16 h) — nie użyta w rozdziale 2.
- Ograniczenie: ujęcie bez twardego cięcia dłuższe niż 6 s (np. przekrój „burn” z dwoma doskokami) nadal liczy się
  w bramce `watch` jako jedno ujęcie; przyjęte świadomie, jak przenikania w rozdziale 1.

### 2026-12-19 — `blackfiles` runda 6: bez powtórzeń, kolor rycin, głos Adrian (uwaga Kamila „wygląda jak robot")
- Diagnoza rundy 5: ten sam ciemny pokój 3D w każdym ujęciu, przekrój ×2, mapa ×2, trzy plansze, cztery paralaksy
  z tym samym ruchem `truck`, szum na każdym przejściu, monotonny Kokoro, noir zjadający kolor akwareli.
- Nowy moduł `studio/blender/flat.py` (bez Blendera, klatka = funkcja czasu, więc still = klatka filmu):
  - `print_move`: kamera nad ryciną w kolorze (`worlds/blackfiles.json` → `flat.grade`), kadry `keys: [{x,y,w},
    {at,x,y,w}…]` (lewy górny róg + szerokość, ułamki obrazu po `crop`); przejazd 1,1 s na słowie z `at`,
    między słowami powolny najazd `drift`, lekkie drżenie ręki `hand`. Kadr poza obrazem = błąd.
  - `telegram`: taśma telegraficzna (FreeMono Bold, GPL z wyjątkiem fontowym, w CREDITS); tekst musi być dosłownie
    w cytacie twierdzenia rozdziału; `cps` (2–40) to tempo. Podpis mówi „Reconstruction”.
  - `black`: czarny ekran; w miksie muzyka schodzi do zera (`hush`), zostaje głos i cisza.
- Bramka `repetition_problems` (build staje): ten sam typ dwa razy z rzędu, więcej niż jedna plansza lub mapa
  na rozdział, ten sam ruch kamery trzy ujęcia z rzędu, ten sam obraz w tym samym typie ujęcia w całym odcinku.
- Szum przejścia przy paralaksie tylko po twardym cięciu (nie przy każdej zmianie). Nowe ambienty: `telegraph`,
  `crowd`, `fire`.
- Pole rozdziału `outro_s` (0–4 s, domyślnie 1,2): ile obraz trwa po ostatnim słowie.
- Pilot przemontowany: ch01 mapa → port (paralaksa) → Agamemnon i wieloryb (print_move, kolor) → przekrój → okaz;
  ch02 taśma z pierwszą depeszą → ratusz od tłumu do płomieni → ta sama taśma pełznąca → plansza „2 minutes”
  → okaz kabla od tabliczki do przekroju → czerń na „goes dead” → pokład Great Eastern (`rise`) → Heart's Content.
  Nowe CC0 The Met: 383810, 7706, 364368. Wypadły: rycina RMG z Commons, 383808, plansza-sting, drugi przekrój, druga mapa.
- Głos: ElevenLabs „Adrian – Cinematic History Storyteller”, `eleven_v4`, jedno ujęcie na rozdział, za zgodą Kamila
  (szacunek ~650, faktycznie 128 + 198 = 326 kredytów). Tag `[pause]` przed 1866 daje czerni 2,3 s.
  Narracja skrócona (m.in. bez „chief electrician” i „Since then…”), by zmieścić się w zgodzie.

### 2026-12-20 — `blackfiles` runda 7 (plan, nie zrobione): prawdziwe modele 3D jak we wzorcu
- Uwaga Kamila po rundzie 6: „dalej słabo”. Porównanie z filmem wzorcowym (klatki 0:30–0:59 i opis formuły):
  cały film to jeden ciemny świat 3D z **prawdziwymi modelami** (Sketchfab, Poly Haven) w szarym materiale,
  czarna podłoga, czerwień tylko na tym, co ważne, jeden ciągły ruch kamery, zmiana miejsca zakryta błyskiem
  albo cięciem przez podłogę, ujęcia 1–3 s, wielki napis miejsca w scenie, ludzie z mocapu. Runda 6 (kolorowe
  płaskie ryciny) poszła w przeciwną stronę: łamie zasadę „jeden plik wyglądu na cały film”.
- Źródła sprawdzone (sieć je przepuszcza): Sketchfab API (wyszukiwanie bez klucza, pobieranie wymaga tokenu)
  i Poly Haven (CC0, bez klucza). Kandydaci: SS Great Eastern (CC BY, mixmamo.studio, 3ab6bb66ea66…),
  Morse–Vail Telegraph Key i Chester Telegraph Relay (CC0, Smithsonian), galwanometry (CC0), okręt liniowy
  Ingermanland 1842 (CC BY) zamiast Agamemnona, wiktoriańskie domy (CC BY); z Poly Haven: latarnie,
  beczki, stoły, krzesła, nabrzeże `modular_wooden_pier`, klify `coastal_cliff_*`, `cannon_01`.
- Do zrobienia:
  1. `studio/sources/sketchfab.py` i `polyhaven.py`: wyszukiwanie, pobranie glTF, cache; licencja tylko CC0
     albo CC BY (NC, ND odrzucone = błąd), autor i link do CREDITS przez `audit_scene`.
  2. Obsada `kind: "model"`; w Blenderze import glTF, skala do wysokości, materiał świata (glina) na całość,
     czerwony akcent na wskazanej części; typ ujęcia `set` (model lub kilka na czarnej podłodze, napis 3D).
  3. Przejście `flash` (zakrycie kadru na 2–4 klatki) i ciągły ruch kamery przez cięcie.
  4. Ryciny z rundy 6 w szarości świata (dokument na podłodze), kolor tylko w czerwieni.
  5. Pilot przemontowany na nowych ujęciach; głos Adrian zostaje (bez nowych kredytów).
- Blokada: token Sketchfab. Zapis przez formularz w tej sesji odmówił (sesja za długa). Kamil dodaje go
  w ustawieniach środowiska jako Network secret dla `api.sketchfab.com` (nagłówek Authorization, prefiks `Token`);
  nowa sesja go widzi.

### 2026-12-20 — `blackfiles` runda 7 (zrobione): prawdziwe modele 3D, jeden wygląd, cięcia błyskiem
- Źródła: `studio/sources/sketchfab.py` (token `SKETCHFAB_API_KEY` tylko w nagłówku, plik `.glb`, host plików sprawdzany)
  i `studio/sources/polyhaven.py` (CC0, `.gltf` + 1k tekstury, ścieżki spoza folderu modelu = błąd). Cache w
  `.cache/sketchfab/<uid>/`, `.cache/polyhaven/<id>/`. Licencja sprawdzana przed pobraniem: tylko CC0 i CC BY;
  NC, ND, SA, Standard = błąd (build staje). Autor (nazwa konta Sketchfab) i link idą do CREDITS przez `audit_scene`.
  Modele nie przechodzą przez `domain.check_visual_sources` (to polityka obrazów); ich bramką jest licencja.
- Kontrakt `scenes.json` (stare pliki ważne):
  - obsada `kind: "model"`, `source: {type: sketchfab|polyhaven, target: uid|id}`;
  - typ `set`: `models: [{cast, x, y, z, rot_deg, height_m | length_m, accent, accent_parts, keep_parts, copies, gap_m}]`,
    `wire: {points, radius, draw}` (czerwony kabel), `view: {azimuth_deg, elevation_deg, distance, look, height}`,
    `title` (wielki napis miejsca stojący w scenie, nad połową wysokości modeli), `title_at`. Set nigdy nie stoi
    (`hold` = błąd), kamera jedzie ze stałą prędkością (`geom.camera_pose(ease=False)`), więc ruch trwa przez cięcie;
  - `transition_in: "flash"`: `xfade fadewhite` na `transition.flash_frames` (4) klatki + szum przejścia.
- Wszystko w glinie świata: każdy materiał modelu podmieniony na `clay`, czerwień tylko na `accent`/`accent_parts`/`wire`.
  Ryciny w Blenderze w szarości (`world.prints.grey`, węzeł RGB→BW), `flat` i paralaksa też w szarości (taśma szara).
- Bramka powtórzeń: dwa sety z rzędu są dozwolone (to format), o ile pokazują inne modele; ten sam zestaw modeli
  z tej samej strony (azymut co 30°) drugi raz w filmie = powtórka.
- Poprawki przy okazji: kotwica `at` równa kotwicy uderzenia/punchu nie liczy się drugi raz („not after the shot
  before it”); `pronunciation.json` sprawdzany na całym odcinku, rozdział dostaje tylko swoje słowa.
- Testy kontraktu jadą na zamrożonym montażu rundy 6 (`tests/fixtures/blackfiles_r6_ch01_scenes.json`); żywy pilot ma
  własny test (ważny, w większości sety, bez `print_move`).
- Pilot: ch01 mapa → VALENTIA (klif) → KNIGHTSTOWN (nabrzeże, latarnia, beczki) → okręt z kablem → bęben kabla i okręt
  → NEWFOUNDLAND (klif, kabel dochodzi) → przekrój → klucz Morse'a i przekaźnik → okaz. ch02 aparatura → taśma →
  NEW YORK (domy) → 6 armat (lufy czerwone) → ratusz (szara rycina na podłodze) → taśma → plansza 2 minutes →
  galwanometr → okaz kabla (szary) → klucz z urwanym kablem → czerń → GREAT EASTERN → bęben i Great Eastern →
  HEART'S CONTENT. Modele: Smithsonian (klucz, przekaźnik, CC0), Muzea Małopolski (galwanometr, CC0), LakoGibibi
  (okręt liniowy Ingermanland jako zastępstwo Agamemnona — podpis mówi „stand-in model”, CC BY), mixmamo.studio
  (Great Eastern, CC BY), meenkatrin (domy, CC BY), apariciosilva3D (bęben, CC BY), Poly Haven (klify, nabrzeże,
  latarnia, beczka, armata, CC0). Model „HMS Agamemnon” mixmamo odrzucony: to okręt Nelsona z 1781, nie kablowiec.
- Środowisko: Blender z apt (4.0.2) potrzebuje `python3-numpy` (import glTF) i `libegl1` (EEVEE headless).
  Render szkicu 720p ok. 1,5 s/klatkę.
- Głos: nagrania Adriana z rundy 6 leżą w `docs/previews/blackfiles_pilot/voice/` (commit 2077d55); skopiowane do
  `chapters/*/voiceover.mp3` (ignorowane przez git). 0 nowych kredytów.
- Przegląd `watch` pierwszego renderu: czerń 2,5 s na „goes dead” (pauza w nagraniu) i 9 s bez cięcia — bramka nie
  przeszła. Zamiast `black`: set z galwanometrem, w którym czerwony kabel gaśnie (`wire.dies_at`, kolor podłogi),
  i `hush: true` (muzyka cichnie jak na czerni); nowe ujęcie przekaźnika na „In September”. Napisy miejsc wyjeżdżały
  górą kadru przy ruchu kamery: mniejsze (2,4 × promień grupy) i niżej (dolna krawędź na 0,3 wysokości modeli).

### 2026-12-20 — Odcinek `hindenburg_1937` i świat `newsreel`: prawdziwa kronika zamiast scen 3D (decyzja Kamila)
- Kamil o rundzie 7: „figury i cały edit wyglądają sztucznie, jak zrobione przez AI”; wybrał nowy odcinek o
  Hindenburgu na prawdziwych kronikach. Pilot kabla zostaje bez zmian (1858 nie ma materiału filmowego).
- Kontrakt `scenes.json` (stare pliki ważne): `world` może być `newsreel`; obsada `kind: "footage"` (źródło
  `archive_video`); typ ujęcia `footage` z polami `cast`, `in_s` (wymagane), `speed` (0,25–2), `frame`
  (`fill` | `pillar`), `focus_x`, `focus_y`, `push` (1–1,5). Pola `footage` przy innym typie = błąd.
- Render w Pythonie (`flat.render_footage`): ffmpeg tnie film od `in_s` (`-t` przed `-i`, więc zwolnienie dostaje
  dość materiału), kadr wypełnia 16:9 wokół `focus_y` albo zostaje 4:3 z czernią po bokach, opcjonalny powolny
  najazd. Każde ujęcie wyrównane do wspólnej czerni i bieli (percentyle 1 / 99,5 z pięciu klatek, z limitem, żeby
  białe niebo nie zrobiło się szare) i w szarości, więc rolki Universal, Pathé i NARA tną się razem. Ujęcie, które
  wychodzi poza koniec filmu = błąd buildu.
- Świat `newsreel`: cięcia proste (bez whoosha), podpisy małe (miejsce, data), ziarno 4, winieta 0,22, podkład
  −31 dB, ambiencje tłumu i ognia, jedno uderzenie (boom) na „burns”.
- Bramka powtórzeń: film po filmie to format; błąd, gdy dwa ujęcia z rzędu grają ten sam fragment rolki (<1 s)
  albo ten sam fragment (zaokrąglony do sekundy) wraca w filmie.
- `archive.pick_file`: poniżej 720 px wyższa rozdzielczość przed kontenerem (rolka NARA: Ogg 400×300 zamiast MP4
  320×240); w paśmie 720–1080 bez zmian (MP4 pierwsze).
- Wybór punktów wejścia: arkusz klatek co 3 s przeskakuje krótkie ujęcia i plansze (pierwszy szkic trafił w okno
  gondoli i planszę „Rescuers rushed into…”). Punkty brane z granic ujęć (ffmpeg `select=gt(scene,…)`) i pasków
  co 1 s; potem arkusz klatek pipeline'u obejrzany w całości.
- Źródła treści: Wikipedia „Hindenburg disaster” (rev. 1392237709) i „LZ 129 Hindenburg” (rev. 1389627152), oba
  wtórne; plansza filmu Pathé (6 maja 1937, Nowy Jork). 35 AUTO_OK, 2 NEEDS_HUMAN do werdyktu Kamila: „62” to
  97 − 35 (rachunek, nie cytat) i plansza z filmu (archive.org nie jest hostem weryfikacji).
- Wikipedia wymaga kontaktu w User-Agent: w tej sesji `STUDIO_CONTACT` ustawiony tylko w powłoce na ogólną nazwę
  klienta (bez danych Kamila), nie w `.env`.
- Materiał z 1936 (pierwszy sezon: maszt, załoga naziemna, pasażerowie) ma podpis „1936”; pożar i wrak to
  6–7 maja 1937.
- Głos: szkic Kokoro. Lektor ElevenLabs (ok. 2000 znaków) czeka na zgodę Kamila.
- Bramka `studio.watch` na szarej kronice: dwa twarde cięcia (pole → ekipa, zbliżenie → Franz) miały wynik
  sceny 0.28 przy progu 0.30 — podobne, szare plany plus ziarno — i bramka widziała jedno ujęcie 8 s. Progu nie
  ruszałem; zmieniony montaż: `crew` z innego miejsca tego samego ujęcia NARA (174 s), `close` z kroniki Pathé
  (276 s, jasne niebo). Do tego `hearses` (karawany, zwolnienie 0.55) dzieli 8.5-sekundowe `carried`, pod którym
  przy „did not survive” wchodziło zdjęcie grupowe ocalałych.
- Przegląd arkuszy znalazł ujęcia, które wjeżdżały w następne ujęcie filmu źródłowego (`skin` w planszę Pathé
  „In one year — twenty safe crossings” na 1.7 s, `look_up`, `below`, `windows`, `fin`, `field_end` — ten ostatni
  przez 2-klatkowe przenikanie). Nowa kontrola przed renderem `pipeline.footage_cut_problems` (`flat.film_cuts`:
  wynik sceny > 0.3 albo suma ≥ 0.24 z trzech klatek po ≥ 0.06) — błąd, zanim wyrenderuje się klatka.
  Kontrakt `scenes.json`: nowe pole `through_cuts` (tylko `footage`) dla świadomie wziętego montażu samej
  kroniki (`carried`: noszy z kilku ujęć, zwolnione 0.7, kończy się przed karawanami).

### 2026-12-20 — `hindenburg_1937`, runda 2: oryginalny dźwięk kroniki, pauzy, ton taśmy, schematy (decyzja Kamila: „Ok”)

- Kamil: „How can you improve this format? Why all is white and black”. Kroniki z 1937 są czarno-białe;
  koloryzacji AI nie robimy (generowany obraz w treści faktograficznej). Zamiast tego:
  - **Oryginalny dźwięk.** `_fetch_archive` zapisuje ścieżkę filmu obok obrazu (`cast_<id>.wav`).
    Ujęcie `footage` z `film_sound_db` gra swój fragment tej ścieżki (tylko speed 1), wyrównany do poziomu
    naszego lektora (gated RMS); muzyka milknie pod nim; `film_sound_until` kończy dźwięk na słowie archiwum.
  - **Pauzy.** `scenes.json` `pauses: [{after, s}]` otwiera ciszę w głosie po słowie (po wyrównaniu, więc
    działa i dla Kokoro, i dla lektora ElevenLabs). Kotwica `N:słowo+` = koniec słowa (ujęcie bez wyprzedzenia).
    W odcinku: lektor Universal z 1937 („…a roar and a burst of flame near the big tail fins turned the ship into
    a flaming inferno”) po bloku 7 i lektor tej samej kroniki na końcu („…will never be known. Over the
    Hindenburg will loom a question mark that can never be forgotten.”).
  - **Ton taśmy.** `worlds/newsreel.json` `flat.tint` (cień → światło): szarość drukowana na ciepłej kopii.
  - **Schematy.** Nowy typ płaski `profile`: LZ 129 z boku tuszem na papierze, 15 wręg, 16 komór; `show: cells`
    (komory wypełniają się czerwienią — wodór) albo `fin` (czerwony pierścień tam, gdzie trzepotało pokrycie przed
    górnym statecznikiem). Napis SCHEMATIC w kadrze.
  - **Cold open.** 3.6 s pożaru z kroniki Pathé (NARA) z jej dźwiękiem przed pierwszym słowem.
- Kontrakt `scenes.json`: `pauses`, kotwica `+`, pola `film_sound_db`, `film_sound_until`, typ `profile` z `show`.
- Poprawki faktów po transkrypcji ścieżek (Whisper): ujęcie opisane jako „karawany” to karetki z rannymi
  („the injured who can be moved are carried to ambulances”) — zastąpione wrakiem w dzień. Blok 8 „That moment
  has never been seen” → „…never been seen on film” (sternik Lau widział odblask w komorze 4; cytat mówi tylko
  o filmie i zdjęciach). Zdjęcie grupowe z chłopcem to Werner Franz z załogą (narracja NARA) — teraz w bloku 13.
- Nowe źródła `film_univ`, `film_nara` (archive.org, nie host weryfikacji) → 4 NEEDS_HUMAN w review.md.
- **Zatrzymane (ten sam błąd drugi raz): próg cięć w `studio.watch`.** Film rundy 2 (169 s, −14.1 LUFS, TP −2.0)
  nie przechodzi bramki: „ujęcia” 17.7–27.0 s (9.4 s), 133.7–140.0 s (6.3 s), 159.5–169.0 s (9.5 s). Na arkuszach
  to prawdziwe twarde cięcia z wynikiem sceny 0.19–0.29: maszt → Empire State (22.92 s, 0.252), komisja → wrak
  (136.92 s, 0.294) i cztery cięcia samej kroniki Universal w zakończeniu z jej dźwiękiem (160.88 0.287,
  162.96 0.273, 164.29 0.192, 166.79 0.285). Każde to pojedynczy skok (sąsiednie klatki < 0.09), ziarno i ruch
  kamery dają < 0.09. W rundzie 1 ten sam próg (0.28) obszedłem zmianą montażu; teraz w zakończeniu nie da się,
  bo to montaż kroniki pod jej własną narracją. Pytanie do Kamila: dodać do bramki regułę „izolowany skok > 0.18”
  albo skrócić zakończenie z dźwiękiem 1937 do ≤ 6 s. Film nie pokazany do decyzji.
  **Decyzja („Continue” = wariant polecany):** `studio.watch` liczy cięcie także przy izolowanym skoku: wynik
  > 0.18 (`SPIKE_SCENE`), sąsiednie klatki < 0.09 (`SPIKE_QUIET`); wynik > 0.30 jak dotąd. Wyniki z całego filmu
  (`metadata=print`), nie z `select`. Film rundy 2: 52 → 62 ujęcia, najdłuższe 5.8 s; dodatkowe cięcia obejrzane
  (11.42, 81.88, 119.67, 120.21 s to sklejki kroniki, reszta jak wyżej), fałszywych nie ma.
- Głos (zgoda Kamila „Yes”): ElevenLabs „Adrian – Cinematic History Storyteller” (`eQ3CIG9xw3bKocVQVkg2`),
  `eleven_v4`, jedno ujęcie 2065 znaków, 130,5 s, `mp3_44100_128` (192 kb/s jest tylko od planu Creator, pierwsza
  próba odrzucona bez kosztu). Kopia nagrania w `docs/previews/hindenburg_1937/voice/` (w rozdziale `voiceover.mp3`
  jest poza repo). Film 151,7 s (z Kokoro 169 s).
  Bramka `watch`: pass (152,0 s, 61 ujęć, najdłuższe 5,5 s, −14,0 LUFS, TP −2,0). Napisy: `audit_scene.audit`
  bierze wiersz głosu z `publish.synthetic` („narration voice …”), gdy rozdział ma `voiceover.*`; brak wpisu
  = błąd audytu (wcześniej CREDITS.md podawał Kokoro mimo nagrania ElevenLabs). Pakiet dla recenzenta:
  `docs/previews/hindenburg_1937/` (film, arkusz klatek, `script.json`, `review.md`, `CREDITS.md`).
- Demo Three.js (prośba Kamila: „zrób demo używając tego connectora … możesz mieszać oba formaty”). Konektor
  Three.js MCP tylko wyświetla interaktywną scenę w czacie, więc ten sam kod (Three.js r181, MIT) renderuję
  klatka po klatce w Chromium bez okna (Playwright, SwiftShader). Dwa płaskie schematy (`flutter`, `cells`)
  zastąpione scenami 3D w kolorach świata `newsreel`; reszta filmu i dźwięk bez zmian; `watch`: pass. Kod i opis:
  `docs/previews/hindenburg_1937/threejs_demo/`. Poza pipeline'em: typ ujęcia `threejs` wymaga zmiany kontraktu
  i decyzji Kamila. Context7 bez sprawdzenia (miesięczny limit wyczerpany); użyte tylko podstawowe klasy Three.js.
  Runda 2 demo (Kamil: „pełne 2–4 min z połączonych scen normalnych i 3D”): sześć scen 3D przeplecionych
  z kroniką (kamery czterech ekip, trasa nad Manhattan z linią brzegu Natural Earth, trzepot, 97 → 62, komory,
  kamery bez sterowca w chwili pożaru); każda oparta na twierdzeniu skryptu, „not to scale” tam, gdzie
  rozstawienie jest umowne. Ten sam głos i dźwięk, `watch`: pass (152 s, najdłuższe 5,5 s, −14,0 LUFS). Poprawka `pipeline.build`:
  `v` zdefiniowane przed `film_sound_bed` (render6 padł na UnboundLocalError po wszystkich klatkach).
  Runda 3 demo (Kamil: „Dodaj więcej. Followując historię i sceny zrób ten film ciekawy”): trzy nowe sceny 3D
  tam, gdzie kronika nie ma obrazu do słów lektora: liny z dziobu o 7:21 i „+4 minuty” do 7:25 (wysokość 295 ft
  w skali statku), zbiornik wody nad Wernerem Franzem (oznaczone RECONSTRUCTION, miejsce w statku nie rysowane),
  trzy teorie w kolejności narracji (żadna nie pokazana jako odpowiedź). Razem dziewięć ujęć 3D; mocne archiwum
  (pożar, Morrison, zdjęcie Franza, kronika z dźwiękiem) zostaje. Dziecięcy wątek Doehnera celowo bez rekonstrukcji.
  Złożenie przez `trim` + `concat` zamiast łańcucha `overlay` (przy dziewięciu nakładkach część scen 3D pokazywała
  tylko pierwszą i ostatnią klatkę; wykryte na stykówkach przed wysyłką). Pierwszy `watch` padł: liny i trzepot
  stykały się bez widocznego cięcia (6,5 s) — liny skrócone do 2,1 s, między nimi 1,25 s kroniki. `watch`: pass
  (61 ujęć, najdłuższe 5,5 s, −14,0 LUFS, TP −2,0).
- 2026-12-21 · hindenburg_1937, pełny film ~6 min (Kamil: „wydłuż lektor do 6 min, chcę mieć pełny film”,
  plan `docs/previews/hindenburg_1937/plan_6min.md` zatwierdzony: „To zgadzam się”). Nowy skrypt: 37 bloków,
  966 słów, cytaty z Wikipedii (LZ 129, Hindenburg disaster); jedno nagranie ElevenLabs za zgodą (330 s).
  **Zmiana kontraktu `scenes.json`:** nowy typ ujęcia `threejs` z polami `scene3d` (nazwa sceny w
  `studio/threejs/scenes3.js`), `beats` (kotwice słów, na które padają kolejne kroki sceny) i `corner`.
  Render: `studio/blender/threejs.py` — strona z three.js r181 (MIT, `npm ci` w `studio/threejs`) w Chromium
  z `config.BROWSER`, serwowana lokalnie (moduły ES nie ładują się z file://), klatka po klatce; brak three, node
  albo przeglądarki to błąd walidacji. Linie brzegu z `land-50m.json` (Natural Earth). Powtórzenia: dwa `threejs`
  pod rząd to błąd jak dla innych typów; ta sama scena może wrócić po wstawce z kroniki (kontynuacja: jej
  wcześniejsze beaty wypadają przed startem ujęcia), ale nie z tego samego słowa — klucz powtórzeń
  `(threejs, scene3d, at)`. Powód: `watch` wymaga cięcia co ≤6 s, a wyjaśnienia (trym, ładunek, plan pokładu)
  trwają 10–15 s lektora. Montaż: 92 ujęcia, 31 ujęć 3D (26 scen), kroniki 1936 (`rec36`, oznaczone HUD-em
  jako 1936) i 1937. Portret z `pathe` 148 / `rec36` 104 nie jest podpisany nazwiskiem — tożsamość niepotwierdzona.
  Stare pauzy i ujęcie `question` (narrator 1937 na końcu) usunięte; pauzy: 8,6 s ognia z dźwiękiem kroniki po
  „start” i 2 s przed „Sixty-two”.
- 2026-12-21 · hindenburg_1937, demo prezentera w Three.js (Kamil: „spróbuj zrobić jeszcze raz prezentera
  jak na początku tylko lepiej… przenieś pomysł, nie design” — z przykładem z innego czatu: postać w scenach,
  liczniki, napisy 2–4 słowa). Prezenter to rysowany operator kroniki z 1937 r. (`studio/threejs/presenter.js`:
  płaskie wycinanki na płaszczyznach w 3D, stawy ramion i nóg, mrugające oczy, zdziwienie, wskazywanie,
  zwrot do kamery); ilustracja, nie realna osoba. Sceny `p_*` w `studio/threejs/scenes4.js` (open, scale,
  skeleton, decks, helium, atl36, pencil) dzielą zestaw narzędzi z `scenes3.js`; plakietki z licznikami to DOM
  nad canvasem przypięty do punktu 3D. **Zmiana kontraktu `scenes.json`:** enum `scene3d` +7 nazw `p_*` (bez
  nowych pól). Demo 0–71 s złożone poza pipeline'em (`docs/previews/hindenburg_1937/presenter_demo_src/`):
  ujęcia `p_*` z tą samą gradacją nałożone na gotowy film, napisy ASS wypalone ffmpeg-iem; bez nowych
  wywołań ElevenLabs. Ujęcie `p_decks` skrócone do 5,9 s, bo `watch` nie widzi cięcia wewnątrz sceny 3D
  (ten sam kolor papieru). Do pełnego filmu po decyzji Kamila.
- 2026-12-21 · hindenburg_1937, prezenter toon (Kamil odrzucił płaskie wycinanki: „use proper animation engine”,
  przykład z innego projektu: Three.js, toon shading, kontury). Nowy zestaw `studio/threejs/toon.js`:
  MeshToonMaterial z 3-stopniowym gradientem, kontur inverted hull (granatowy), rim light w shaderze, tekstury
  z canvasa, cienie; prezenter z brył (głowa-kula, płaszcz lathe, ręce i nogi z kapsuł, oczy z
  spłaszczonych kul, kaszkiet). Sceny `t_*` w `studio/threejs/scenes5.js` (open, scale, skeleton, cells, decks,
  helium, atl36, pencil). **Zmiana kontraktu `scenes.json`:** enum `scene3d` +8 nazw `t_*`. `threejs.LAND`:
  całe pierścienie lądu (Natural Earth) dla wypełnionej mapy w `t_atl36`. Klatki oglądane w rundach stills przed
  renderem (5 rund). Demo `docs/previews/hindenburg_1937/presenter_toon_demo.mp4` (0–71 s, ten sam lektor).
  Napis HINDENBURG na kadłubie to osobna zakrzywiona naklejka (tekstura na lathe wychodziła lustrzanie).
- **2026-12-18 — Faza 1: bramki jakości w silniku (gałąź `feat/engine-quality-gates`, na PR #6).** Zasada:
  poprawki w kodzie, schematach, motywach, skillach i promptach; żadnej ręcznej edycji storyboardów odcinka.
  - Zmiany kontraktów:
    - `episode.json`: źródło ma opcjonalne `display_source` (2–80 znaków, bez rewizji, dat dostępu, DOI itd.);
      rozdział ma opcjonalne `mood` (tension, wonder, triumph, melancholy, investigation, calm).
    - `chapters/<id>/script.json`: opcjonalne listy `people` i `objects` (`{name, years?, query?}`) dla puli obsady.
    - `storyboard.json`: beat może mieć `text_only {why}` (świadomy wyjątek od limitu samych słów),
      element obsady `motif: true` (świadomie powracający obraz).
    - `worlds/*.json` i `timeline.json` (v5): świat ma opcjonalne `lift` (plama światła i cień pod odbitką
      i wycinanką), `slate` (metadane rozdziału w rogu), `stamp_place` (miejsce i szerokość stempli);
      timeline ma opcjonalne `slate` (tekst „NN · tytuł rozdziału”). Typy TS wygenerowane ponownie.
  - Render i napisy: `quote_card` pokazuje `citation.display_source` (czysty podpis), pełna metryka weryfikacyjna
    zostaje w `review.md` (nowa tabela „Sources”). Kompilator odrzuca `push` na karcie cytatu, który tnie tekst
    na krawędzi bezpiecznego kadru (podaje największy dopuszczalny zoom), stempel wychodzący poza kadr w każdym
    z 4 rogów i nazwę na `map_route` przeciętą krawędzią kadru. Wszystkie błędy storyboardu zgłaszane naraz.
    SRT: słowa skryptu zgubione przez strony napisów są odzyskiwane, cue < 250 ms są scalane
    (atlantic: 287 cue, min 270 ms, 684/684 słów skryptu w SRT).
  - Motyw `modern_dossier`: ciepła biel #F1ECE1, stonowany akcent #6FA3BF, ziarno i winieta, plama światła
    pod odbitkami, slate „NN · TYTUŁ · EXHIBIT NN” w lewym górnym rogu (czytelny także na jasnej karcie cytatu),
    stemple w prawym górnym rogu zamiast na środku obrazu.
  - Bramki anti-slop: beat z samymi słowami > 3 s = błąd (chyba że `text_only`); ten sam obraz > 2× w odcinku
    = błąd (chyba że `motif`); lint klisz (16 wzorców) = błąd; monotonia długości zdań = ostrzeżenie;
    `cast_pool.unshown`: osoba nazwana ≥ 2 razy (pełne imię lub nazwisko) albo pokazana tylko jako napis,
    bez portretu = ostrzeżenie. Reguły dopisane do `prompts/script_generator.md` i `voice_profile.md`.
  - Dźwięk bez kredytów: `library/music/<mood>/` i `library/sfx/<zdarzenie>/` (`studio/library.py`); pusta
    biblioteka nie zatrzymuje buildu, tylko pisze `output/library_needs.md` (świadomy wyjątek od zasady
    „brak assetu = błąd”, na prośbę użytkownika).
  - `studio/cast_pool.py`: osoby i obiekty skryptu → kandydaci z Met / Commons / Archive przed storyboardem;
    skill `plan-storyboard` zaczyna od puli.
  - Raport bramek na NIEZMIENIONYM `longform_test_atlantic_cable`: 6 klisz, brak „you” i 1. osoby; obraz Met 7708
    pokazany 4×, obraz Great Eastern RMG BHC3380 3×; 6 osób tylko jako napis (Pierce, Thomson ×2, Buchanan,
    Victoria, Whitehouse); 7 beatów z samymi słowami 5,7–7,7 s; 4 najazdy na karty cytatów tnące tekst
    (ch02 „bond”, ch04 „gooch”); nazwa „mid-ocean” ucięta w ch02. Stempli poza kadrem: 0.

## 11. Kiedy wrócić do mocniejszego modelu

Sonnet powinien wystarczyć do M0–M7. Przełączenie ma sens tylko dla:
pisania i redakcji samych skryptów (jakość tekstu), oceny wizualnej po M3/M6, gdy efekt „jest poprawny, ale nijaki",
oraz błędu, który nie ustąpił po 2 próbach i wpisie w sekcji 10.
- 2026-12-10, M0–M3 wykonane w jednej sesji. Odstępstwa od planu:
  - Napisy: strony liczy `timeline.py` (pauzy + interpunkcja + maks. 4 słowa / 24 znaki), a Remotion tylko je rysuje.
    Pakiet `@remotion/captions` jest zainstalowany, ale nieużywany (grupuje wyłącznie po odstępie czasu).
  - Akcja cue `cut` zastąpiona przez `reveal`; doszły pola `visual.crop`, `visual.quote`, `visual.highlight`.
  - Zdjęcia: okno 1080×1470 od góry kadru (kadrowanie `cover` wokół `focus`), pod nim rozmyta kopia.
    Karty (cytat, rycina) są centrowane w paśmie y 230–1190.
  - `rembg` domyślnie pobiera model BRIA RMBG (1 GB, licencja niekomercyjna). Wymuszony `u2net` (Apache-2.0).
  - Wycinanie tła ma kontrolę jakości: gdy obiekt nie oddziela się od tła, build staje (próg `MAX_HAZE`).
  - Weryfikacja cytatów: źródła z `pmcid` sprawdzane w pełnym tekście; pozostałe z DOI w tytule + abstrakcie z Europe PMC.
    Statusy: `QUOTE_IN_FULLTEXT`, `QUOTE_IN_ABSTRACT`, `UNVERIFIED_QUOTE`, `QUOTE_NOT_IN_SOURCE` (ten blokuje build).
  - Europe PMC nie ma archiwum rycin dla każdej pracy OA (np. Wiley PMC8247021 zwraca pusty XML) — wtedy czytelny błąd.
  - Skrypt aksolotla napisany od nowa, tylko z twierdzeń mających dosłowny cytat w źródle. Wypadły: „65 tygodni",
    porównanie z genomem człowieka, liczby o populacji (brak otwartego źródła z cytatem) i zmyślone dane wykresu.
  - Lint i `verify.py` (M5, część deterministyczna) są już napisane; zostaje recenzja modelu i decyzja użytkownika.
- 2026-12-10 — głos skryptu (zmiana kontraktu `script.json`), po uwadze użytkownika „teksty jak z generatora":
  - Zasady pisania są w `prompts/voice_profile.md` (dziesięć reguł z transkrypcji twórcy wzorcowego): jedna historia,
    otwarcie pytaniem lub reakcją, nazwane osoby i miejsca, pytanie widza, reakcja w pierwszej osobie, przyznana niewiedza.
  - `no_claim_reason` ma wartości: `transition, joke, question, reaction, opinion, analogy, owner_anecdote`.
  - Limity shorta: 110–230 słów, 5–12 bloków (`studio/config.py`).
  - Liczba wypowiedziana musi mieć twierdzenie gdziekolwiek w skrypcie; liczba pokazana na ekranie w tym samym bloku.
  - `studio/lint.py` zgłasza też: brak pytania, brak „you", brak pierwszej osoby, bezimienny autorytet („a scientist"),
    cytowanie czytane na głos, narrację przepisaną z cytatu (6 wspólnych słów z rzędu).
  - Pierwsza osoba: zmyślone zdarzenia zakazane; reakcje i opinie dozwolone, podpisuje je użytkownik przez `meta.reviewed`.
  - Pilot napisany od nowa jako jedna historia: Paryż 1864–1867, Auguste Duméril (źródła PMC9117742, PMC10364608).
    Stary skrypt (lista faktów) został jako `tests/fixtures/script_sample.json`. Nowa scena rysowana `gill_cut`.
  - Konto wzorcowe to `doktor_z_tiktoka` (w `docs/format_notes.md` było błędnie `doktorztiktoka`); jego filmy mają 28 s – ok. 3 min.

## 12. Plan v3 — audyt z 2026-12-10 (zatwierdzony przez użytkownika)

### Kontekst
Render pilota (Paryż 1864, 83,5 s) to pokaz slajdów: 10 ujęć, średnio 8,3 s, statyczne zdjęcia, karty cytatów
na pustym tle, rozmyty dolny pas, małe napisy, brak muzyki i przejść. Nie został pokazany. Cel: system, który
robi Shorts na poziomie kanałów z wyświetleniami, z oceną filmu przez Gemini (subskrypcja) i z pełnym obiegiem
z 6 promptów Kamila (pomysł → tytuł/miniatura → wzorce → skrypt → notatki montażowe → pakiet uploadu).

### Audyt — najważniejsze ustalenia (z plikami)
**Montaż (przyczyna główna):** „jeden blok = jeden obraz” jest zaszyte w schemacie (`schemas/script.schema.json`
`visual`), walidacji (`studio/script.py:80-211`), nazwach plików `bNN.*` (`studio/assets.py:125-231`),
`timeline.py:82-192` i `remotion/src/types.ts:49`, `Episode.tsx:22-79`. Bloki to twarde cięcia `<Sequence>`.
`Photo.tsx` pokazuje zdjęcie w oknie 1080×1470, pod nim rozmyta kopia. Napisy 68 px, bez animacji wejścia.
Ken Burns jeden, liniowy, na cały blok.
**Dźwięk:** 3 syntetyczne efekty (`studio/audio.py:65-84`), muzyka tylko z ręcznego pliku, stała głośność 0,1,
bez przyciszania pod głos (PLAN M6.4 tego wymagał). Brak pomiaru LUFS po miksie.
**Zasoby:** wideo z Commons nieobsługiwane (`sources/wikimedia.py:100,122`). `sources/http.py`: brak ponowień
przy timeoucie, `Retry-After` jako data rzuca wyjątek, `.json()` poza try (stąd awaria `find_assets`).
**Kontrola jakości:** `studio/watch.py` nie mierzy długości ujęć, pustej powierzchni, wielkości napisów, LUFS.
Bramka w `build_video.py:63-67` ignoruje werdykty z `review.md`.
**Remotion:** zainstalowane, nieużywane: `@remotion/effects`, `@remotion/media`, `@remotion/captions`
(dwa pierwsze brak w `package.json`). Brak `@remotion/transitions`, `rough-notation`, `motion-blur`.
**Treść:** brak benchmarku konkurencji, wyboru pomysłu, tytułu, miniatury, opisu z rozdziałami, tagów.
Skrypt 229 słów to za dużo (research: najlepsze Shorts 50–60 s). Reakcje w 1. osobie pisze model,
`owner_notes.md` nie istnieje. Sprzeczności w PLAN.md (limity słów, ścieżka Chromium, kolejność sekcji).
**Polityka YouTube (lipiec 2025):** powtarzalne treści z jednego szablonu tracą monetyzację → wzorce + zmienność.

### Decyzje
- Subskrypcja Gemini działa na komputerze Kamila. Kontener w chmurze odpada: logowanie `agy` wymaga
  wklejenia jednorazowego kodu z przeglądarki, który trafiłby do czatu, a stan logowania znika z kontenerem
  przy każdej nowej sesji. Zmiana środowiska tego nie rozwiązuje (sieć da się otworzyć, logowania nie).
- Badanie konkurencji robi Gemini (`agy`, linki YouTube + wyszukiwarka Google), nie Apify.
- Struktura: wzorce z wielu hitów, każdy odcinek inny wariant (nie kopia jednego filmu).
- Higgsfield nie jest używany w tym projekcie. Muzyka i efekty: ElevenLabs (Music i Sound Effects przez
  `api.elevenlabs.io`, klucz już zapisany w środowisku), każde wywołanie za zgodą z podaną ceną;
  albo pliki wgrane przez Kamila do `episodes/<slug>/manual/`. Poziomy przyciszania biorę z `fruit-drama-episode`.
- Z opisu od Gemini biorę: podział ról (Claude = reżyser i kontrola, `agy -p` = research, analiza linków YouTube,
  szkice w JSON przez `--output-format json` / `--json-schema`), subagenta i wspólny `AGENTS.md`.
  Nie biorę: (a) analizy lokalnego mp4 przez wycięte klatki — to gubi dźwięk, czyli całą przewagę Gemini;
  najpierw test, czy `agy` przyjmuje mp4 z dźwiękiem; (b) obrazów i wideo z Nano Banana/Veo do treści
  faktograficznej (zakaz w CLAUDE.md); dozwolone najwyżej do miniatury/okładki bez faktów.
  Nazw modeli „Gemini 4 Hydrogen/Neon/Carbon/Argon” i limitów planów nie zweryfikowałem — sprawdzę `agy --help` po podłączeniu.
- Metody do ponownego użycia z własnego skilla Kamila `pov-history-episode`: `multiplier.py`
  (wyświetlenia / mediana 14 sąsiednich filmów), `frame_metrics.py`, plik „Pattern Set” z liczebnością prób.

### Etap 0 — dostęp i narzędzia (Kamil + ja)
1. Kamil: Remote Control na komputerze (Claude desktop → Settings → Claude Code → Remote Control), folder
   roboczy dodany do listy; instalacja `agy` (Mac/Linux natywnie, Windows przez WSL2) i jedno logowanie.
2. Ja: `list_computer_folders` → `request_computer_folder`; test `agy -p` (tekst, link YouTube, plik mp4).
   Wynik testu zapisany w PLAN §5: co `agy` faktycznie przyjmuje (wideo z dźwiękiem czy tylko obraz).
3. Subagent w repo `.claude/agents/gemini.md` (model haiku): woła `agy -p` na komputerze Kamila (`_host`),
   zapisuje wynik do pliku w repo, zwraca ≤10 linii streszczenia. `AGENTS.md` w repo: wspólne zasady dla Claude i `agy`
   (kopia twardych reguł z CLAUDE.md: źródła, licencje, brak generowanego wideo do faktów, format 9:16, limity).
   Skill `gemini-review` z gotowymi promptami (recenzja filmu, research, rozbiór konkurencji).
4. Skille Remotion: `scripts/fetch_skills.sh` (już jest). Pluginy do włączenia przez Kamila na claude.ai:
   Remotion, YouTube Transcriber (karta wysłana).

### Etap 1 — wzorce konkurencji (Gemini)
- Prompt 1 Kamila jako skill `scout`: Gemini szuka kanałów naukowych Shorts/TikTok, zwraca listę filmów
  z wyświetleniami; `multiplier.py` liczy hity (≥2×) i słabe (<0,6×).
- Prompt 3 jako rozbiór: dla 10 hitów i 10 słabych Gemini zwraca tabelę ujęć (czas, kadr, ruch, audio,
  mechanizm retencji) w JSON według schematu.
- Wynik: `docs/pattern_set.md` (wersjonowany, z liczebnością) i progi w `studio/config.py`
  (długość ujęcia, słowa/s, długość filmu, wielkość napisów, udział muzyki). Różnica z <5 filmów = trop, nie reguła.

### Etap 2 — kontrakt ujęć (wpis w PLAN §10)
- `script.json`: blok dostaje `shots: [{anchor?, visual}]` zamiast jednego `visual` (pierwsze ujęcie bez kotwicy).
  Pliki: `schemas/script.schema.json`, `studio/script.py`, `studio/assets.py` (klucz `bNNsM`),
  `studio/credits.py`, `studio/timeline.py` (wzorzec: istniejące `video_segments`, `anchor_time`),
  `remotion/src/types.ts`, testy + fixture.
- Walidacja po wyrównaniu: ujęcie ≤ próg z Pattern Set (start 3,5 s), zmiana ruchu między ujęciami.

### Etap 3 — render (skille `remotion-markup`, `remotion-captions`; API sprawdzone w Context7)
- Pełny kadr 9:16 bez rozmytego pasa; zdjęcie wypełnia kadr z kadrowaniem wokół `focus`.
- Przejścia: `TransitionSeries` + nakładki (`TransitionSeries.Overlay`, `lightLeak`) z wyrównaniem czasu do głosu.
- Przybliżenia na kotwicach słów (`interpolate` z `perceptual-scale`, `@remotion/motion-blur` przy szybkich ruchach).
- Wygląd archiwalny dla rycin i dagerotypów: `@remotion/effects` (`paper`, `noise`, `vignette`, `duotone`);
  `Config.setChromiumOpenGlRenderer('angle')`.
- Napisy: 1–3 słowa, ≥ 84 px, wejście sprężyną, wyróżnienie słowa kluczowego wielkością/kolorem.
- Karty cytatów: duże, na tle źródła; podkreślenie `@remotion/rough-notation`.
- Oznaczenia (strzałka, kółko) tylko z kotwicą w punktach sprawdzonych na klatce.
- Wszystkie nowe pakiety w wersji 4.0.549 (`npx remotion add`).

### Etap 4 — dźwięk
- Podkład według emocji fragmentu (pole `music` na rozdział), crossfade 0,5–1 s, cisza przed kluczowym faktem.
- Przyciszanie pod głosem z czasów słów (`<Audio>` z `@remotion/media`, `volume` z interpolate):
  podkład ok. −22 LUFS, ok. 11–12 dB pod głosem. Efekty 1–3 na film, z ElevenLabs Sound Effects lub plików Kamila zamiast syntezy.
- Po renderze: `ebur128` (−14 LUFS, TP ≤ −1) i Whisper na miksie (≥ 95% słów).

### Etap 5 — zasoby
- Wideo z Commons (.webm → H.264), 15–25 zasobów na odcinek, mapa trasy Meksyk–Paryż (`remotion-maps`, static).
- Naprawa `sources/http.py` (ponowienia, `Retry-After` jako data, JSON w try) + testy.

### Etap 6 — treść i pakiet (prompty 2, 4, 5, 6)
- Pilot od nowa: 45–60 s, 120–160 słów, obraz haczyka w 1,5 s, jedna historia.
- `prompts/titles.md`: 5 tytułów + 5 tekstów okładki (≤ 4 słowa) według wzorców z Etapu 1.
- Notatki montażowe generowane z `timeline.json` (`output/editor_notes.md`): ujęcia, tekst, muzyka.
- Pakiet: `output/upload.md` — tytuł, opis z rozdziałami i źródłami, tagi, przypięty komentarz,
  informacja o treści syntetycznej gdy trzeba.
- `owner_notes.md` dla pilota (Kamil, 5 minut) albo jawne oznaczenie reakcji jako napisanych przez model.

### Etap 7 — bramka jakości i recenzja
- `studio/watch.py`: cięcia i długość ujęć, pusta powierzchnia, LUFS, muzyka w przerwach mowy; próg = stop.
- Recenzja przez Gemini całego mp4 (Etap 0); lista uwag z czasami → poprawki → ponowny render.
- `build_video.py` wymaga werdyktów OK w `review.md` dla wersji nie-roboczej.

### Etap 8 — porządki
- PLAN.md: limity, ścieżka Chromium, kolejność §10/§11, §9; `docs/format_notes.md`; nagłówek `review.md`.

### Weryfikacja
- Po każdym etapie: `.venv/bin/python -m pytest -q` i `cd remotion && npx tsc --noEmit`.
- Klatki kontrolne (`--stills`) obejrzane po każdej zmianie wizualnej.
- Pełny render → `python -m studio.watch` (nowe metryki w progach) → recenzja Gemini z dźwiękiem →
  dopiero potem wysyłka Kamilowi.

### Koszty (każde wywołanie za zgodą)
- ElevenLabs: nowy lektor pilota ok. 900 znaków (zostało ok. 58 600).
- ElevenLabs muzyka/efekty: koszt podam przed wywołaniem (cennik sprawdzę w API); alternatywa — pliki od Kamila.
- Gemini: z subskrypcji. Apify: 0 (odrzucone).

## 13. Plan v4 — po storyboardzie (propozycja z 2026-12-15, czeka na akceptację użytkownika)

Stan: system storyboardu działa (4.4), pilot aksolotla zbudowany z niego (`output/aksolotl_storyboard_v1.mp4`,
animatyk `output/animatic_1-2.png`), bramka `watch --continuous` przechodzi. Etapy v3 nadal otwarte (Gemini,
wzorce konkurencji, pakiet uploadu) są tu włączone w kolejność. Jeden etap naraz; po każdym: testy, wpis w §9, commit.

### Etap 0 — decyzje użytkownika (przed etapem 2)
- Czy kierunek „stół przyrodnika + jeden rysowany bohater” jest dobry? Od tego zależy, czy inwestujemy w rysunek.
- Hosty do szukania skanu pracy Duméril o regeneracji: `www.biodiversitylibrary.org`, `gallica.bnf.fr` (dziś zablokowane).
- Zdjęcia CC BY-SA w filmie z monetyzacją oraz oznaczenie muzyki z AI na YouTube.
- Temat drugiego odcinka (test, czy system działa poza aksolotlem).

### Etap 1 — szybsza praca na storyboardzie (mały)
- Pamięć podręczna wyrównania głosu: wynik `align` zapisany z sumą kontrolną nagrania i skryptu; dziś każde
  uruchomienie to ok. 3,5 min Whispera. Akceptacja: drugie `--stage timeline` bez zmian trwa < 30 s.
- `--animatic` renderuje klatki równolegle (4 naraz). Akceptacja: animatyk 16 beatów < 1 min.

### Etap 2 — bohater na poziomie ryciny
- Przerysowanie aksolotla w `stage/figures.tsx`: sylwetka i proporcje z ryciny Duméril & Bibron, kreskowanie,
  cętki, płetwa z falą, skrzela z frędzlami jak na rycinie; stany bez zmian (gilled, small_gills, land, cut).
- Akceptacja: klatka porównawcza bohater | rycina | kadr z nagrania 2023 obejrzana przez Read; ta sama postać.
- Rejestr figur w jednym pliku (`worlds/figures.json`) czytanym przez Python i TS; test, że listy się zgadzają.
- Zasada (decyzja użytkownika z 2026-12-15): rysunek zostaje tam, gdzie pomaga opowiedzieć historię (zmiana
  stanu zwierzęcia, której nie pokaże żaden prawdziwy materiał). Tam, gdzie jest prawdziwe zdjęcie, rycina
  albo nagranie tej samej rzeczy, pierwszeństwo ma prawdziwy materiał.

### Etap 3 — poprawki pilota z przeglądu
- Reguły płynności (zasada nadrzędna z 4.4), sprawdzane przy kompilacji:
  - każda akcja ma `why` (co w opowieści ją wywołuje); animatyk je drukuje;
  - najwyżej jeden „głośny” efekt naraz (push/punch/stamp/mark/state/enter) w oknie 600 ms; inaczej to stos efektów;
  - ruch ma kierunek historii: wejście z tej strony, z której przychodzi rzecz (trasa, czas), wyjście w stronę następnej;
  - jeden język ruchu ze świata (krzywe i czasy w `worlds/<id>.json`), żadnych osobnych ustawień per efekt.
- Przegląd pilota pod tym kątem: lista miejsc, gdzie efekt nie wynika ze słów lektora, i ich poprawka.
- Nagranie 720×480: sprawdzić `fit: cover` vs odbitka na telefonie (prywatny upload robi użytkownik).
- Beat „paper” (47,7–53 s): skan pracy, jeśli etap 0 da hosty; inaczej łańcuch „cut → regrew → paper”.
- Paski autorów: czytelność na telefonie, ewentualnie 30 px.
- Przegląd skillem `review-video`, a z komputerem Kamila także `gemini-review` (obraz + dźwięk razem).
- Akceptacja: lista uwag z przeglądu pusta albo każda opisana w §10.

### Etap 4 — storyboard pisany z planu, nie ręcznie
- Skill `storyboard`: z `script.json` i `fact_sheet.md` powstaje szkic `storyboard.json` (słownik efektów, reguły,
  przykład aksolotla), potem kompilacja i animatyk do akceptacji. Model poprawia, aż kompilator nie zgłasza błędów.
- Kontrakt: w odcinku ze storyboardem `visual` w skrypcie staje się opcjonalne (zmiana 4.1, wpis w §10).
- Akceptacja: szkic dla nowego odcinka kompiluje się bez ręcznych poprawek w kodzie.

### Etap 5 — drugi odcinek od zera
- Nowy temat z etapu 0: skrypt 45–60 s, źródła, głos (ElevenLabs za zgodą na konkretne wywołanie), storyboard,
  animatyk do akceptacji, pełny render, przegląd. To test, czy system jest systemem, a nie jednym filmem.

### Etap 6 — dźwięk
- Prawdziwe efekty zamiast syntetycznych `hit/pop/whoosh`: kartka, pieczątka, cięcie (ElevenLabs Sound Effects za
  zgodą albo pliki od użytkownika). Sprawdzić, że spadek muzyki w `still` jest słyszalny (pomiar w oknach `drops`).

### Etap 7 — drugi świat i inne kanały
- Drugi plik w `worlds/` (np. współczesne biurko z wydrukami albo archiwum) i ten sam storyboard przełączony na
  niego. Akceptacja: zmiana świata nie wymaga zmian w kodzie ani w storyboardzie poza `world.id`.

### Etap 8 — wzorce i pakiet publikacji (z v3, Etapy 1 i 6)
- Rozbiór konkurencji przez Gemini na komputerze Kamila (wymaga Remote Control i `agy`).
- `output/upload.md`: tytuły, opis ze źródłami i rozdziałami, tagi, informacja o treści syntetycznej.

## 14. Plan v6 — od szkicu do pierwszej publikacji (propozycja z 2026-12-17, czeka na akceptację)

Cel: jeden film `south_sea_1720` gotowy do wrzucenia, a po drodze naprawa tego, co pokazał jego przegląd.
Kolejność według wartości: najpierw to, co blokuje publikację, potem to, co przyspiesza następne odcinki.

### Etap A — `south_sea_1720` do publikacji (blokuje: decyzje Kamila)
1. Kamil: werdykty 9 twierdzeń w `chapters/ch01_monument/review.md` i decyzja o bloku 1 (narracja powtarza
   napis z pomnika; przeredagowanie = nowe nagranie ok. 200 znaków, ok. 100 kredytów).
2. Muzyka: plik Kamila w `manual/` (0 kredytów) albo ElevenLabs Music, jeden utwór ok. 65 s (cena przed
   wywołaniem). Przed publikacją: warunki licencji muzyki ElevenLabs dla planu Starter (otwarte od 2026-12-11).
3. Build bez `--draft`: wymaga werdyktów OK w `review.md` (v3 Etap 7, dziś niespełnione) — dopisać tę bramkę.
4. Pakiet: `package.py` → `upload.md` (tytuł, opis ze źródłami i licencjami, tagi), 5 tytułów + 5 tekstów okładki.
5. Pełny render, `watch`, przegląd, wysyłka Kamilowi. Publikuje Kamil.

### Etap B — błędy systemu znalezione na `south_sea_1720` (0 kredytów)
1. Build `--offline` nadpisuje w `review.md` sprawdzone cytaty na `UNVERIFIED_QUOTE`. Offline ma zostawiać
   poprzednie werdykty i to mówić. Test.
2. Pusty kadr przy wymianie elementów (0,4–1 s, np. 14,0 s): reguła kompilatora — po cięciu nowy element ma wejść
   w ciągu 300 ms albo błąd z podpowiedzią (`dur: 0` dla ruchu kamery przy cięciu).
3. Napisy na pełnoekranowej rycinie zakrywają dowód (podkreślenie „SOUTH SEA”). `place_captions` ma brać pod
   uwagę znaczniki, nie tylko elementy; gdy nie ma miejsca — błąd zamiast cichego nałożenia.
4. Punkty znaczników zgadywane na oko (3 rundy klatek). `--stills t --grid`: klatka z siatką współrzędnych
   elementu, żeby punkt czytać z obrazu. Pole `size` dla znaczników (krótkie słowo = krótkie podkreślenie):
   zmiana kontraktu storyboardu → wpis w §10.

### Etap C — porządki (0 kredytów; częściowo Kamil)
1. Kamil: merge PR #2, przestawienie PR #3 na `main`, merge.
2. v3 Etap 8: sprzeczności w PLAN.md (limity słów, kolejność sekcji, stan §9), REPO_MAP, lista zadań.

### Etap D — drugi odcinek szybciej niż pierwszy (koszt: głos, za zgodą)
1. Nowy temat w domenie `history` lub `essay` od zera: `draft_storyboard --fetch-candidates` + Archive
   (`prelinger`, `universal_newsreels`) — prawdziwe nagranie w filmie, nie tylko ryciny.
2. Trafność kandydatów (dziś 2/6): zapytanie z encji skryptu (`sources`, nazwy, lata) zamiast słów bitu;
   miara na `south_sea_1720` i drugim odcinku.
3. Mierzyć czas od pomysłu do szkicu; cel: szkic z głosem w jednej sesji.

### Etap E — wzorce konkurencji (wstrzymane do decyzji Kamila)
v3 Etap 1 przez Gemini/`agy` na komputerze Kamila (Remote Control). Do tego czasu progi z `research_notes/`.

### Koszty
- Etap A: muzyka (jeśli ElevenLabs) i ewentualnie ok. 100 kredytów na poprawiony blok 1.
- Etap D: głos drugiego odcinka, ok. 500 kredytów za 60 s. Każde wywołanie osobno za zgodą.
