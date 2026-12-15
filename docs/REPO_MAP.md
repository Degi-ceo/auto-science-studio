# Mapa repozytorium auto-science-studio (stan 2026-12-15, gałąź `claude/v2-plan`, PR #1)

Dokument dla recenzenta (człowieka lub agenta). Opisuje każdy plik w repo, co robi i jak działa,
oraz przepływ danych między nimi. Źródłem prawdy o celach i decyzjach jest `PLAN.md`
(sekcja 4: kontrakty, 9: stan, 10: dziennik decyzji, 13: plan bieżący). Na końcu: lista miejsc,
które warto sprawdzić w pierwszej kolejności.

## 1. Co to jest

Potok, który z pliku `script.json` (narracja + twierdzenia z dosłownymi cytatami ze źródeł) i nagrania
głosu robi pionowy film popularnonaukowy (YouTube Shorts, angielski, 1080×1920, 30 fps, ok. 45–65 s).

- Python (`studio/`, `build_video.py`): walidacja, sprawdzanie cytatów, pobieranie materiałów z licencjami,
  wyrównanie słów do nagrania (Whisper), kompilacja planu obrazu do `timeline.json`, miks dźwięku.
- Remotion 4.0.549 (React, `remotion/`): czyta tylko `timeline.json` i renderuje obraz (bez dźwięku).
- ffmpeg: miks dźwięku po renderze, pomiar głośności, kontrola gotowego filmu.

Twarde zasady, które kod egzekwuje (błąd = kod wyjścia ≠ 0, nigdy cichy zamiennik):
każde twierdzenie ma źródło i cytat; każdy obraz ma licencję i autora (dozwolone: PD/CC0, CC BY, CC BY-SA);
brak assetu zatrzymuje build; obraz i napisy są przypięte do słów nagrania, nie do sekund;
żadnego generowanego wideo/obrazu do treści faktograficznej.

## 2. Dwa tryby budowania (ważne dla recenzji)

| | Tryb „skrypt” (starszy, timeline v2/v3) | Tryb „storyboard” (bieżący, timeline v4) |
|---|---|---|
| Kiedy | brak `episodes/<slug>/storyboard.json` | jest `storyboard.json` |
| Plan obrazu | pola `visual` / `shots` w każdym bloku `script.json` | osobny `storyboard.json`: świat, obsada, beaty, akcje |
| Kompilator | `studio/timeline.py` | `studio/storyboard.py` |
| Kompozycja Remotion | `Episode` (`remotion/src/Episode.tsx` + `components/`, `scenes/`) | `Stage` (`remotion/src/stage/`) |
| Wygląd | pełnoekranowe ujęcia cięte co blok | jeden ciągły „stół przyrodnika”, kamera jeździ po nim |

Pilot `episodes/axolotl` używa trybu storyboard. Tryb skryptu zostaje, bo `script.json` nadal niesie narrację,
twierdzenia i źródła (w trybie storyboard jego pola `visual` są pomijane).

## 3. Przepływ `build_video.py`

```
python build_video.py --episode <slug> [--draft] [--offline] [--stage validate|assets|align|timeline|render]
                      [--stills 0,3.5] [--animatic]
```

1. **validate**: `script.load_script` (JSON Schema + reguły), `lint.lint_script` (styl narracji),
   `verify.verify_script` (czy cytaty są w tekstach prac) → `review.md`. Bez `--draft` wymaga
   `meta.reviewed: true` (ustawia tylko człowiek) i braku problemów. Jeśli jest storyboard: `storyboard.load_storyboard`
   (schemat + reguły bez czasu).
2. **assets**: `assets.fetch_cast` (storyboard) albo `assets.fetch_all` (skrypt) → `assets/`, `credits.json`,
   `output/description.txt`.
