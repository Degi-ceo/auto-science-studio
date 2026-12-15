# Mapa repozytorium auto-science-studio (stan 2026-12-15 po etapie 4 planu v5, gałąź `claude/v2-plan`, PR #1)

Dokument dla recenzenta (człowieka lub agenta). Opisuje każdy plik w repo, co robi i jak działa,
oraz przepływ danych między nimi. Źródłem prawdy o celach i decyzjach jest `PLAN.md`
(sekcja 4: kontrakty, 9: stan, 10: dziennik decyzji, 13: plan bieżący). Na końcu: lista miejsc,
które warto sprawdzić w pierwszej kolejności.

## 1. Co to jest

Potok, który z odcinka (`episode.json` + rozdziały: narracja, twierdzenia z dosłownymi cytatami ze źródeł,
storyboard i nagranie głosu każdego rozdziału) robi pionowy film popularnonaukowy (YouTube Shorts, angielski, 1080×1920, 30 fps, ok. 45–65 s).

- Python (`studio/`, `build_video.py`): walidacja, sprawdzanie cytatów, pobieranie materiałów z licencjami,
  wyrównanie słów do nagrania (Whisper), kompilacja planu obrazu do `timeline.json`, miks dźwięku.
- Remotion 4.0.549 (React, `remotion/`): czyta tylko `timeline.json` i renderuje obraz (bez dźwięku).
- ffmpeg: miks dźwięku po renderze, pomiar głośności, kontrola gotowego filmu.

Twarde zasady, które kod egzekwuje (błąd = kod wyjścia ≠ 0, nigdy cichy zamiennik):
każde twierdzenie ma źródło i cytat; każdy obraz ma licencję i autora (dozwolone: PD/CC0, CC BY; CC BY-SA tylko z jawnym `meta.allow_share_alike` w odcinku);
brak assetu zatrzymuje build; obraz i napisy są przypięte do słów nagrania, nie do sekund;
żadnego generowanego wideo/obrazu do treści faktograficznej.

## 2. Jeden tryb budowania

Od etapu 1 planu v5 (`PLAN_v5.md`) jest jeden tryb: storyboard → timeline v4 → kompozycja `Stage`.
Stary tryb „skrypt” (pola `visual`/`shots`/`cues` w `script.json`, `studio/timeline.py`, kompozycja `Episode`,
`remotion/src/components/`, `remotion/src/scenes/`, `schemas/scenes/`) został usunięty. `script.json` trzyma tylko
narrację, twierdzenia i źródła; co widać na ekranie, mówi `storyboard.json`. Odcinek bez storyboardu nie buduje się.

## 3. Przepływ `build_video.py`

```
python build_video.py --episode <slug> [--chapter <id> ...] [--draft] [--offline] [--force]
                      [--stage validate|assets|align|timeline|render] [--stills 0,3.5] [--animatic]
```

1. **validate**: `episode.load_episode` (schemat `episode.json`, domena, źródła vs domena, skrypt każdego
   rozdziału, długość całego odcinka) → dla wybranych rozdziałów `lint.lint_blocks` i `verify.verify_script`
   → `chapters/<id>/review.md`; `lint.lint_voice` na całym odcinku. Bez `--draft` wymaga `meta.reviewed: true`
   (ustawia tylko człowiek) i braku problemów. Potem `storyboard.load_storyboard` każdego rozdziału; ten sam
   id obsady w dwóch rozdziałach musi mieć to samo źródło (wspólne `assets/cast_<id>.*`).
2. **assets** (wspólne): `assets.fetch_cast` dla obsady wszystkich rozdziałów (licencje z domeny) → `assets/`,
   `credits.json`, `output/description.txt`.
3. **dla każdego wybranego rozdziału**: `episode.input_hash`; gdy zgadza się z `.hash` obok
   `output/chapter_<kadr>[_draft].mp4`, rozdział jest pomijany. Inaczej: `audio.normalize_voice` →
   `align.align` (Whisper `small`, cache `audio/voice_transcript.json`, potem `snap_to_pauses`) →
   `storyboard.compile_timeline` → `chapters/<id>/timeline.json` (z `input_hash`), `output/shot_plan.md` →
   `npx remotion render … Stage --muted` → `mix.chapter_sound` (głos + efekty: `chapter_….wav` i mp4 z podglądem
   dźwięku). Bez nagrania w `--draft`: czasy szacowane, rozdział niemy.
