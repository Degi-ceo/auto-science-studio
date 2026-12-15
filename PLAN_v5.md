# PLAN v5: Architektura Long-Form & Multi-Genre (`Stage v5`)

> Dokument od użytkownika (2026-12-15). Wdrażany ściśle etapami z sekcji 7; stan i odstępstwa w `PLAN.md` §9 i §10.

## 1. Cel i twarde zasady

Przejście z potoku zoptymalizowanego pod 60-sekundowe pionowe filmy naukowe (9:16) na modularny system produkcyjny dla filmów długich (10–25 min, 16:9) i krótkich (9:16) w dowolnej niszy (nauka, historia, biznes, technologia, kryminał, esej).

Zasady nienegocjowalne przeniesione z v4:

* Brak cichych fallbacków: brak assetu, błąd licencji, kolizja układu lub niespełniony kontrakt kończą build kodem `!= 0`.
* Zdarzenia są zakotwiczone do słów nagrania (Whisper), nigdy do sztywnych sekund.
* Każda akcja w storyboardzie wymaga pola `why` uzasadniającego zmianę w narracji.
* Każdy odcinek kompiluje się deterministycznie do `timeline.json`, a Remotion pozostaje czystym rendererem bez logiki biznesowej.

## 2. Struktura katalogów i model rozdziałowy (`Episode → Chapters`)

Zamiast jednego pliku `storyboard.json` na cały film, odcinek dzieli się na niezależne rozdziały po **45–90 s** (12–20 beatów). Short (9:16) to po prostu odcinek z jednym rozdziałem.

```text
domains/
  science.json                 # twarde cytaty (Europe PMC / DOI), zakaz generowanych wizualiów
  history.json                 # archiwa, książki, URL/Wayback, dozwolone mapy/rekonstrukcje
  essay.json                   # tryb redakcyjny / biznesowy / technologiczny
worlds/
  naturalist_table.json        # styl + mapowanie foley
  editorial_desk.json
schemas/
  domain.schema.json
  episode.schema.json
  chapter_script.schema.json
  chapter_storyboard.schema.json
  timeline.v5.schema.json      # JEDNO źródło prawdy (generuje remotion/src/stage/types.ts)
episodes/<slug>/
  episode.json                 # konfiguracja odcinka, format, domena, kolejność rozdziałów, źródła
  chapters/
    ch01_hook/
      script.json              # tylko narracja i twierdzenia (bez pól visual/shots)
      storyboard.json          # obsada, beaty, akcje dla tego rozdziału
      audio/
        voice.wav
        voice_transcript.json  # cache Whispera per rozdział (zero dryfu w długim filmie)
      timeline.json            # skompilowany v5 + input_hash
      output/
        chapter.mp4            # cache renderu rozdziału
        shot_plan.md
        animatic.png
  output/
    final.mp4                  # sklejone rozdziały + ciągły miks muzyki/przejść
    subtitles.srt              # napisy zewnętrzne (dla 16:9)
    chapters_yt.txt            # znaczniki czasowe do opisu YouTube
    credits.json
    description.txt
```

## 3. Kontrakt 1: Profil domenowy (`domains/<name>.json`)

Zastępuje zaszyte na sztywno w `script.py` i `verify.py` reguły popularnonaukowe (Europe PMC, przymusowy cytat dla każdej liczby).

```json
{
  "id": "history",
  "verification": {
    "mode": "source_required",
    "providers": ["wikimedia", "europepmc", "doi", "web_archive", "local_pdf", "manual_citation"],
    "require_quote_match": false,
    "require_claim_for_numbers": true,
    "require_human_review_for_release": true
  },
  "licensing": {
    "allowed": ["PD", "CC0", "CC BY"],
    "allow_share_alike": false
  },
  "visual_policy": {
    "allow_generated_illustrations": false,
    "allow_stock_broll": true,
    "credit_placement": "caption_and_description"
  },
  "limits": {
    "chapter_words_min": 90,
    "chapter_words_max": 260,
    "max_accents_per_min": 6,
    "min_accent_gap_ms": 4000,
    "max_still_sec": 3.5,
    "max_static_sec": 4.5
  },
  "voice_profile": "prompts/voice_profiles/history.md"
}
```

Tryby `verification.mode`:

* `strict_quote`: zachowuje obecne działanie dla nauki — cytat musi zgadzać się z pełnym tekstem/abstraktem źródła.
* `source_required`: każde twierdzenie wymaga wpisu w `episode.sources` (URL, książka, raport PDF, archiwum), bez wymuszania dopasowania podciągu w Europe PMC.
* `editorial`: tryb eseistyczny/komentarzowy — źródła są opcjonalne poza cytowanymi danymi liczbowymi.

Domyślne `allow_share_alike: false` blokuje `CC BY-SA` ze względu na ryzyko przy monetyzacji (można nadpisać jawnie na poziomie domeny lub konkretnego odcinka).

## 4. Kontrakt 2: `episode.json`

Centralny manifest odcinka. Współdzieli rejestr `sources` między wszystkimi rozdziałami, żeby nie duplikować źródeł w wielu plikach.