3. **align**: `audio.normalize_voice` (−14 LUFS, 48 kHz) → `align.align` (Whisper `small`, wynik w cache
   `audio/voice_transcript.json` kluczowanym sha256 nagrania + model + język) → czas każdego słowa skryptu.
   Bez nagrania w `--draft`: czasy szacowane (165 słów/min), film niemy.
4. **timeline**: `storyboard.compile_timeline` + `prepare_audio` + `shotplan.write` (→ `output/shot_plan.md`)
   albo `timeline.build`; zapis `timeline.json` i `output/props.json`.
5. **render**: `npx remotion render … Stage|Episode` z `--muted`, potem `mix.mix` łączy obraz z dźwiękiem
   → `output/final_short[_draft].mp4`. `--stills` renderuje pojedyncze klatki, `--animatic` klatkę na koniec
   każdego beatu (4 równolegle) i składa plansze `output/animatic_N.png`.

Po renderze (ręcznie): `python -m studio.watch <mp4> [--continuous]` i przegląd skillem `review-video`.

## 4. Pliki w katalogu głównym

| Plik | Co to jest |
|---|---|
| `PLAN.md` | Główny dokument projektu (≈950 linii): cel, kontrakty danych (§4), hosty sieci (§5), kamienie milowe (§6), stan (§9), dziennik decyzji i odstępstw (§10), plan v3 (§12) i v4 (§13). Każda zmiana kontraktu wymaga wpisu w §10. |
| `CLAUDE.md` | Instrukcje dla Claude Code: kolejność pracy, testy przed commitem, `u2net` do wycinania tła, brak cichych fallbacków, Context7 przed kodem Remotion, przegląd klatek po zmianie wizualnej, zakaz wydawania kredytów bez zgody, odpowiedzi po polsku. |
| `AGENTS.md` | Te same twarde reguły dla innych agentów (np. Gemini/Antigravity `agy`). |
| `README.md` | Krótki opis po polsku i odsyłacze do PLAN i design_spec. |
| `build_video.py` | Jedyny punkt wejścia potoku (opis w §3). Funkcje: `fail` (wypisuje listę błędów i kończy z kodem 1), `warn`, `remotion` (woła `npx remotion` z przeglądarką z `config.BROWSER`), `main`. |
| `requirements.txt` / `requirements.lock` | Zależności Pythona: requests, pillow, rembg+onnxruntime (wycinanie tła), faster-whisper, jsonschema, numpy, pytest. Lock z przypiętymi wersjami. |
| `.env.example` | **Nieaktualny** (mówi o Pexels i `WHISPER_MODEL=base`; Pexels nie jest używany, domyślny model to `small`). |
| `.gitignore` | Ignoruje `.venv`, `node_modules`, `episodes/*/assets|audio|output`, `remotion/public`. |
| `scripts/fetch_skills.sh` | Pobiera oficjalne skille Remotion do `.claude/skills/` (nie są commitowane). |

## 5. `studio/` – Python

### Konfiguracja i wspólne
- **`config.py`**: ścieżki (`ROOT_DIR`, `EPISODES_DIR`, `SFX_DIR`, schemat skryptu), `FPS=30`, format `short`
  1080×1920, limity skryptu (110–230 słów, 5–12 bloków, `MAX_SFX=3`, `MAX_PUNCH=1`, strefa i długość pieczątki,
  `MAX_SHOT_MS=3500` dla trybu skryptu), parametry wyrównania (`WHISPER_MODEL`, min. pokrycie 0,85, `EST_WPM=165`),
  User-Agent, przeglądarka do renderu (`STUDIO_BROWSER`, domyślnie `/opt/pw-browsers/chromium_headless_shell`),
  polityka licencji `license_rank` (0 = PD/CC0, 1 = CC BY, 2 = CC BY-SA, reszta odrzucona), `episode_dir`.