4. **assemble**: `assemble.assemble` skleja rozdziały (cięcie: `concat` bez kodowania; przenikanie: `xfade`
   i `acrossfade`), kładzie muzykę (`mix.music_graph`: utwór gra przez kolejne rozdziały, przy zmianie przenika
   1 s, spada przy `still`, ścisza się pod głosem), `mix.finish` → -14 LUFS (`audio.target_lufs`)
   → `output/final_<kadr>[_draft].mp4`, `subtitles.srt`, `chapters_yt.txt`, `final_….json` (pomiary).

`--stills` bez `--chapter`: czasy w filmie (rozdział znajdowany po przesunięciach); z `--chapter`: w rozdziale.
`--animatic --chapter <id>`: klatka na koniec każdego beatu i plansze `chapters/<id>/output/animatic_N.png`.
Po renderze: `python -m studio.watch --episode <slug> [--chapter <id>] [--draft]` i przegląd skillem `review-video`.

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
  1080×1920, limity skryptu (110–230 słów, 5–12 bloków, `MAX_PUNCH=1`, długość pieczątki), parametry wyrównania (`WHISPER_MODEL`, min. pokrycie 0,85, `EST_WPM=165`),
  User-Agent, przeglądarka do renderu (`STUDIO_BROWSER`, domyślnie `/opt/pw-browsers/chromium_headless_shell`),
  polityka licencji `license_rank` (0 = PD/CC0, 1 = CC BY, 2 = CC BY-SA, reszta odrzucona), `SHARE_ALIKE_RANK`
  i `ALLOW_SHARE_ALIKE=False` (CC BY-SA odrzucone, chyba że odcinek ustawi `meta.allow_share_alike`), `license_class`
  (klasa licencji jak w profilu domeny), `episode_dir`. Limity długości skryptu są w `domains/`.

### Skrypt i jego kontrola
- **`episode.py`**: `load_episode` (wszystkie kontrole bez sieci naraz, `EpisodeError`), `Episode`/`Chapter`
  (widok rozdziału `{meta, sources, blocks}`, który czytają dalsze kroki), `input_hash`, `code_hash`.
- **`assemble.py`**: `place` (start rozdziału w filmie, przenikanie nakłada), `music_runs`, `film_drops`, `srt`,
  `chapters_yt`, `assemble` (ffmpeg: obraz, dialog, muzyka, głośność).
- **`package.py`**: `python -m studio.package --episode <slug> [--draft]`: z `.json` filmu, `chapters_yt.txt`,
  `description.txt`, `shot_plan.md` rozdziałów i bloku `publish` w `episode.json` pisze `output/upload.md`
  (tytuł, opis, tagi, przypięty komentarz, ustawienia, lista „Not ready”) i `output/editor_notes.md`.
  Limity YouTube (tytuł 100, opis 5000, tagi 500 znaków) zatrzymują pakiet; mniej niż 3 rozdziały, szkic,
  `reviewed: false` i bramka `watch` inna niż pass trafiają do „Not ready”.
- **`domain.py`**: profile domen z `domains/<id>.json` (`schemas/domain.schema.json`): `load_domain` (schemat,
  spójność trybu, istnienie `voice_profile`, lista znanych domen w błędzie), `source_type` (jawne `type` albo
  z `pmcid`/`doi`/`url`, inaczej `manual_citation`), `limits(domain, kadr)`, `licence_policy` (klasy licencji
  domeny + `meta.allow_share_alike` odcinka).
- **`script.py`**: reguły skryptu rozdziału na jego widoku (`check_script`: schemat `chapter_script`, id bloków
  1..n, twierdzenie z istniejącym źródłem odcinka albo `no_claim_reason` (poza `editorial`), cytat wymagany
  w `strict_quote`, cytat `TODO` jako ostrzeżenie w wersji roboczej); `check_sources` (typ źródła akceptowany
  przez domenę, `local_pdf` z `path`); `check_length` (słowa i bloki całego odcinka wobec limitów domeny).
  Reguła „liczba na ekranie musi mieć twierdzenie” jest w `storyboard.check`.
- **`lint.py`**: lint głosu narracji wg `prompts/voice_profile.md`: frazy typowe dla modeli, brak pytania /
  „you” / pierwszej osoby, nienazwane autorytety, narracja skopiowana z cytatu (`echoes`, n-gramy).
