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
9. Brak pliku głosu: estymator (ok. 150 słów/min, pauza 250 ms między blokami), `draft=true`, `audio.voice=null`.

Test jednostkowy bez Whispera: funkcja dopasowująca przyjmuje gotową listę `{word,start,end}` — testuj ją
na ręcznie zbudowanych danych (pominięte słowo, liczba słownie, powtórzone zdanie).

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
| npm, PyPI | działa | |
| `www.nature.com`, `science.org`, `api.pexels.com`, `svs.gsfc.nasa.gov`, `api.elevenlabs.io`, `fonts.googleapis.com` | **zablokowane** | nie projektuj niczego, co ich wymaga |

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

## 12. Plan v3 — po samoocenie rendera z 2026-12-10 (film roboczy NIE został pokazany użytkownikowi)

Werdykt: wygląda jak pokaz slajdów zbudowany przez bota. Przyczyna leży w kontrakcie: jeden blok = jeden obraz,
więc ujęcie trwa średnio 8,3 s (10 ujęć na 83,5 s).

Zmierzone wady (arkusze `output/watch/`):
- 0–7 s: jedno nieruchome zdjęcie, na którym nie widać pyska zwierzęcia. Haczyk jest tylko w tekście.
- Rycina (7–15 s) i druga rycina (62–68 s) przycięte tak, że nie wiadomo, co pokazują. „34" wisi na środku obrazu.
- Portret Dumérila: 12 s jednego kadru, podpis na klatce piersiowej.
- Karty cytatów: mała kartka na pustym tle przez 6 s i 10 s. Jedna trzecia kadru u dołu to rozmyte wypełnienie.
- Napisy za małe i za nisko; brak wyróżnienia słów kluczowych wielkością.
- Zakreślenie „gills, for life" wskazuje rozmyte tło, a strzałki na nagraniu nie trafiają w skrzela.
- Scena rysowana: płaski clip-art, 12 s; w 61,5 s dwa podpisy nakładają się na siebie.
- Wycinanka na końcu: biała obwódka, mała, nieruchoma.
- Brak muzyki, brak przejść, brak przybliżeń zsynchronizowanych ze słowami. Efekty dźwiękowe: 3 syntetyczne.
- Skrypt: 229 słów i 83,5 s to za długo; środek (życiorys, pięć samców i samica) nie posuwa historii.
- Recenzja: model ogląda klatki co 0,5 s i nie słyszy dźwięku. Nie oceni głosu, rytmu ani muzyki.

Kolejność prac:
1. **Wzorzec liczbowy.** 5–8 kanałów naukowych Shorts z wynikami: długość, słowa na minutę, średnia długość ujęcia,
   wielkość i położenie napisów, udział muzyki. Wynik w `docs/benchmark.md`, progi w `studio/config.py`.
2. **Kontrakt.** `visual` w bloku zastąpić listą `shots[]` zakotwiczonych na słowach (wpis w sekcji 10). Limit: ujęcie ≤ 3,5 s
   bez zmiany obrazu lub ruchu kamery.
3. **Render.** Pełny kadr 9:16 bez rozmytego pasa; napisy 1–3 słowa, min. 84 px; przejścia (`@remotion/transitions`);
   przybliżenia na kotwicach; nagranie na pełną szerokość z kadrowaniem; warstwy wycinanek nad tłem; podkład muzyczny
   z przyciszaniem pod głos; efekty dźwiękowe z plików zamiast syntezy.
4. **Zasoby.** 15–25 na odcinek zamiast 7: wideo z Commons, mapa trasy Meksyk–Paryż, zdjęcia miejsca i epoki.
5. **Skrypt pilota.** 130–160 słów, 45–60 s, obraz haczyka w pierwszych 1,5 s.
6. **Bramka jakości.** `studio.watch` liczy długości ujęć, pustą powierzchnię kadru i wielkość napisów; przekroczenie progu
   zatrzymuje build. Recenzja całego pliku wideo z dźwiękiem przez model, który przyjmuje wideo (Gemini) — wymaga klucza.

Zainstalowane: oficjalne skille Remotion (`bash scripts/fetch_skills.sh`, katalog `.claude/skills/remotion-*`, poza repozytorium).
Zablokowane hosty potrzebne do punktu 3: `remotion.media` (efekty dźwiękowe).