### Skrypt i jego kontrola
- **`script.py`**: wczytuje `script.json`, sprawdza `schemas/script.schema.json` i reguły spoza schematu
  (`check_script` zwraca błędy i ostrzeżenia, wszystkie naraz). Sprawdza m.in.: liczby słów/bloków, czy każda
  liczba w narracji ma twierdzenie, czy źródła istnieją, poprawność `visual`/`shots` (typ, kotwice słów, `crop`,
  segmenty wideo, parametry scen wg `schemas/scenes/*.json` i listy scen z `remotion/src/scenes/index.ts`),
  plan ujęcia (`_check_plan`: każde ujęcie ma zadanie, powód cięcia, ruch tylko z znaczeniem). `block_shots` zwraca
  ujęcia bloku jako (kotwica, visual). `load_script` rzuca `ScriptError` z listą.
- **`lint.py`**: lint głosu narracji wg `prompts/voice_profile.md`: frazy typowe dla modeli, brak pytania /
  „you” / pierwszej osoby, nienazwane autorytety, narracja skopiowana z cytatu (`echoes`, n-gramy).
- **`verify.py`**: dla każdego twierdzenia pobiera pełny tekst pracy (Europe PMC) albo abstrakt (po DOI) i sprawdza,
  czy cytat w nim jest (`quote_status`, porównanie po „zgnieceniu” białych znaków i interpunkcji); liczby
  bez pokrycia (`unsupported_numbers`); zapisuje `review.md`, zachowując werdykty wpisane wcześniej przez człowieka
  (`previous_verdicts`). `--offline` pomija sieć (status UNVERIFIED).

### Źródła (`studio/sources/`)
- **`http.py`**: jedna sesja HTTP: odstęp między zapytaniami, 2 ponowienia przy timeoucie, `Retry-After`
  jako liczba lub data HTTP, `get_json` zamienia nie-JSON w `FetchError`.
- **`wikimedia.py`**: Commons: `lookup(title)` (plik po dokładnym tytule, z licencją i autorem z metadanych,
  czyszczenie HTML i duplikatów autora), `check_usable` (licencja wg config, min. szerokość), `search` (dla
  `find_assets`), `download`.
- **`europepmc.py`**: metadane artykułu, pełny tekst JATS → tekst (`xml_to_text`), lista rycin i nagrań
  z archiwum plików pracy (ZIP), pobranie ryciny.

### Materiały
- **`assets.py`**: pobiera materiał każdego ujęcia/elementu obsady i zapisuje `AssetRecord` (typ, cel, ścieżka,
  wymiary, autor, licencja, linia podpisu). Obsługuje: zdjęcie z Commons (`_fetch_commons`, opcjonalny `crop`),
  wycinankę (`make_cutout`: `rembg` z modelem `u2net`, zostawia największy kształt), rycinę z pracy (`_fetch_figure`),
  nagranie z pracy (`_fetch_paper_video` → `transcode_video` do niemego H.264 30 fps, kontrola segmentów),
  plik ręczny z `manual/` (wymaga autora i licencji). `fetch_visual` z cache, `fetch_cast` dla storyboardu
  (pliki `assets/cast_<id>.*`), `fetch_all` dla skryptu (`bNN`, `bNNsM`), `remove_stale` usuwa nieużywane `b*`.
- **`find_assets.py`**: CLI dla autora skryptu: kandydaci z Commons z licencjami, ryciny pracy po PMCID.
- **`credits.py`**: `credits.json` (autor/licencja każdego pliku) i tekst opisu filmu ze źródłami.

### Dźwięk
- **`audio.py`**: znalezienie nagrania głosu w katalogu odcinka, dwuprzebiegowe `loudnorm` do −14 LUFS
  (głos i muzyka na tym samym poziomie, żeby wzmocnienia w miksie znaczyły „dB pod głosem”), długość pliku,
  `synth_sfx` (jednorazowo wygenerowane efekty, pliki są w repo).