- **`verify.py`**: `verify_script(script, domain, offline, ep_dir)`. Tryb `strict_quote` (science): pobiera pełny
  tekst pracy (Europe PMC) albo abstrakt (po DOI) i sprawdza, czy cytat w nim jest (`quote_status`); cytatu brak
  w pełnym tekście → blokada. `source_required` / `editorial`: bez sieci, statusy `SOURCE_NOT_CHECKED` / `NO_QUOTE`
  do sprawdzenia przez człowieka; `local_pdf` musi istnieć w folderze odcinka. Liczby bez pokrycia
  (`unsupported_numbers`), gdy domena tego wymaga. Zapisuje `review.md`, zachowując werdykty człowieka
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
  (pliki `assets/cast_<id>.*`). `check_license` odrzuca licencje spoza polityki, a CC BY-SA bez
  `allow_share_alike` (dotyczy też plików już w cache).
- **`find_assets.py`**: CLI dla autora skryptu: kandydaci z Commons z licencjami, ryciny pracy po PMCID.
- **`credits.py`**: `credits.json` (autor/licencja każdego pliku) i tekst opisu filmu ze źródłami.

### Dźwięk
- **`audio.py`**: znalezienie nagrania głosu w katalogu odcinka, dwuprzebiegowe `loudnorm` do −14 LUFS
  (głos i muzyka na tym samym poziomie, żeby wzmocnienia w miksie znaczyły „dB pod głosem”), długość pliku,
  `synth_sfx` (jednorazowo wygenerowane efekty, pliki są w repo), `synth_foley` (foley stołu: papier, ołówek,
  pieczątka, tyknięcie; szczyt −6 dBFS).
- **`sfx/hit.wav`, `pop.wav`, `whoosh.wav`**: efekty dźwiękowe (syntezowane w kodzie, nie z zewnętrznej biblioteki).
- **`sfx/foley/*.wav`**: foley świata (`paper_slide_1/2`, `pencil_1/2`, `stamp`, `tick`), dobierany przez `foley`
  w `worlds/*.json`; nie liczy się do limitu efektów.
- **`mix.py`**: dźwięk w dwóch krokach. `chapter_graph`/`chapter_sound`: głos rozdziału i efekty w czasach
  z `sfx` (bez muzyki; każdy wpis ma własne `gain_db`, domyślnie −18 dB), przycięte do długości obrazu → `chapter_….wav` i mp4 z podglądem. `music_graph`: dla całego
  filmu muzyka (odcinki utworów z przenikaniem), spadek w `still` (`drop_gain`, głębokość 0,75, rampa 0,35 s),
  przyciszanie pod dialogiem (`sidechaincompress`). `finish`: jedno wzmocnienie do celu LUFS, limiter, złożenie
  z obrazem bez ponownego kodowania; zwraca zmierzone LUFS i true peak.

### Czas
- **`align.py`**: `script_words` (słowa narracji do wyświetlania, interpunkcja dołączona do słowa), `transcribe`
  (faster-whisper, znaczniki słów), `transcript_cached`, `align_words` (dopasowanie słów skryptu do słów transkrypcji,
  zwraca pokrycie; poniżej 0,85 = `AlignError`), `estimate_words` (czasy bez nagrania), `norm`, `worst_gaps`.
- **`captions.py`**: strony napisów (`caption_pages`: 1–3 słowa, ≤18 znaków), `speech_spans` (odcinki ciągłej
  mowy, do przyciszania muzyki), `on_a_stamp` (napis powtarzający pieczątkę jest pomijany), `FILLER`.

### Storyboard (tryb bieżący)
- **`layout.py`** (v5): formaty kadru (`geometry`: 9:16 i 16:9 z bezpieczną strefą z `config.FORMATS`), strefy
  (`ZONES`; siatki i pasek boczny idą za orientacją: na 16:9 obok siebie, na 9:16 jedno pod drugim), `resolve`
  (zone / rel / beside / stare `home` → miejsce w ułamkach kadru, dopasowane do proporcji elementu z paskiem
  źródła i etykietą), bramka AABB `check_overlaps` (w każdej zmianie: ramka, obrót, tekst pod elementem, 16 px
  odstępu; wyjątek `allow_overlap`; błąd z beatem, parą id i wolną strefą do wypróbowania).
- **`gen_types.py`**: `remotion/src/stage/types.ts` generowany ze `schemas/timeline.v5.schema.json`
  (`npm run gen:types`, `--check`).