```json
{
  "version": 5,
  "meta": {
    "slug": "tulip_mania_1637",
    "title": "The Bubble That Never Happened?",
    "domain": "history",
    "world": "editorial_desk",
    "format": "long_16x9",
    "fps": 30,
    "captions_mode": "srt_only",
    "reviewed": false
  },
  "audio": {
    "target_lufs": -14.0,
    "music_tracks": {
      "curiosity": "manual/music_curiosity.mp3",
      "tension": "manual/music_tension.mp3",
      "resolution": "manual/music_resolution.mp3"
    }
  },
  "sources": {
    "goldgar_2007": {
      "type": "manual_citation",
      "label": "Goldgar, Tulipmania (2007)",
      "author": "Anne Goldgar",
      "year": 2007
    }
  },
  "chapters": [
    {
      "id": "ch01_hook",
      "title": "The 1637 Myth",
      "music": "curiosity",
      "set": "light",
      "transition_in": "none"
    },
    {
      "id": "ch02_ledger",
      "title": "Inside the Haarlem Ledgers",
      "music": "tension",
      "set": "dark",
      "transition_in": "crossfade_400ms"
    }
  ]
}
```

Parametr `format` rozwiązuje geometrię w `studio/config.py`:

* `long_16x9`: `1920×1080`, bezpieczna strefa bez dolnych napisów, domyślne `captions_mode: "srt_only"`.
* `short_9x16`: `1080×1920`, rezerwacja dolnych `320 px` pod napisy, domyślne `captions_mode: "burned"`.

## 5. Kontrakt 3: `chapters/<id>/storyboard.json` (v5)

Eliminuje sztywne piksele 9:16 oraz ręcznie kodowane w React figury pod konkretny temat (`figures.tsx`).

### 5.1. System stref i relatywnego pozycjonowania (`layout`)

Zamiast surowych pikseli `home: { x, y, w }`, każdy element obsady deklaruje strefę lub współrzędne znormalizowane `0.0–1.0` względem bezpiecznego kadru:

```json
{
  "id": "ledger_scan",
  "kind": "print",
  "source": { "type": "commons", "title": "File:Haarlem_1637.jpg" },
  "caption": "Haarlem auction ledger, 1637",
  "layout": {
    "zone": "left_half",
    "scale": 0.85,
    "tilt_deg": -1.5,
    "allow_overlap": false
  }
}
```

Dozwolone strefy: `center`, `left_half`, `right_half`, `top_center`, `bottom_center`, `grid_2x1_a`, `grid_2x1_b`, `grid_3x1_a/b/c`, `sidebar_right` oraz jawne `rel: { x, y, w }` (w skali `0.0–1.0`) lub relacyjne `beside: "<cast_id>"`. Kompilator przelicza je na konkretne piksele z uwzględnieniem proporcji pobranego assetu.

### 5.2. Uniwersalne rodzaje elementów (`cast.kind`)

Zastępują zarówno stare sceny v3, jak i tematyczne `figures.tsx`:

| `kind` | Zastosowanie | Źródło danych |
| --- | --- | --- |
| `print` | Zdjęcie, rycina, skan dokumentu z ramką i podpisem | Commons / PDF / `manual/` |
| `cutout` | Wycięty obiekt (`rembg` + `u2net`) ze światłem/cieniem | Dowolny obraz |
| `footage` | Prawdziwe wideo z segmentami i obsługą `freeze_frame` | Praca / archiwum / `manual/` |
| `quote_card` | Karta cytatu/dokumentu z animowanym zakreślaczem | Tekst + `source_id` (przeniesione z v3) |
| `chart` | Wykres liniowy, słupkowy lub porównanie wartości | Dane JSON (`series`, `labels`, `highlight`) |
| `map_route` | Mapa z wektorowym konturem z lokalnego TopoJSON + trasa | Współrzędne `[lon, lat]` i etykiety |
| `timeline_bar` | Oś czasu z zaznaczaniem epok/dat | Lista `{ date, label }` |
| `tally` | Licznik ikonowy (np. 34 sztuki, podświetlenie 6) | `total`, `lit`, `icon` (z zestawu bazowego SVG) |
| `chain` | Schemat przyczynowo-skutkowy (`A → B → C`) | Lista węzłów |
| `label` | Samodzielny nagłówek / rok / znak zapytania | Tekst + skala (`sm`, `md`, `lg`) |

### 5.3. Nowości w akcjach i dźwięku

* **`mark` na `footage`:** opcjonalna flaga `"freeze_frame": true` (domyślnie `true` dla wideo) zatrzymuje klip na czas rysowania kółka/strzałki + `300 ms` holda, po czym wznawia odtwarzanie.
* **Subtelny ruch kamery (`drift`):** na poziomie beatu pole `"camera_drift": "subtle" | "none"` (domyślnie `subtle` = 1.5% powolnego przesunięcia/skalowania; automatycznie wyłączane podczas `still`).
* **Foley w `worlds/<world>.json`:** świat definiuje mapę cichych efektów organicznych (w katalogu `sfx/worlds/<world>/`), np.:

```json
"foley": {
  "enter_print": ["paper_slide_1.wav", "paper_slide_2.wav"],
  "draw": ["pencil_stroke_1.wav"],
  "stamp": ["ink_stamp.wav"],
  "count": ["soft_tick.wav"],
  "gain_db": -16
}
```

Ciche foley **nie zużywają** limitu głośnych akcentów (`max_accents_per_min`).

## 6. Nowe bramki kompilatora i cache inkrementalny

1. **Walidator kolizji AABB (`studio/layout.py`):** Po wyliczeniu pozycji i rozmiarów (z uwzględnieniem ramki, obrotu i podpisu) kompilator symuluje każdy punkt zmian w rozdziale. Jeśli dwa aktywne elementy bez `allow_overlap: true` przecinają się (margines bezpieczeństwa `16 px`), build kończy się błędem ze wskazaniem beatu, kolidujących ID i rekomendowanej strefy.
2. **Kontrakt Python ↔ TypeScript:** `schemas/timeline.v5.schema.json` jest jedynym źródłem prawdy. Test w `pytest` waliduje wynik `compile_timeline` przeciw schematowi, a skrypt `npm run gen:types` generuje `remotion/src/stage/types.ts` (usuwa ręczną synchronizację i brakujące pola jak `why` czy `sound`).
3. **Cache per rozdział (`input_hash`):** `build_video.py` liczy SHA256 z `script.json`, `storyboard.json`, `world.json`, pliku audio oraz hasha źródeł `remotion/src/stage/`. Jeśli `chapters/<id>/output/chapter.mp4` ma zgodny hash, rozdział jest pomijany przy renderze.
4. **Sklejanie w `ffmpeg` (`studio/assemble.py`):** Łączy wyrenderowane `chapter.mp4` z zadeklarowanymi przejściami (`transition_in`), prowadzi ciągłą ścieżkę muzyczną z crossfadem przy zmianie `music` między rozdziałami, normalizuje całość do `-14 LUFS`, generuje `subtitles.srt` (z globalnym przesunięciem czasów rozdziałów) oraz `chapters_yt.txt`.
5. **Selektywne QA:** `build_video.py`, `animatic.py` i `watch.py` dostają flagę `--chapter <id>` (domyślnie wszystkie zmienione).

## 7. Plan wdrożenia dla Claude Code (kolejność PR-ów)

| Etap | Zakres prac | Kryterium odbioru (`Done`) |
| --- | --- | --- |
| **Etap 1: Sprzątanie i bugfixy pilota** | Usunąć tryb v2/v3 (`timeline.py`, `Episode.tsx`, stare `scenes/`), przenieść `QuoteCard` i `Chart` do `stage/`, naprawić sklejone spacje w `Captions`, dodać `white-space: nowrap` w `short_credit`, wyłączyć domyślne `CC BY-SA` w `config.py`, posprzątać `.env.example` i stare pliki `docs/`. | `pytest` zielony, `tsc --noEmit` zielony, ponowny render `episodes/axolotl` bez błędów spacji i łamania licencji. |
| **Etap 2: Kontrakt v5, strefy i AABB** | Stworzyć `schemas/timeline.v5.schema.json`, generator typów TS, `studio/layout.py` (obsługa `16:9` i `9:16`, strefy, AABB) oraz `freeze_frame` dla `footage` i `camera_drift` w `Stage.tsx`. | Testy jednostkowe wykrywają celową kolizję AABB; ten sam storyboard kompiluje się poprawnie pod `16:9` i `9:16`. |
| **Etap 3: Profile domenowe i wtyczki źródeł** | Wydzielić `domains/science.json`, `history.json`, `essay.json`; przerobić `script.py` i `verify.py` na czytanie reguł z domeny zamiast stałych z `config.py`. | Odcinek z domeną `history` przechodzi `validate` bez Europe PMC; `science` zachowuje dotychczasowe rygory. |
| **Etap 4: Warstwa rozdziałów i `assemble.py`** | Wprowadzić `episode.json`, strukturę `chapters/<id>/`, `input_hash` per rozdział, sklejanie w `ffmpeg`, generator `subtitles.srt` i `chapters_yt.txt`, flagę `--chapter` w `build_video.py`, `animatic.py` i `watch.py`. | Zmiana jednego zdania w `ch02` re-renderuje wyłącznie `ch02` i składa nowy `final.mp4` w kilka sekund. |
| **Etap 5: Uniwersalne prymitywy i Foley** | Dodać do `Stage.tsx` komponenty `map_route` (lokalny plik TopoJSON świata), `timeline_bar`, `quote_card`, `chart`; podpiąć `foley` z `worlds/*.json` do `mix.py`; zmigrować `episodes/axolotl` do formatu v5 jako test regresji + zrobić 2-rozdziałowy pilot 16:9 w domenie `history` lub `essay`. | Pełny render 16:9 (≥2 min, 2 rozdziały, zmiana muzyki, zewnętrzne `.srt`, zero ostrzeżeń `watch.py`). |