- **`sfx/hit.wav`, `pop.wav`, `whoosh.wav`**: efekty dźwiękowe (syntezowane w kodzie, nie z zewnętrznej biblioteki).
- **`mix.py`**: po renderze buduje dźwięk z `timeline.json`: głos, muzyka przyciszana pod mową (`audio.speech`)
  i dodatkowo opadająca w `still` (`drop_gain`, wyrażenie ffmpeg `volume`, głębokość 0,75, rampa 0,35 s),
  efekty w czasach z `sfx`; potem normalizacja do celu i złożenie z niemym obrazem bez ponownego kodowania obrazu.
  Zwraca zmierzone LUFS i true peak.

### Czas
- **`align.py`**: `script_words` (słowa narracji do wyświetlania, interpunkcja dołączona do słowa), `transcribe`
  (faster-whisper, znaczniki słów), `transcript_cached`, `align_words` (dopasowanie słów skryptu do słów transkrypcji,
  zwraca pokrycie; poniżej 0,85 = `AlignError`), `estimate_words` (czasy bez nagrania), `norm`, `worst_gaps`.
- **`timeline.py`** (tryb skryptu): czasy bloków i ujęć z kotwic, segmenty wideo dopasowane prędkością
  (min. 0,4×), strony napisów (`caption_pages`: 1–3 słowa, ≤18 znaków; używane też przez storyboard),
  `speech_spans` (odcinki ciągłej mowy, do przyciszania muzyki), `_on_a_stamp` (napis powtarzający pieczątkę jest
  pomijany), `build` → timeline v2/v3.

### Storyboard (tryb bieżący)
- **`storyboard.py`**: kontrakt `storyboard.json` → timeline v4. Elementy:
  - `VOCAB`: zamknięty słownik akcji, każda z jednym znaczeniem, dozwolonymi rodzajami elementów, domyślnym czasem,
    prawem do dźwięku i wymaganymi polami: `enter`, `exit`, `move`, `state`, `draw`, `stamp`, `mark`, `label`,
    `count`, `push`, `pull`, `punch`, `still`. `JOBS` (zadania obrazu), `CUT_REASONS` (powody cięcia),
    `FIGURES` (figury rysowane w kodzie: axolotl ze stanami gilled/small_gills/land/cut, tadpole, eggs, tank, drop;
    lista musi się zgadzać z `remotion/src/stage/figures.tsx`).
  - `check(sb, script)`: reguły bez czasu: schemat, świat istnieje, każdy rodzaj ma wymagane pola, prawdziwy materiał
    ma podpis, źródło `manual` ma autora i licencję, najwyżej jeden bohater, bohater się nie przesuwa, obrót w limicie
    świata, kotwice istnieją w narracji danego bloku, pierwszy beat nie jest `mood` i nie ma cięcia, akcja na elemencie
    właściwego rodzaju, **każda akcja ma `why`**, teksty ≤4 słowa bez kropki, pieczątka ≤12 znaków, ≤1 punch,
    ≤5 efektów dźwiękowych i tylko na akcjach z prawem do dźwięku, `mood` ≤1 na 6 beatów.
  - `find_anchor`: kotwica `"blok:słowa[#n]"` → indeks słowa (n-te wystąpienie, ostatnie słowo dopasowane prefiksem).
  - `compile_timeline(...)`: reguły z czasem: początek beatu z kotwicy, akcja w oknie swojego beatu i kończy się
    w nim (+150 ms), **jedna zmiana naraz** („głośna” akcja na innej rzeczy nie może zacząć się, gdy poprzednia
    jeszcze się rusza, min. 400 ms; ciche: exit, label, count, paski źródeł, podmiany 0 ms przy cięciu),
    nic w trakcie `still`, element musi być na stole, cięcie kadruje widoczny element, ≤2 teksty naraz poza napisami,
    ≤4 s bez żadnej zmiany na ekranie, każdy element obsady musi wejść. Liczy kamerę (`_camera`: kadr `whole`/`width`
    stawia środek elementu na y=700 px nad napisami; `cover` wypełnia kadr wnętrzem odbitki z zapasem na przechył;
    push nigdy nie oddala, punch to szarpnięcie ×zoom od bieżącego kadru), zmiany planu (`sets`), klipy nagrań
    (pierwszy od wejścia, kolejne na kotwicach), efekty, opadanie muzyki, napisy (bez dublowania pieczątek).
  - `short_credit`: podpis pod odbitką (licencja; autor tylko gdy licencja go wymaga; przy pracach sama licencja).
  - `prepare_audio`: kopiuje użyte efekty i normalizuje `manual/music.mp3` odcinka.