- **`geo.py`** (etap 5): mapa dla `map_route` z lokalnego TopoJSON (`studio/data/land-50m.json`, Natural Earth
  przez world-atlas 2.0.2, ISC): region dopasowany do proporcji, rzut, kontury lądu (pierścienie cięte na 180°),
  trasa łukami, `place_labels` (strona nazwy każdego przystanku: bez nakładania na inne nazwy, przystanki i trasę,
  wewnątrz mapy ważniejsze niż omijanie trasy).
- **`storyboard.py`**: kontrakt `storyboard.json` → timeline v5 (dla formatu skryptu albo `--format`). Elementy:
  - `VOCAB`: zamknięty słownik akcji, każda z jednym znaczeniem, dozwolonymi rodzajami elementów, domyślnym czasem,
    prawem do dźwięku i wymaganymi polami: `enter`, `exit`, `move`, `state`, `draw`, `stamp`, `mark`, `label`,
    `count`, `push`, `pull`, `punch`, `still`. `JOBS` (zadania obrazu), `CUT_REASONS` (powody cięcia),
    `FIGURES` (figury rysowane w kodzie: axolotl ze stanami gilled/small_gills/land/cut, tadpole, eggs, tank, drop,
    tulip ze stanami plain/broken, bulb;
    lista musi się zgadzać z `remotion/src/stage/figures.tsx`). Rodzaje danych (etap 5): `map_route` (przystanki
    lon/lat), `timeline_bar` (daty rosnąco; bliskie daty rozsuwane, `date_positions`), `quote_card` (cytat musi
    być w cytacie twierdzenia rozdziału), `chart` (bar/line); liczby i lata na ekranie wymagają twierdzenia.
    Foley ze świata (`foley_for`) pod akcjami na stole, nie pod ruchem kamery. Układ może mieć osobne miejsce
    dla orientacji (`layout.portrait` / `layout.landscape`).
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
- **`episode.schema.json`**: `episode.json` (PLAN_v5 4): `meta` (slug, tytuł, kadr, `domain`, język, `reviewed`,
  `allow_share_alike`), `audio` (`target_lufs`, `music_tracks`), `sources` (słownik po id: DOI/PMCID/URL,
  opcjonalne `type` i `path`), `chapters` (`id`, `title`, `music`, `transition_in`).
- **`chapter_script.schema.json`**: `chapters/<id>/script.json`: same `blocks` (id od 1, `narration`, `claims`
  z `source_id` i opcjonalnym `quote`, `no_claim_reason`).
- **`domain.schema.json`**: profil domeny: `verification` (tryb, akceptowane typy źródeł, wymogi cytatu, liczb
  i przeglądu), `licensing`, `visual_policy`, `limits` per kadr, `voice_profile`.
  Bez pól obrazu: plan obrazu jest w `storyboard.json`.
- **`storyboard.schema.json`**: kontrakt `storyboard.json` (PLAN §4.4, PLAN_v5 5.1/5.3): `version`, `world`, `opening`,
  `cast` (rodzaje print/footage/drawing/tally/route/chain/label, `layout {zone|rel|beside, scale, tilt_deg,
  allow_overlap}` albo stare `home {x,y,w}`, `source`, `segments`, `caption`, `hero`…), `camera_drift` w beacie,
  `freeze_frame` przy `mark`,
  `beats` (`at`, `question`, `job`, `cut {why, set, camera}`, `actions`). Wymóg `why` w akcjach jest sprawdzany
  w Pythonie (lepszy komunikat), schemat go opisuje.
- **`world.schema.json`**: plik świata (plany, kolory, odbitka, etykiety, pasek źródła).
- **`timeline.v5.schema.json`**: jedyne źródło prawdy kontraktu Python ↔ Remotion; wynik kompilacji jest
  sprawdzany w pytest, a z niego generowane są typy TS.

## 6a. `domains/`
- **`science.json`** (`strict_quote`, tylko Europe PMC/DOI), **`history.json`** (`source_required`, wszystkie typy
  źródeł, bez sieci), **`essay.json`** (`editorial`, blok może być bez twierdzeń). Wszystkie: PD/CC0/CC BY,
  CC BY-SA tylko na zgodę odcinka, 110–230 słów i 5–12 bloków na `short_9x16`, 300–2500 słów i 6–150 bloków
  na `long_16x9`, przegląd człowieka przed wydaniem.