- **`shotplan.py`**: z gotowego timeline v4 pisze `output/shot_plan.md`: na każdy beat słowa lektora, pytanie widza,
  zadanie obrazu, cięcie z powodem i planem, tabela zmian (sekunda, słowo, zmiana, na czym, znaczenie ze słownika,
  `why`, czas trwania, dźwięk), fragmenty nagrań, co jest na ekranie na końcu beatu.
- **`animatic.py`**: plansze 4×2 (`output/animatic_N.png`): klatka 350 ms przed końcem beatu + opis (czas, słowa,
  pytanie, zadanie, powód cięcia, każda akcja ze znaczeniem). Czcionki DejaVu.

### Kontrola gotowego filmu
- **`watch.py`**: `python -m studio.watch <mp4> [--fps 2] [--continuous]`: arkusze klatek z czasami
  (`watch/sheet_NN.jpg`), wykrywanie cięć i długości ujęć, zamrożone fragmenty (≥2,5 s = błąd), czarne i ciche
  odcinki, krzywa głośności, LUFS zintegrowane i true peak (EBU R128), `report.md`. Kod 1 przy niespełnionej bramce.
  `--continuous` wyłącza bramkę „cięcie co ≤6 s” dla filmów ze storyboardu (ciągły stół zamiast cięć).

## 6. `schemas/`
- **`script.schema.json`**: kontrakt `script.json` (PLAN §4.1): `meta` (slug, tytuł, format, `reviewed`), `sources`
  (DOI/PMCID/licencja), `blocks` (id, `narration`, `claims` z `quote` i `source`, `visual` lub `shots`, kotwice,
  `cue`, adnotacje, `scene` z `params`).
- **`storyboard.schema.json`**: kontrakt `storyboard.json` (PLAN §4.4): `version`, `world`, `opening`, `cast`
  (rodzaje print/footage/drawing/tally/route/chain/label, `home {x,y,w}`, `source`, `segments`, `caption`, `hero`…),
  `beats` (`at`, `question`, `job`, `cut {why, set, camera}`, `actions`). Wymóg `why` w akcjach jest sprawdzany
  w Pythonie (lepszy komunikat), schemat go opisuje.
- **`world.schema.json`**: plik świata (plany, kolory, odbitka, etykiety, pasek źródła).
- **`scenes/dot_count.json`, `scenes/kinetic_headline.json`**: parametry scen rysowanych trybu skryptu.

## 7. `worlds/`
- **`naturalist_table.json`**: jedyny świat: jasny stół papieru (`light`) i ciemny plan „dziś” (`dark`), akcent
  `#D9901A`, pieczątka `#B8321E`, styl odbitki (ramka 14 px, cień, przechył ≤3°), etykiety szeryfowe 46 px wersalikami,
  pasek źródła 26 px, światło z lewej. Nowy kanał/wygląd = nowy plik bez zmian w kodzie (cel etapu 7).

## 8. `remotion/` – render

- **`package.json`**: wszystkie pakiety `remotion` i `@remotion/*` w wersji 4.0.549 (przypięte); fonty Fontsource.
  `remotion.config.ts`: klatki JPEG, nadpisywanie wyjścia.
- **`src/index.ts`**, **`src/Root.tsx`**: rejestracja kompozycji `Episode` (timeline v2/v3) i `Stage` (v4);
  długość z `timeline.duration_ms`, propsy z `output/props.json`.
- **`src/fonts.ts`**: ładuje kroje i wstrzymuje render, aż wszystkie są gotowe (bez zastępczych fontów).
- **`src/theme.ts`**, **`src/types.ts`**: stałe wyglądu i typy timeline v2/v3 (tryb skryptu).

### `src/stage/` (tryb storyboard)
- **`types.ts`**: typy timeline v4 (lustro wyjścia `storyboard.py`; zmieniać razem).
- **`state.ts`**: stan w danej chwili z listy zdarzeń: `cameraAt` (interpolacja klatek kluczowych kamery, skala
  w logarytmie, cięcie = skok), `beatAt`, `elementAt` (składa enter/exit/move/label/stamp/mark/count/state/draw:
  widoczność, miejsce, etykieta, postęp rysowania itd.), wspólna krzywa ruchu `Easing.inOut(cubic)` / `out(cubic)`.
- **`Stage.tsx`**: jedna ciągła scena: powierzchnia stołu z planu świata, transformacja kamery, element każdego
  rodzaju (odbitka z ramką, cieniem i przechyłem; nagranie przez `OffthreadVideo` z zamrożeniem ostatniej klatki;
  licznik; trasa; łańcuch; figura; etykieta), znaki dowodowe (SVG), pieczątka, pisane etykiety, pasek źródła
  i podpis pod elementem (pilnowane w kadrze; małe elementy mają podpis obok), ziarno, napisy, znak „DRAFT · beat”.
- **`figures.tsx`**: figury rysowane w kodzie w manierze ryciny: aksolotl z boku (stany, skrzela, animacja cięcia),
  kijanka, jaja, akwarium, kropla.

### `src/Episode.tsx`, `src/components/`, `src/scenes/` (tryb skryptu)
- `Episode.tsx`: sekwencje ujęć z timeline v3, przejścia, muzyka/efekty (wzmocnienia pod głosem), światło na cięciach.
- `components/`: `Photo` (pełny kadr wokół `focus` z adnotacjami), `Video`, `PaperFigure` (rycina jako dokument),
  `QuoteCard` (cytat jak strona pracy z zakreślaczem), `Cutout`, `Chart`, `Annotation` (odręczne kółka/strzałki),
  `Captions` (1–3 słowa, sprężyna, aktywne słowo w akcencie; używane też przez Stage), `Stamp`, `Headline`, `TitleCard`,
  `CreditLine`, `Grain`, `LightLeak`, `Background`.
- `scenes/`: sceny rysowane z parametrami (`index.ts` = rejestr czytany przez `script.py`): `KineticHeadline`,
  `DotCount`, `GillCut` (eksperyment Duméril z góry), `LineageMemory` (komórki w kikucie); `parts/Axolotl.tsx`
  (aksolotl z góry), `parts/plate.tsx` (wspólny styl ryciny).

## 9. `episodes/axolotl/` (pilot)
| Plik | Rola |
|---|---|
| `script.json` | 8 bloków narracji (157 słów) o Paryżu 1865: aksolotle uznane za larwy rozmnożyły się; twierdzenia z cytatami i źródłami. |
| `storyboard.json` | 16 beatów, 18 elementów obsady, 74 akcje, każda z `why`; świat `naturalist_table`. |
| `timeline.json` | Wynik kompilacji (v4), commitowany jako podgląd tego, co dostaje Remotion. |
| `review.md` | Tabela twierdzeń: narracja, cytat, źródło, status cytatu, werdykt człowieka. |
| `credits.json` | Autor i licencja każdego pliku. |
| `fact_sheet.md` | **Nieaktualny względem skryptu**: opisuje przeszczep głowy z 1968 i inne fakty, nie historię Paryża 1865. |
| `manual/music.mp3` | Muzyka (ElevenLabs Music, za zgodą użytkownika). |
| `assets/`, `audio/`, `output/` | Nie w repo (`.gitignore`): pobrane materiały, głos i cache transkrypcji, render, plan scen, animatyk. |