## 7. `worlds/`
- **`naturalist_table.json`**: jedyny świat: jasny stół papieru (`light`) i ciemny plan „dziś” (`dark`), akcent
  `#D9901A`, pieczątka `#B8321E`, styl odbitki (ramka 14 px, cień, przechył ≤3°), etykiety szeryfowe 46 px wersalikami,
  pasek źródła 26 px, światło z lewej, `foley` (−24 dB; papier pod odbitkami, ołówek pod rysowaniem i etykietami,
  pieczątka, tyknięcie pod liczeniem). Nowy kanał/wygląd = nowy plik bez zmian w kodzie (cel etapu 7).

## 8. `remotion/` – render

- **`package.json`**: wszystkie pakiety `remotion` i `@remotion/*` w wersji 4.0.549 (przypięte); fonty Fontsource.
  `remotion.config.ts`: klatki JPEG, nadpisywanie wyjścia.
- **`src/index.ts`**, **`src/Root.tsx`**: rejestracja jedynej kompozycji `Stage` (timeline v4);
  długość z `timeline.duration_ms`, propsy z `output/props.json`.
- **`src/fonts.ts`**: ładuje kroje i wstrzymuje render, aż wszystkie są gotowe (bez zastępczych fontów).
- **`src/theme.ts`**: stałe wyglądu.

### `src/stage/` (tryb storyboard)
- **`types.ts`**: generowany ze schematu timeline v5 (nie edytować ręcznie).
- **`state.ts`**: stan w danej chwili z listy zdarzeń: `driftAt` (wolny dojazd kamery do 1,5% w beatach `subtle`; `glide`: równy najazd 0,6%/s do +10%; zeruje się po cięciu, wygasa w ruchu kamery, stoi w `still`), `cameraAt` (interpolacja klatek kluczowych kamery, skala
  w logarytmie, cięcie = skok), `beatAt`, `elementAt` (składa enter/exit/move/label/stamp/mark/count/state/draw:
  widoczność, miejsce, etykieta, postęp rysowania itd.), wspólna krzywa ruchu `Easing.inOut(cubic)` / `out(cubic)`.
- **`Stage.tsx`**: rozmiar kadru i bezpieczna strefa z timeline (9:16 lub 16:9), napisy wypalane tylko przy `captions_mode: burned`; jedna ciągła scena: powierzchnia stołu z planu świata, transformacja kamery, element każdego
  rodzaju (odbitka z ramką, cieniem i przechyłem; nagranie przez `OffthreadVideo` z zamrożeniem ostatniej klatki;
  licznik; trasa; łańcuch; figura; etykieta rosnąca do swojego pola; `MapRoute`, `TimelineBar`, `QuoteCard`
  z tekstem dopasowanym do karty, `Chart` słupkowy/liniowy), znaki dowodowe (SVG), pieczątka, pisane etykiety, pasek źródła
  i podpis pod elementem (pilnowane w kadrze; małe elementy mają podpis obok), ziarno, napisy, znak „DRAFT · beat”.
- **`figures.tsx`**: figury rysowane w kodzie w manierze ryciny: aksolotl z boku (stany, skrzela, animacja cięcia),
  kijanka, jaja, akwarium, kropla, tulipan (zwykły → „złamany”: czerwone płomienie wirusa), cebulka tulipana.

### `src/stage/components/`
- `Captions` (1–3 słowa, sprężyna, aktywne słowo w akcencie; spacje jako prawdziwe odstępy z `word-spacing`,
  bo kontur 12 px zjadał odstęp kolumn), `Grain` (ziarno).
- `QuoteCard`, `Chart`: stare komponenty z renderera v3, nieużywane (Stage ma od etapu 5 własne wersje w
  `Stage.tsx`); do usunięcia.

## 9. `episodes/axolotl/` (pilot)
| Plik | Rola |
|---|---|
| `episode.json` | Meta (domena `science`, kadr `short_9x16`), muzyka `main`, 2 źródła, kolejność 2 rozdziałów. |
| `chapters/ch01_paris/` | Bloki 1–4 (Paryż 1865: „larwy” się rozmnożyły), storyboard 8 beatów, `timeline.json`, `review.md`. |
| `chapters/ch02_metamorphosis/` | Bloki 5–8 (przeobrażenie, skrzela, hormon tarczycy), storyboard 8 beatów, `timeline.json`, `review.md`. |
| `credits.json` | Autor i licencja każdego pliku (wspólne dla rozdziałów). |
| `manual/music.mp3` | Muzyka (ElevenLabs Music, za zgodą użytkownika). |
| `assets/`, `audio/`, `output/`, `chapters/*/{voiceover.*,audio,output}` | Nie w repo (`.gitignore`): materiały, głos, cache transkrypcji, rendery rozdziałów i film. |

## 10. Pozostałe katalogi
- **`prompts/`**: `research.md` (fact sheet ze źródeł), `script_generator.md` (fact sheet → `episode.json` + skrypty rozdziałów),
  `voice_profile.md` (10 reguł głosu kanału), `review_claims.md` (werdykty w `review.md`),
  `owner_notes_template.md` (notatki właściciela kanału).
- **`docs/`**: `design_spec.md` (specyfikacja wyglądu trybu skryptu; akcent `#F59E0B` różni się od świata storyboardu),
  `format_notes.md` (notatki o formacie obcego kanału, tylko referencja), `fact_sheets/` (dwa fact sheety przyszłych tematów), ten plik.
- **`.claude/agents/gemini.md`**: subagent wołający `agy -p` na komputerze użytkownika (Remote Control).
- **`.claude/skills/review-video/SKILL.md`**: procedura przeglądu wyrenderowanego filmu (arkusze klatek, liczby,
  lista „AI slop”). **`gemini-review/SKILL.md`**: przegląd przez Gemini (obraz + dźwięk).
- **`tests/`** (202 testy, `.venv/bin/python -m pytest -q`): `test_storyboard.py` (reguły, kompilacja, kamera,
  still, miks, plan scen, `why`, nakładanie zmian, liczby na ekranie z twierdzeniem), `test_script.py`,
  `test_align.py` (dopasowanie słów, cache), `test_captions.py` (strony napisów, mowa, pieczątki, graf miksu),
  `test_license_policy.py` (CC BY-SA tylko na jawną zgodę), `test_domain.py` (profile, history bez Europe PMC, rygory science, klasy licencji), `test_episode.py` (kontrakt odcinka, hash rozdziału, czas filmu, pauzy w wyrównaniu, prawdziwe sklejenie w ffmpeg), `test_verify.py`, `test_sources.py`, `test_http.py`,
  `test_watch.py`, `test_package.py` (pakiet publikacji), `test_data_kinds.py` (mapa, oś czasu, karta cytatu, wykres, rozsuwanie dat, nazwy na mapie),
  `test_layout.py` (strefy w obu formatach, dopasowanie, AABB), `test_timeline_contract.py`
  (wynik kompilacji vs schemat v5, `types.ts` vs generator), pojedyncze: wycinanka, autor z Commons. `fixtures/`: próbki odpowiedzi API i skryptu.
  TypeScript: `cd remotion && npx tsc --noEmit`.

## 11. Co warto sprawdzić w pierwszej kolejności (znane słabe miejsca)

1. ~~Dwa równoległe tryby~~: rozwiązane w etapie 1 v5 (tryb skryptu usunięty, zostaje tylko storyboard → Stage).
2. **Rejestr figur zduplikowany** w `storyboard.py` (`FIGURES`) i `stage/figures.tsx`; nic nie pilnuje zgodności
   (plan: `worlds/figures.json` + test, etap 2 w PLAN §13).
3. **Akcent niespójny** w `design_spec.md`/`theme.ts` vs świat (`MAX_SFX` usunięty w etapie 1).
4. ~~Typy timeline ręcznie synchronizowane~~: od etapu 2 v5 generowane ze schematu, z testem kontraktu.
5. **Reguła „jedna zmiana naraz”** (`compile_timeline`): definicja „głośnej” akcji i progi (400 ms, ciche paski źródeł)
   to decyzja projektowa; sprawdzić, czy nie przepuszcza nałożeń przez akcje z `dur: 0` poza cięciem.
6. ~~Pliki nieaktualne~~: poprawione/usunięte w etapie 1.
7. **Render**: `build_video.py` wymusza `--browser-executable` (środowisko bez sieci do pobrania przeglądarki
   Remotion), co odbiega od zaleceń skilla `remotion-render`.
8. **Weryfikacja cytatów** dopasowuje tekst po normalizacji; cytaty z prac bez otwartego pełnego tekstu zostają
   UNVERIFIED i wymagają człowieka (bramka nie-draft to wymusza przez `meta.reviewed`).
9. **Licencje**: CC BY-SA domyślnie odrzucone; pilot ma jawne `meta.allow_share_alike` dla `cast_photo.jpg`.