## 10. Pozostałe katalogi
- **`prompts/`**: `research.md` (fact sheet ze źródeł), `script_generator.md` (fact sheet → `script.json`),
  `voice_profile.md` (10 reguł głosu kanału), `review_claims.md` (werdykty w `review.md`),
  `owner_notes_template.md` (notatki właściciela kanału).
- **`docs/`**: `design_spec.md` (specyfikacja wyglądu trybu skryptu; akcent `#F59E0B` różni się od świata storyboardu),
  `format_notes.md` (notatki o formacie obcego kanału, tylko referencja), `axolotl_gemini_voiceover.txt` (stary
  tekst innej wersji pilota), `fact_sheets/` (dwa fact sheety przyszłych tematów), ten plik.
- **`.claude/agents/gemini.md`**: subagent wołający `agy -p` na komputerze użytkownika (Remote Control).
- **`.claude/skills/review-video/SKILL.md`**: procedura przeglądu wyrenderowanego filmu (arkusze klatek, liczby,
  lista „AI slop”). **`gemini-review/SKILL.md`**: przegląd przez Gemini (obraz + dźwięk).
- **`tests/`** (114 testów, `.venv/bin/python -m pytest -q`): `test_storyboard.py` (17: reguły, kompilacja,
  kamera, still, miks, plan scen, `why`, nakładanie zmian), `test_script.py` (30), `test_align.py` (12, w tym cache),
  `test_verify.py` (8), `test_sources.py` (7), `test_http.py` (6), `test_timeline.py` (6), `test_watch.py` (3),
  pojedyncze: wycinanka, `remove_stale`, autor z Commons. `fixtures/`: próbki odpowiedzi API i skryptu.
  TypeScript: `cd remotion && npx tsc --noEmit`.

## 11. Co warto sprawdzić w pierwszej kolejności (znane słabe miejsca)

1. **Dwa równoległe tryby** (skrypt v3 i storyboard v4): dużo kodu trybu skryptu (`timeline.py`, `Episode.tsx`,
   `components/`, `scenes/`) nie jest używany przez pilota. Pytanie: co usunąć, co współdzielić.
2. **Rejestr figur zduplikowany** w `storyboard.py` (`FIGURES`) i `stage/figures.tsx`; nic nie pilnuje zgodności
   (plan: `worlds/figures.json` + test, etap 2 w PLAN §13).
3. **Limity zduplikowane i niespójne**: `config.MAX_SFX=3` (tryb skryptu) vs `storyboard.MAX_SOUNDS=5`; akcent
   w `design_spec.md`/`theme.ts` vs świat.
4. **Typy timeline v4** ręcznie zsynchronizowane między `storyboard.py` i `stage/types.ts` (np. pola `why`, `sound`
   w zdarzeniach nie są w typach TS); brak testu kontraktu.
5. **Reguła „jedna zmiana naraz”** (`compile_timeline`): definicja „głośnej” akcji i progi (400 ms, ciche paski źródeł)
   to decyzja projektowa; sprawdzić, czy nie przepuszcza nałożeń przez akcje z `dur: 0` poza cięciem.
6. **Pliki nieaktualne**: `.env.example`, `episodes/axolotl/fact_sheet.md`, `docs/axolotl_gemini_voiceover.txt`.
7. **Render**: `build_video.py` wymusza `--browser-executable` (środowisko bez sieci do pobrania przeglądarki
   Remotion), co odbiega od zaleceń skilla `remotion-render`.
8. **Weryfikacja cytatów** dopasowuje tekst po normalizacji; cytaty z prac bez otwartego pełnego tekstu zostają
   UNVERIFIED i wymagają człowieka (bramka nie-draft to wymusza przez `meta.reviewed`).
9. **Licencje**: CC BY-SA dopuszczone; decyzja o użyciu w filmach z monetyzacją jest otwarta (PLAN §13, etap 0).
