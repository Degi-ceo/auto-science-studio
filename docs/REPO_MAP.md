# auto-science-studio: architektura i mapa repozytorium

Stan na 2026-12-16, gałąź `claude/v2-plan` (draft PR #1), ostatni commit `02ef418`. Plan v5 (`PLAN_v5.md`) jest
zamknięty w całości; trwa plan v4 z `PLAN.md` §13 (etap 3 prawie skończony).

Dokument dla człowieka i dla agenta-recenzenta. Część A opisuje architekturę: warstwy, przepływ danych, kontrakty,
reguły i bramki. Część B to mapa: każdy plik w repo i co robi. Część C: stan odcinków i znane słabe miejsca.
Źródłem prawdy o celach i decyzjach jest `PLAN.md` (§4 kontrakty, §9 stan, §10 dziennik decyzji, §13 plan bieżący).

---

# Część A. Architektura

## A1. Co to jest

Potok, który z odcinka zapisanego jako dane robi gotowy film popularnonaukowy lub historyczny:

- pion 9:16 (YouTube Shorts, 1080×1920, napisy wypalone w obrazie, 45–65 s),
- poziom 16:9 (YouTube, 1920×1080, napisy w osobnym pliku `.srt`, rozdziały, minuty).

Odcinek to: `episode.json` (meta, źródła, muzyka, kolejność rozdziałów) i rozdziały, z których każdy ma narrację
z twierdzeniami (dosłowne cytaty ze źródeł), storyboard (co widać, na którym słowie) i nagranie głosu.

Trzy technologie, każda z jedną rolą:

| Warstwa | Technologia | Rola |
|---|---|---|
| Sterowanie i reguły | Python 3 (`studio/`, `build_video.py`) | walidacja, sprawdzanie cytatów, licencje i pobieranie materiałów, wyrównanie słów do nagrania (Whisper), kompilacja storyboardu do `timeline.json`, dźwięk, sklejanie, kontrola, pakiet publikacji |
| Obraz | Remotion 4.0.549 (React/TypeScript, `remotion/`) | czyta wyłącznie `timeline.json` i renderuje obraz bez dźwięku; nie podejmuje żadnych decyzji montażowych |
| Dźwięk i plik | ffmpeg | miks głosu, efektów i muzyki, głośność −14 LUFS, sklejanie rozdziałów, pomiary w `watch` |

Zasada podziału: **każda decyzja montażowa zapada w Pythonie i trafia do `timeline.json`**. Remotion tylko rysuje
stan w danej klatce. Dzięki temu reguły (czas, kolizje, napisy, kamera) są testowalne w pytest bez renderu.

## A2. Twarde zasady egzekwowane w kodzie

Każde naruszenie to błąd z kodem wyjścia ≠ 0. Nie ma cichych zamienników.

- Każde twierdzenie ma źródło z listy odcinka; w domenie `science` dosłowny cytat sprawdzany w pełnym tekście pracy.
- Każdy obraz i nagranie ma autora i licencję. Dozwolone: PD/CC0, CC BY. CC BY-SA tylko z jawnym
  `meta.allow_share_alike` w odcinku. Licencje niekomercyjne odrzucone.
- Brak materiału, licencji, cytatu albo pliku muzyki zatrzymuje build.
- Obraz, napisy i efekty są przypięte do słów nagrania (kotwice), nie do sekund.
- Liczba lub rok na ekranie musi mieć twierdzenie w skrypcie; cytat na karcie musi być w cytacie twierdzenia.
- Żadnego generowanego wideo ani obrazu do treści faktograficznej. Rysowane figury są schematami w kodzie.
- Wersja nie-robocza wymaga `meta.reviewed: true`, które ustawia tylko człowiek.
- Wycinanie tła tylko modelem `u2net` (licencja); nigdy domyślnym modelem `rembg`.

## A3. Przepływ danych

```
                        ┌──────────────────────────── odcinek (dane, w repo) ───────────────────────────┐
                        │ episode.json  ── meta, sources, audio.music_tracks, chapters[], publish        │
                        │ chapters/<id>/script.json      ── blocks: narration + claims(source_id, quote) │
                        │ chapters/<id>/storyboard.json  ── world, opening, cast[], beats[].actions[]    │
                        │ chapters/<id>/voiceover.mp3    ── nagranie (poza repo)                         │
                        │ manual/  ── muzyka i pliki ręczne z licencją                                   │
                        └──────────────────────────────────────┬─────────────────────────────────────────┘
                                                               │
 build_video.py ────────────────────────────────────────────────▼──────────────────────────────────────────
 1 validate   episode.load_episode ─ domain ─ script.check_* ─ lint ─ verify (cytaty) ─ storyboard.check
                   │                                                               └─► chapters/<id>/review.md
 2 assets     assets.fetch_cast (Commons / Europe PMC / manual, licencje) ─► assets/cast_<id>.*, credits.json
                   │
 3 per rozdział  (pomijany, gdy input_hash się zgadza)
              audio.normalize_voice ─► align (Whisper, cache) ─► słowa z czasami
                   │
              storyboard.compile_timeline  ◄── worlds/<id>.json, layout (strefy, AABB), geo (mapy)
                   │      reguły czasu, kamera, napisy poza bohaterem, foley, spadki muzyki
                   ├─► chapters/<id>/timeline.json   (kontrakt v5, schemat + typy TS)
                   ├─► output/shot_plan.md            (plan ujęć dla człowieka)
                   ▼
              npx remotion render Stage --muted ─► chapter_<kadr>.mp4 (sam obraz)
              mix.chapter_sound (głos + efekty)  ─► chapter_<kadr>.wav
                   │
 4 assemble   assemble.assemble: sklejanie (cięcie / xfade), muzyka przez rozdziały, przyciszanie pod głosem,
              spadek w `still`, −14 LUFS ─► output/final_<kadr>[_draft].mp4, subtitles.srt, chapters_yt.txt
 ──────────────────────────────────────────────────────────────────────────────────────────────────────────
 po buildzie  python -m studio.watch <mp4> --continuous  ─► output/watch/report.md + sheet_NN.jpg (bramka)
              przegląd skillem review-video (człowiek/agent czyta arkusze)
              python -m studio.package --episode <slug>   ─► output/upload.md, output/editor_notes.md
```

## A4. Kontrakty danych

Wszystkie są schematami JSON w `schemas/` i są sprawdzane w kodzie. Zmiana kontraktu wymaga wpisu w `PLAN.md` §10.

| Kontrakt | Kto pisze | Kto czyta | Co niesie |
|---|---|---|---|
| `episode.json` | autor | `episode.py`, `assemble.py`, `package.py` | meta (slug, tytuł, kadr, domena, język, `reviewed`), źródła, ścieżki muzyki, rozdziały (tytuł, muzyka, przejście), `publish` (opis, tagi, elementy AI) |
| `chapters/<id>/script.json` | autor (model) | `script.py`, `verify.py`, `lint.py`, `align.py`, `storyboard.py` | same bloki: narracja i twierdzenia z cytatami |
| `chapters/<id>/storyboard.json` | autor (model) | `storyboard.py` | świat, ujęcie otwierające, obsada (elementy i ich miejsca), beaty z akcjami na kotwicach słów |
| `domains/<id>.json` | projekt | `domain.py` | tryb weryfikacji, akceptowane źródła, licencje, limity długości per kadr, profil głosu |
| `worlds/<id>.json` | projekt | `storyboard.py`, Remotion (przez timeline) | wygląd stołu (plany, kolory, odbitki, etykiety, pasek źródła), foley, **tempo akcji (`motion.dur_ms`)** |
| `timeline.json` (v5) | `storyboard.compile_timeline` | Remotion `Stage`, `assemble.py`, `shotplan.py`, `package.py` | kadr, świat, kamera (klatki kluczowe), obsada z miejscami, beaty, zdarzenia, efekty, spadki muzyki, napisy (z opcjonalnym `y`), `input_hash` |

`timeline.v5.schema.json` jest jedynym źródłem prawdy kontraktu Python ↔ Remotion: `remotion/src/stage/types.ts`
jest z niego generowany (`studio/gen_types.py`), a test sprawdza, że skompilowane timeline'y pasują do schematu
i że `types.ts` jest aktualny.

## A5. Model storyboardu (jak opisuje się film)

- **Świat** (`worlds/naturalist_table.json`): jeden ciągły stół przyrodnika. Film to jedna scena, po której jeździ
  kamera; cięcia są rzadkie i mają powód (`cut.why`).
- **Obsada** (`cast`): elementy na stole. Rodzaje:
  - materiał prawdziwy: `print` (zdjęcie/rycina z ramką), `footage` (nagranie z pracy lub ręczne, segmenty);
  - rysowane w kodzie: `drawing` (figury: axolotl ze stanami, tadpole, eggs, tank, drop, tulip plain/broken, bulb);
  - tekst i liczby: `label` (styl `name`, `tick`, `source`), `tally` (licznik), `route`, `chain`;
  - dane: `map_route` (trasa na mapie z lokalnego TopoJSON), `timeline_bar` (oś dat), `quote_card` (karta cytatu),
    `chart` (słupki/linia).
- **Miejsce**: `layout` ze strefą (`top_center`, `grid_2x1_a`…), `rel` (ułamki kadru) albo `beside`; osobno dla
  pionu i poziomu (`landscape`). Kolizje sprawdza bramka AABB w każdej chwili filmu.
- **Beaty**: fragment narracji z pytaniem widza (`question`) i zadaniem obrazu (`job`: hook, identify, prove…).
- **Akcje**: zamknięty słownik, każda z jednym znaczeniem: `enter`, `exit`, `move`, `state`, `draw`, `stamp`,
  `mark`, `label`, `count`, `push`, `pull`, `punch`, `still`. Każda ma kotwicę (`"blok:słowo[#n]"` lub fraza)
  i obowiązkowe `why` (co w opowieści ją wywołuje).
- **Kamera**: `push` (bliżej, nigdy dalej), `pull` (kontekst), `punch` (jedno szarpnięcie na niespodziankę),
  `still` (pytanie zawisa, muzyka opada); dryf w beacie `subtle` (do 1,5%) albo `glide` (równy najazd 0,6%/s).

## A6. Reguły montażu (sprawdzane przy kompilacji)

Bez czasu (`storyboard.check`):
- schemat, świat istnieje, rodzaje mają wymagane pola, prawdziwy materiał ma podpis, `manual` ma autora i licencję;
- najwyżej jeden bohater i on się nie przesuwa; kotwice istnieją w narracji;
- każda akcja ma `why`; akcja tylko na właściwym rodzaju elementu;
- tekst ≤ 4 słowa, pieczątka ≤ 12 znaków, ≤ 1 punch, ≤ 5 efektów dźwiękowych, `mood` ≤ 1 na 6 beatów;
- liczby na ekranie mają twierdzenie; cytat karty jest w cytacie twierdzenia.

Z czasem (`storyboard.compile_timeline`):
- akcja mieści się w swoim beacie i kończy w nim (+150 ms);
- **jedna zmiana naraz**: „głośna” akcja na innej rzeczy nie zaczyna się przed upływem `max(czas poprzedniej, 600 ms)`;
- nic w trakcie `still`; ≤ 2 teksty naraz (poza napisami i paskami źródeł); co najwyżej 4 s bez żadnej zmiany;
- elementy nie nachodzą na siebie (AABB w danym kadrze);
- napisy (tylko 9:16) schodzą z bohatera, rycin i nagrań, gdy kamera je pod nie wprowadza.

## A7. Bramki jakości

| Bramka | Gdzie | Co zatrzymuje |
|---|---|---|
| walidacja odcinka | `build_video.py --stage validate` | schemat, źródła, długość, cytaty, `reviewed` (poza `--draft`) |
| weryfikacja cytatów | `verify.py` | w `science`: cytat nieobecny w pełnym tekście pracy |
| liczby bez cytatu | `script.py` (`numbers_without_quote`, `spoken_numbers`, flaga domeny `require_quote_for_numbers`) | liczba z narracji (cyframi lub słownie: „a thousand”) oparta tylko na twierdzeniu bez cytatu (poza rekordem Met/Commons); przed głosem, także w `--draft` |
| bramka wydania | `verify.rows_not_ok` (build bez `--draft`, `package`) | wiersz `NEEDS_HUMAN` bez `OK`, każdy werdykt inny niż `OK` / `OK (dopisek)`; `AUTO_OK` przechodzi bez werdyktu |
| napisy w ruchu kamery | `storyboard.place_captions` | napis, który choć przez klatkę dotyka paska źródła lub etykiety (próbki co klatkę, z dryfem kamery), dostaje inną wysokość; bez wolnej wysokości kompilacja staje |
| licencje | `assets.py` | licencja spoza polityki domeny i odcinka |
| storyboard | `storyboard.py` | wszystkie reguły z A6 |
| kontrakt | pytest | timeline niezgodny ze schematem, nieaktualne `types.ts` |
| `watch` | `studio/watch.py` | zamrożony obraz ≥ 2,5 s, ujęcie > 6 s (poza `--continuous`), LUFS poza −14 ± 2, true peak > −1 dBTP |
| przegląd | skill `review-video` | lista uwag z czasami; film nie idzie do właściciela, dopóki są |
| pakiet | `studio/package.py` | limity YouTube (tytuł 100, opis 5000, tagi 500 znaków) |

## A8. Cache i przyrostowość

- `input_hash` rozdziału = SHA-256 z widoku (meta, źródła, bloki), storyboardu, świata, nagrania, plików obsady,
  kadru, `--draft` i kodu (`studio/*.py` + `remotion/src`). Zgodny hash = rozdział nie jest renderowany ponownie.
- Transkrypcja Whispera jest w `audio/voice_transcript.json` z kluczem SHA-256 nagrania i modelu.
- Zmiana jednego zdania w rozdziale 2 renderuje tylko rozdział 2; sklejenie nowego filmu trwa kilka sekund.

## A9. Zewnętrzne usługi i sieć

- Wikimedia Commons (zdjęcia z licencjami), Europe PMC (pełne teksty, ryciny i nagrania z prac). Sieć jest ograniczona
  do listy hostów (`PLAN.md` §5); zablokowany host = pytanie do użytkownika, bez obejść.
- ElevenLabs (głos, muzyka): tylko za wyraźną zgodą na każde wywołanie; klucz w zmiennej środowiska, nigdy w kodzie.
- Gemini (`agy`) na komputerze użytkownika przez Remote Control: subagent i skill gotowe, połączenie wstrzymane.

---

# Część B. Mapa plików

## B1. Katalog główny

| Plik | Co robi |
|---|---|
| `build_video.py` | Jedyny punkt wejścia potoku. `python build_video.py --episode <slug> [--chapter <id>] [--format short_9x16\|long_16x9] [--draft] [--offline] [--force] [--stage validate\|assets\|align\|timeline\|render] [--stills t1,t2] [--animatic]`. Funkcje: `fail` (lista błędów, kod 1), `warn`, `remotion` (woła `npx remotion` z przeglądarką z `config.BROWSER`), `main` (kroki z A3). `--stills` bez `--chapter` przyjmuje czasy filmu, z `--chapter` czasy rozdziału; `--animatic` robi plansze beatów. |
| `PLAN.md` | Główny dokument projektu (≈1135 linii): cel, kontrakty (§4), hosty sieci (§5), kamienie milowe (§6), stan (§9), dziennik decyzji (§10), plan v3 (§12), plan v4 (§13). |
| `PLAN_v5.md` | Architektura v5 (rozdziały, strefy, domeny, rodzaje danych) i jej 5 etapów; wszystkie zrobione. |
| `CLAUDE.md` | Instrukcje dla Claude Code: kolejność pracy, testy przed commitem, `u2net`, brak cichych fallbacków, Context7 przed kodem Remotion, przegląd klatek, zakaz wydawania kredytów bez zgody, odpowiedzi po polsku. |
| `AGENTS.md` | Te same twarde reguły dla innych agentów (Gemini/`agy`). |
| `README.md` | Krótki opis po polsku i odsyłacze. |
| `requirements.txt` / `requirements.lock` | Zależności Pythona (requests, pillow, rembg + onnxruntime, faster-whisper, jsonschema, numpy, pytest); lock z wersjami. |
| `.env.example` | Opcjonalne zmienne: `WHISPER_MODEL` (domyślnie `small`), `STUDIO_BROWSER`, `STUDIO_CONTACT`. Bez kluczy API. |
| `.gitignore` | Pomija `.venv`, `node_modules`, `episodes/*/{assets,audio,output}`, nagrania głosu, `remotion/public`. |
| `library/` | Muzyka (`music/<mood>/`) i efekty (`sfx/<zdarzenie>/`) wgrywane przez Kamila; opis w `library/README.md`. |
| `scripts/fetch_skills.sh` | Pobiera oficjalne skille Remotion do `.claude/skills/`. |

## B2. `studio/` — Python

### Konfiguracja i odcinek
| Plik | Co robi |
|---|---|
| `config.py` | Ścieżki (`ROOT_DIR`, `EPISODES_DIR`, `SFX_DIR`, schematy), `FPS = 30`, formaty kadru (`FORMATS`: 9:16 i 16:9, rozmiar, bezpieczna strefa, `picture_y`, tryb napisów), `STAMP_MAX_CHARS`, `FROZEN_MIN_S` (2,5 s: próg zamrożenia `watch` i limit bezruchu kompilatora przy samych tekstach), `MAX_PUNCH`, rozszerzenia wideo, parametry wyrównania (`WHISPER_MODEL`, min. pokrycie 0,85, `EST_WPM`), User-Agent, przeglądarka renderu, polityka licencji (`license_rank`, `license_class`, CC BY-SA domyślnie odrzucone). |
| `episode.py` | Kontrakt odcinka v5. `load_episode` (wszystkie kontrole bez sieci naraz → `EpisodeError` z pełną listą), klasy `Episode` i `Chapter` (widok rozdziału `{meta, sources, blocks}`, który czytają dalsze kroki), `input_hash` i `code_hash` (cache rozdziałów; `code_hash` liczy tylko `RENDER_MODULES` i `remotion/src/`). |
| `domain.py` | Profile domen z `domains/`: `load_domain`, `source_type` (DOI/PMCID/URL/manual), `limits(domain, kadr)`, `licence_policy` (domena + zgoda odcinka na CC BY-SA), `VISUAL_PROVIDER` i `check_visual_sources` (źródło obrazu musi być w `visual_policy.providers` domeny: science bez Met, Archive i Pexels, history + Met i Archive, essay + Met, Archive i Pexels). |

### Skrypt i weryfikacja
| Plik | Co robi |
|---|---|
| `script.py` | Reguły skryptu rozdziału: `check_script` (schemat, id bloków 1..n, twierdzenie ze źródłem lub `no_claim_reason`, cytat wymagany w `strict_quote`, `TODO` jako ostrzeżenie w szkicu), `check_sources` (typ źródła dozwolony w domenie), `check_length` (słowa i bloki całego odcinka). |
| `citation.py` | `display_source` (czysty podpis źródła na ekran: bez rewizji, dat dostępu, DOI, „a secondary source”; jawne `display_source` z `episode.json` ma pierwszeństwo), `display_problems` (jawne `display_source` z metryką weryfikacyjną = błąd). |
| `lint.py` | Lint głosu narracji wg `prompts/voice_profile.md`: klisze (`CLICHES`, błąd), monotonia długości zdań (`voice_warnings`, ostrzeżenie), frazy typowe dla modeli, brak pytania / „you” / pierwszej osoby, nienazwane autorytety, narracja przepisana z cytatu (n-gramy; pomija twierdzenia z `read_aloud`). |
| `facts.py` | Kontrola maszynowa twierdzeń o obiektach: `record_ref` (Met / Commons z adresu źródła), `load_record` (cache `.cache/met/`, `.cache/wikimedia/api`; online tylko hosty z PLAN §5), `check_claim` → `AUTO_OK` albo `NEEDS_HUMAN` z powodem (tytuł obiektu w twierdzeniu, każda liczba w rekordzie, cytat w rekordzie, każde słowo treści w rekordzie, licencja). |
| `verify.py` | Każdy wiersz `review.md` dostaje kolumnę `Check`: `AUTO_OK (primary: …)` / `AUTO_OK (secondary: …)` albo `NEEDS_HUMAN (dlaczego)`. Teksty źródeł przez `verification.lookups` domeny: Europe PMC (science), OpenAlex/Crossref (abstrakt i metadane DOI, `doi_check`), Wikipedia (`QUOTE_IN_ARTICLE`, wtórne) (`machine_check`: cytat w pełnym tekście/abstrakcie z liczbami twierdzenia, albo rekord Met/Commons przez `facts`). `verify_script`: w `strict_quote` pobiera pełny tekst (Europe PMC) lub abstrakt i sprawdza cytat; w `source_required` / `editorial` statusy do ręcznej kontroli; liczby bez pokrycia. Pisze `review.md`, zachowując werdykty człowieka. `rows_not_ok`: wiersze bez `OK` / `OK (dopisek)`, chyba że `AUTO_OK` bez werdyktu (bramka buildu bez `--draft` i „Not ready”). `--offline` = UNVERIFIED. |

### Źródła (`studio/sources/`)
| Plik | Co robi |
|---|---|
| `http.py` | Jedna sesja HTTP (`get(..., headers=None, ok=(200,))`): odstęp między zapytaniami, do 4 prób przy timeoucie, 429 i 5xx: `Retry-After` (liczba lub data) albo wykładniczy odstęp z rozrzutem (`backoff`); `get_json` zamienia nie-JSON w `FetchError`. |
| `wikimedia.py` | Commons: `lookup` (plik po tytule z licencją i autorem, czyszczenie HTML), `check_usable` (licencja, szerokość), `search`, `download`. Zawsze miniatura o standardowej szerokości (1920 px albo następna poniżej oryginału; oryginały z `upload.wikimedia.org` dają tej chmurze 429; tylko adres z `/thumb/` jest miniaturą). Cache dyskowy `.cache/wikimedia/` (odpowiedzi API i pliki); żywe zapytanie wymaga `STUDIO_CONTACT`. `file_metadata(title, offline)`: opis, data, autor, licencja i kategorie pliku dla `facts.py`. |
| `europepmc.py` | Metadane, pełny tekst JATS → tekst, lista rycin i nagrań z archiwum pracy, pobranie ryciny. |
| `diskcache.py` | Wspólny cache dyskowy źródeł: `path(root, kind, key, suffix)` (sha256, podkatalog z 2 znaków), `write_atomic`. |
| `met.py` | The Met (CC0): `search(query, limit)` (`/v1.1/search`, `hasImages`, `isPublicDomain`; zostają tylko obiekty `isPublicDomain: true` z `primaryImage`), `lookup(id)` → `MetObject` (tytuł, autor lub „Unknown artist”, data, strona obiektu, licencja CC0, obraz: zawsze oryginał `primaryImage`), `download` (tylko hosty Met, tylko obraz; `shrink` skaluje do 2400 px Pillow przed zapisem w cache). Cache `.cache/met/`. `object_record(id)` / `cached_object(id)`: pełny rekord obiektu (z sieci / tylko z cache) dla `facts.py`. |
| `openalex.py` | OpenAlex: `work(doi, offline)` (`/works/doi:`; `mailto=STUDIO_CONTACT`), `abstract` (z `abstract_inverted_index`), `open_versions`. Cache `.cache/openalex/`; DOI nieznany = `{}`. |
| `crossref.py` | Crossref: `work(doi, offline)` (`/works/<doi>`; `mailto`), `years`, `abstract` (bez tagów JATS), `describe`. Cache `.cache/crossref/`; DOI nieznany = `{}`. |
| `wikipedia.py` | en.wikipedia.org przez API: `is_article_url`, `title_from_url` (tylko ten host), `article(title, offline)` → tekst, rewizja, data, adres. Źródło wtórne. Cache `.cache/wikipedia/`. |
| `contact.py`, `diskcache.cached_json` | `require(service)`: `STUDIO_CONTACT` albo błąd (bez kontaktu brak zapytań); jedna odpowiedź JSON na klucz w cache, offline `None`. |
| `pexels.py` | Pexels (opcjonalnie, `PEXELS_API_KEY` z `.env`, nagłówek `Authorization`): `search_photos`, `search_videos`, `photo(id)`, `video(id)`, `pick_video_file` (HD mp4 najbliższy kadrowi), `download`. Brak klucza = `MissingKey` z instrukcją. Licencja „Pexels License”. Cache `.cache/pexels/` (klucz cache bez klucza API). |
| `archive.py` | Internet Archive (filmy): `search(query, media_type="movies", limit)` (`advancedsearch.php`, filtr licencji, domyślnie tylko kolekcje `prelinger`/`universal_newsreels`/`FedFlix`, dekada z zapytania jako zakres lat z powrotem bez niej), `lookup(id)` → `ArchiveItem` (licencja z `licenseurl` przez `licence_of`: PD, CC0, CC BY; NC/ND/brak/re-upload z platform odrzucone; BY-SA tylko z override), `pick_file` (MP4 > WebM > Ogg, 720–1080 px, ≤ 150 MB), `download` (host `archive.org` i `ia*/dn*.us|ca.archive.org`, też po przekierowaniu). Cache `.cache/archive/`. |

### Materiały
| Plik | Co robi |
|---|---|
| `assets.py` | Pobiera materiał każdego elementu obsady i zapisuje `AssetRecord` (typ, ścieżka, wymiary, autor, licencja, podpis): zdjęcie z Commons (z `crop`), obiekt z The Met (`met_object`), zdjęcie/wideo z Pexels (`pexels_photo`/`pexels_video`, wideo dopasowane do kadru i transkodowane), wycinanka (`rembg` + `u2net`, największy kształt), rycina z pracy, nagranie z pracy (→ nieme H.264 30 fps), plik z `manual/`. `fetch_cast(..., fmt)`, cache, `check_license` (klasa „Pexels” tylko, gdy domena ją dopuszcza), `required_keys` (brak klucza API przed pobraniem). |
| `find_assets.py` | CLI dla autora: `--source commons|met|pexels|archive` (`--any-collection` dla Archive) (`--video`, `--orientation`, `--figures` po PMCID). Każdy kandydat z licencją i gotowym `source: {"type", "target"}` do obsady. |
| `cast_pool.py` | Pula obsady przed storyboardem: osoby i obiekty ze skryptu (`people`/`objects` albo zgadywane nazwy) → kandydaci z Met / Commons / Archive (`python -m studio.cast_pool --episode --chapter [--limit] [--offline]` → `cast_pool.json`); `unshown` ostrzega o osobie nazwanej ≥ 2 razy lub pokazanej tylko jako napis, bez portretu. |
| `draft_storyboard.py` | Pierwszy `storyboard.json` rozdziału ze skryptu i czasów słów (`--episode --chapter [--world] [--format] [--draft] [--overwrite] [--out]`): bity 3,5–5,5 s z pytaniem, zadaniem, kotwicą i `why`; zmienne strefy; co 15–20 s karta tytułowa albo `pull`; twierdzenia → `quote_card` / `chart` / `tally`; pętla naprawcza ≤ 5 rund na `check()` + `compile_timeline()` (strefa z podpowiedzi AABB, limit tekstów, mikro-zmiana lub mikro-`push` przy bezruchu > 4 s; sam szkic kompiluje z `bare_still_ms=None`, a przerwy > 2,5 s z samymi tekstami wypisuje jako `[draft] to fix before building`). Bez flag szkic jest tylko tekstowy; `--fetch-candidates` co 2–3 bity wstawia kandydata `print`/`footage` z dostawców domeny (met, commons, archive) w miejsce etykiety z nazwą (do obejrzenia). Dalej skill `plan-storyboard`. |
| `credits.py` | `credits.json` (autor i licencja każdego pliku) i `output/description.txt` (tytuł, źródła, autorzy). |

### Czas i napisy
| Plik | Co robi |
|---|---|
| `align.py` | `script_words` (słowa narracji z interpunkcją), `transcribe` (faster-whisper, znaczniki słów), cache transkrypcji, `align_words` (dopasowanie skryptu do transkrypcji, < 85% = błąd), `snap_to_pauses`, `estimate_words` (czasy bez nagrania), `norm`. |
| `captions.py` | `caption_pages` (strony 1–3 słów, ≤ 18 znaków), `speech_spans` (ciągła mowa, do przyciszania muzyki), `on_a_stamp` (pomija napis dublujący pieczątkę), `FILLER`. |

### Storyboard i obraz
| Plik | Co robi |
|---|---|
| `grid.py` | Siatka współrzędnych na elemencie (`point` w ułamkach pudełka, jak w Stage); `--region`, `--with-marks` (znaczniki w rozmiarze `size` albo domyślnym). Do odczytu punktów i rozmiarów znaczników z obrazu. |
| `storyboard.py` | Serce systemu: `storyboard.json` → `timeline.json`. `VOCAB` (słownik akcji: znaczenie, dozwolone rodzaje, prawo do dźwięku, wymagane pola), `JOBS`, `CUT_REASONS`, `FIGURES` (figury i stany), `KIND_ASPECT`, stałe reguł (`MAX_TEXTS`, `MAX_STILL_MS` 4 s z obrazem na stole, `MAX_BARE_STILL_MS` < `config.FROZEN_MIN_S` z samymi tekstami/danymi; `still` liczy się jako zmiana tylko w chwili startu; `glide_text_beats`: w kadrze poziomym beat bez obrazu i bez własnego `camera_drift` dostaje `glide`, `_lean_in`: `push` na `label` przybliża bieżący kadr o `zoom`, wszystko zostaje w kadrze, `STACK_MS = 600`, `LOUD`, `CAPTION_*`). `load_world`, `check` (reguły bez czasu), `find_anchor`, `compile_timeline` (reguły z czasem, kamera `_camera`, cięcia, zmiany planu, klipy nagrań, foley `foley_for`, spadki muzyki `drops` i cisze `hushes`, AABB, napisy omijające paski źródła, etykiety i wjazd elementu), `camera_at` (kamera w chwili t, jak w `state.ts`), `mark_radius` (rozmiar znacznika z `size` albo domyślny; to samo liczy `Stage.tsx`), `place_captions` (napis na inną wysokość, gdy zasłania bohatera albo dotyka paska źródła lub znacznika: `STRIP_GAP`, `STRIP_TOUCH`, `MARK_GAP`, `MARK_TOUCH`; brak wolnej wysokości nad znacznikiem = błąd), `texts_off_frame` (etykieta lub pieczątka poza kadrem = błąd), `empty_stretches` (pusty stół > 0,4 s = błąd), `date_positions` (rozsuwanie bliskich dat), `short_credit` (podpis pod odbitką), `check_foley`, `prepare_audio`. Domyślne czasy akcji bierze ze świata (`motion.dur_ms`). |
| `layout.py` | Formaty kadru (`geometry`), strefy (`ZONES`, siatki układają się wg orientacji), `resolve` (zone/rel/beside → miejsce w ułamkach kadru, z paskiem źródła i etykietą), `check_overlaps` (bramka AABB z podpowiedzią wolnej strefy), `too_small` (16:9: obraz sam w strefie `center` lub `grid_2x1` musi zająć `MIN_PICTURE` szerokości albo wysokości), `Look`. |
| `geo.py` | Mapa dla `map_route` z `studio/data/land-50m.json` (Natural Earth): region dopasowany do proporcji, rzut, kontury lądu, łuki trasy, `place_labels` (nazwy przystanków bez nakładania, wewnątrz mapy). |
| `gen_types.py` | Generuje `remotion/src/stage/types.ts` ze schematu timeline v5 (`--check` w teście). |
| `shotplan.py` | `output/shot_plan.md`: na każdy beat słowa lektora, pytanie widza, zadanie obrazu, cięcie, tabela zmian (sekunda, słowo, zmiana, znaczenie, `why`, czas, dźwięk), co zostaje na ekranie. |
| `animatic.py` | Plansze 4×2 (`output/animatic_N.png`): klatka przed końcem każdego beatu z opisem planu; render równoległy. |

### Dźwięk
| Plik | Co robi |
|---|---|
| `depth_layers.py` | Rycina archiwalna → plany w głębi dla `parallax_scene`: ton noir (`noir`), szwy pasów (`seam`: `edge` po horyzoncie, `calm` przez spokojne fragmenty), plan pierwszy z u2net (`subject_mask`), wypełnianie dziur (`fill`), `split` (cache), `layer_at` (który plan pokazuje punkt). |
| `tts_text.py` | Tekst dla lokalnego lektora: `spoken` (lata parami, daty, dekady), słownik wymowy odcinka `pronunciation.json` (`load_lexicon`, `with_lexicon` — słowa jako IPA w fonemach, `unused_entries`). |
| `library.py` | Biblioteka bez kredytów: `library/music/<mood>/` (muzyka rozdziału z `mood`) i `library/sfx/<zdarzenie>/` (`document_enter`, `title_card`, `stamp`, `chart`; `add_event_sfx` zastępuje foley w tej samej chwili). Wybór pliku deterministyczny (sha256). Pusta biblioteka: build idzie dalej, `output/library_needs.md` listuje brakujące pliki. |
| `audio.py` | Nagranie głosu rozdziału, dwuprzebiegowe `loudnorm` głosu i muzyki do wspólnego poziomu, skracanie pauz > 320 ms do 180 ms przed wyrównaniem gdy format ma `tighten_pauses` (9:16), długość pliku, `synth_sfx` i `synth_foley` (efekty generowane w kodzie, pliki w repo). |
| `mix.py` | `chapter_graph`/`chapter_sound`: głos rozdziału + efekty w czasach z `sfx`; `music_graph`: muzyka przez cały film z przenikaniem przy zmianie utworu, spadkiem w `still` (−12 dB), ciszą w `hush` i przyciszaniem pod dialogiem (`sidechaincompress`, ratio 2, muzyka −5 dB); `finish`: jedno wzmocnienie do −14 LUFS (bez wzmocnienia, gdy film nie ma głosu: niemy draft), limiter, złożenie z obrazem bez ponownego kodowania, pomiary. |
| `sfx/hit.wav`, `pop.wav`, `whoosh.wav` | Akcenty dźwiękowe (synteza w kodzie). |
| `sfx/foley/*.wav` | Foley stołu: `paper_slide_1/2`, `pencil_1/2`, `stamp`, `tick`; dobierany przez świat, nie liczy się do limitu efektów. |

### Backend 3D (`studio/blender/`, świat `blackfiles`)
| Plik | Co robi |
|---|---|
| `blender/scene_builder.py` | Uruchamiany w Blenderze (`blender --background --python … -- job.json`): podłoga z siatką, światło, glina, akcent; typy ujęć `map` (ciemny ląd z jasną linią brzegu na ukośnej siatce, nazwy krajów na lądzie, świecąca trasa, koncentryczne pierścienie na celu, przelot kamery `fly` z planu ogólnego na cel), `document` (odbitka z archiwum w świetle punktowym, czerwone podkreślenie/ramka), `hero` (wycinanka na cokole, wielki tytuł za nią, cień), `cutaway` (przekrój warstw, jedna czerwona), `card` (duży napis w pokoju: plansza sprawy, liczba z narracji), `parallax_scene` (plany ryciny z `depth_layers.py` w odległościach, mgła, snop światła, tytuł między planami, czerwony znak na właściwym planie; ludzi, statków i budynków nie modelujemy). Głębia ostrości EEVEE, rim light wycinanki w `hero`. Ruch liczony per klatka w Pythonie; ciąg klatek renderowany jednym `render(animation=True)`. |
| `blender/geom.py` | Bez bpy: wygładzanie, pozycje kamery, obrót „patrz na”, rzut mapy na płytę, łuk trasy, przycinanie lądu do płyty. |
| `blender/pipeline.py` | `build` dla `meta.renderer: blender`: sprawdzenie `scenes.json` i profilu cold open, zasoby, audyt, głos (lub lokalny Kokoro w `--draft`), plan ujęć z czasów słów (doskoki `punches` na słowach, `intro_s` pod planszę), arkusz stillsów, klipy, `xfade` (też przez czerń), 4 warstwy dźwięku, 4 miniatury, `render_report.json`. |
| `blender/flat.py` | Ujęcia bez Blendera (Pillow/numpy): `print_move` (kamera nad ryciną w kolorze, kadry na słowach, dryf, drżenie ręki), `telegram` (taśma z dosłownym tekstem depeszy), `black` (cisza). Klatka = funkcja czasu. |
| `blender/audit_scene.py` | Przed renderem: każdy zasób ma źródło, licencję i link; każda liczba na ekranie ma twierdzenie; `CREDITS.md` + `credits_manifest.json`; `number_conflicts` → „Sources disagree” w `review.md`. `python -m studio.blender.audit_scene --episode <slug>`. |
| `sound_gen.py` | Dźwięk z kodu (numpy/scipy, ziarno stałe): `music` (dron + puls), `ambience` (street_rain, tunnel, vault_hum, ocean, hall), `hit` (boom, whoosh, click), `layers_for_film`; cache `.cache/sfx/`. |

### Sklejanie, kontrola, publikacja
| Plik | Co robi |
|---|---|
| `assemble.py` | `place` (start rozdziałów w filmie; przenikanie nakłada), `music_runs`, `film_drops`, `srt_cues`/`srt` (każda strona napisów przycięta 30 ms przed następną, także w rozdziale i przy przenikaniu), `chapters_yt`, `video_graph` (cięcia `concat`, `xfade` tylko przy przenikaniu), `check_length` (ffprobe: wideo i audio = plan ± 0,25 s, inaczej błąd), `assemble` (obraz: `concat` lub graf `concat`+`xfade`, dialog: `acrossfade`, muzyka, głośność) → `final_<kadr>.mp4`, `subtitles.srt`, `chapters_yt.txt`, `final_….json`. |
| `watch.py` | (próg zamrożenia z `config.FROZEN_MIN_S`) `python -m studio.watch <mp4> [--fps 2] [--continuous] [--chapter]`: arkusze klatek z czasami (`watch/sheet_NN.jpg`), cięcia i długości ujęć, zamrożony obraz, czerń, cisza, LUFS i true peak, `report.md` z sekcją „Gate”; kod 1 przy niespełnionej bramce. Cichy szkic (`*_draft` z `"normalized": false`) nie jest sprawdzany z LUFS ani ciszy. |
| `package.py` | `python -m studio.package --episode <slug> [--draft]`: `output/upload.md` (tytuł, opis z rozdziałami, źródłami i informacją o AI, tagi, przypięty komentarz z liczbą cytatów na źródło, ustawienia YouTube, lista „Not ready”: draft, `meta.reviewed`, wiersze `review.md` bez OK, `publish.before_public`) i `output/editor_notes.md` (plan ujęć każdego rozdziału z jego startem w filmie i muzyką). |

### Dane
| Plik | Co robi |
|---|---|
| `data/land-50m.json` | Lokalny TopoJSON lądów świata (world-atlas 2.0.2, ISC) dla map. |

## B3. `schemas/`

| Plik | Co opisuje |
|---|---|
| `episode.schema.json` | `episode.json`: meta, audio, sources, chapters, opcjonalny `publish` (summary, tags, synthetic, altered_content). |
| `chapter_script.schema.json` | `script.json` rozdziału: same bloki. |
| `storyboard.schema.json` | `storyboard.json`: świat, opening, obsada (wszystkie rodzaje, layout, źródła, segmenty), beaty, akcje, `camera_drift` (subtle/glide/none), `freeze_frame`. |
| `world.schema.json` | Plik świata: plany, kolory, odbitka, etykiety, pasek źródła, foley, `motion.dur_ms` (wymagane). |
| `domain.schema.json` | Profil domeny: weryfikacja, licencje, polityka obrazu, limity per kadr, profil głosu. |
| `scenes.schema.json` | `scenes.json` rozdziału Blendera: świat `blackfiles`, obsada, ujęcia (5 typów, kotwica `at`, kamera, `hud`, ambient, trafienia), profil `cold_open`. |
| `timeline.v5.schema.json` | Kontrakt Python ↔ Remotion (z niego `types.ts`). Strona napisów ma opcjonalne `y`. |

## B4. `domains/` i `worlds/`

| Plik | Co ustawia |
|---|---|
| `domains/science.json` | `strict_quote`: tylko Europe PMC/DOI, cytat sprawdzany w pełnym tekście, liczby z twierdzeniem. Obraz: wikimedia, europepmc, doi, manual; bez stocku. |
| `domains/history.json` | `source_required`: wszystkie typy źródeł, bez sieci; cytaty do ręcznej kontroli. Obraz: jak science + The Met i Internet Archive (filmy). |
| `domains/essay.json` | `editorial`: blok może być opinią bez twierdzeń. Obraz: + The Met, Internet Archive (filmy) i Pexels (`allow_stock_broll: true`, licencja „Pexels”). |
| (wszystkie) | PD/CC0/CC BY; CC BY-SA na zgodę odcinka; 9:16: 110–230 słów, 5–12 bloków; 16:9: 300–2500 słów, 6–150 bloków. |
| `worlds/naturalist_table.json` | Świat domyślny: stół papieru (`light`) i plan „dziś” (`dark`), akcent `#D9901A`, pieczątka `#B8321E`, odbitka z ramką 14 px i przechyłem ≤ 3°, etykiety szeryfowe 46 px, pasek źródła 30 px, foley (−24 dB), domyślne czasy akcji (enter 500 ms, push/pull 1400 ms, still 1800 ms…).; od PR 2 też `motion.easing` smooth_cubic, `texture`, `captions` (podkreślenie), `cutout` (poszarpana krawędź, boil 7 kl./s), `depth`, `title_card`. |
| `worlds/blackfiles.json` | Świat Blendera (`renderer: blender`): podłoga #141619 z siatką ukośną 45°, zimne światło, glina #A4A9B0, manekiny #E4E6E9, głębia ostrości, deszcz w gradingu, akcent #E53935 (emisja), grain/winieta, Inter, etykieta dossier, EEVEE 24 kl./s (szkic 1280×720, final 1920×1080), przejście fade 400 ms, poziomy 4 warstw dźwięku, głos szkicu Kokoro `am_michael`. |
| `worlds/modern_dossier.json` | Drugi świat (PR 2): ciemne biurko #14171C / #0B0D10, akcent #38BDF8, pieczątka #F43F5E, Inter Tight, `editorial_snap`, napisy z pigułką, cutout bez boil. Ten sam storyboard kompiluje się w obu światach. |

## B5. `remotion/` — render obrazu

| Plik | Co robi |
|---|---|
| `package.json` | Pakiety `remotion` i `@remotion/*` przypięte na 4.0.549, fonty Fontsource; skrypty `typecheck`, `gen:types`. |
| `remotion.config.ts`, `tsconfig.json` | Klatki JPEG, nadpisywanie wyjścia; ustawienia TypeScript. |
| `src/index.ts`, `src/Root.tsx` | Rejestracja jedynej kompozycji `Stage`; długość z `timeline.duration_ms`, propsy z `output/props.json`. |
| `src/fonts.ts` | Ładuje kroje (Inter, Inter Tight, Source Serif 4, Caveat) i wstrzymuje render do ich gotowości. |
| `src/theme.ts` | Stałe wyglądu napisów i kart (kolory, rozmiary, `captionY = 1290`). |
| `src/stage/types.ts` | Generowany ze schematu timeline (nie edytować ręcznie). |
| `src/stage/state.ts` | Stan w danej klatce: `cameraAt` (interpolacja kamery, skala w logarytmie, cięcie = skok), `driftAt` (dryf `subtle`/`glide`), `beatAt`, `elementAt` (widoczność, miejsce, etykiety, rysowanie, liczniki, stany figur), krzywe `Easing.inOut(cubic)`. |
| `src/stage/Stage.tsx` | Jedna ciągła scena: stół z planu świata, transformacja kamery, każdy rodzaj elementu (odbitka, nagranie przez `OffthreadVideo` z zamrożeniem, licznik, trasa, łańcuch, figura, etykieta dopasowana do pola, `MapRoute`, `TimelineBar`, karta cytatu, wykres), znaki dowodowe SVG, pieczątka, pasek źródła pilnowany w kadrze, ziarno, napisy (tylko 9:16), znak „DRAFT · beat”. |
| `src/stage/figures.tsx` | Figury rysowane w kodzie: aksolotl z boku (stany gilled/small_gills/land/cut), kijanka, jaja, akwarium, kropla, tulipan (zwykły → „złamany”), cebulka. |
| `src/stage/components/Captions.tsx` | Strona napisu: 1–3 słowa, sprężyna; styl ze `world.captions` (font, poświata w kolorze stołu, cień, aktywne słowo na pigułce albo podkreślone, bez konturu); wysokość z `page.y` albo `captionY`. |
| `src/stage/components/Grain.tsx` | `Texture`: ziarno i włókna papieru ze `world.texture`, zmieniane skokowo `step_fps` (deterministycznie od klatki), winieta. |

## B6. Agenci, skille, prompty, dokumenty

| Plik | Co robi |
|---|---|
| `.claude/agents/gemini.md` | Subagent wołający `agy -p` na komputerze użytkownika; wynik zapisuje do pliku, zwraca krótkie streszczenie. |
| `.claude/skills/review-video/SKILL.md` | Procedura przeglądu filmu: `watch`, arkusze, kolejność kontroli (pierwsze 2 s, synchronizacja, bezruch, czytelność, uczciwość, dźwięk), lista cech „maszynowego” montażu, format uwag. |
| `.claude/skills/plan-storyboard/SKILL.md` | Planowanie storyboardu rozdziału: `find_assets` (Commons/Met/Archive/Pexels wg domeny), `--fetch-candidates` → `draft_storyboard` → reżyseria agenta (prawdziwy materiał zamiast etykiet, pytania widza, dowody) → `build_video --stage validate/timeline`, stills. |
| `.claude/skills/gemini-review/SKILL.md` | Przegląd filmu, rozbiór konkurencji i research przez Gemini (obraz + dźwięk). |
| `.claude/skills/remotion-*` | Oficjalne skille Remotion (pobierane skryptem). |
| `prompts/research.md` | Jak zrobić fact sheet ze źródeł. |
| `prompts/script_generator.md` | Fact sheet → `episode.json` i skrypty rozdziałów. |
| `prompts/voice_profile.md` | 10 reguł głosu kanału (czyta je `lint.py`). |
| `prompts/review_claims.md` | Jak wypełniać werdykty w `review.md`. |
| `prompts/owner_notes_template.md` | Szablon notatek właściciela kanału. |
| `docs/design_spec.md` | Specyfikacja wyglądu napisów i kart. |
| `docs/format_notes.md` | Notatki o formacie obcego kanału (referencja). |
| `docs/fact_sheets/*.md` | Fact sheety przyszłych tematów (`li_ion_fires`, `roman_telescope`). |
| `docs/REPO_MAP.md` | Ten dokument. |
| `reports/*.md`, `research_notes/*/*.md` | Raporty z researchu: ludzki głos w shortach naukowych, kierunek wizualny (montaż, ruch, systemy wizualne). |

## B7. `tests/` (328 testów)

`.venv/bin/python -m pytest -q` oraz `cd remotion && npx tsc --noEmit`; oba muszą przejść przed każdym commitem.

| Plik | Co sprawdza |
|---|---|
| `test_storyboard.py` | reguły bez czasu i z czasem, kotwice, kamera, `still`, spadki muzyki, foley, plan ujęć, `why`, jedna zmiana naraz (600 ms), tempo ze świata, strefy w obu kadrach, AABB, `glide`, napisy poza bohaterem, `camera_at` zgodne z Remotion, `captionY` zgodne z `theme.ts` |
| `test_stage52.py` | PR 2 (+ PR 3: napis omija pasek źródła, nowe typy źródeł): oba światy, ten sam storyboard w obu, easing, metryki napisów, `cutout` (reguły, AABB z krawędzią, wycinanie w `assets`), `title_card` (reguły, auto-wyjście, brak kolizji), `focus_track`, brak kolorów świata w rendererze i Pythonie, paleta animatyku, teksty obok małych elementów w kadrze |
| `test_sources_met_pexels.py` | PR 3: Met i Pexels na fixture'ach (bez sieci): filtr domeny publicznej, mały obraz > 2400 px, cache, kontrola hosta, brak klucza, klucz tylko w nagłówku, wybór pliku HD, licencja „Pexels”, `.env`, `assets` (Met, Pexels foto/wideo, klucz przed pobraniem), wyjście `find_assets` |
| `test_sources_archive.py` | Internet Archive na fixture'ach (bez sieci): licencje (PD, CC0, CC BY przechodzą; NC, ND, SA bez override, brak, re-upload odrzucone), wybór pliku i limit 150 MB, cache, kolekcje kuratorowane, dekada z powrotem, kontrola hosta po przekierowaniu, `archive_video` tylko w history/essay, `assets` (niemy H.264 do końca segmentu) |
| `test_draft_storyboard.py` | PR 3: szkic storyboardu dla 4 rozdziałów w obu światach i kadrach przechodzi `check()` i `compile_timeline()`; długość bitów, strefy, rytm przerw, cytaty słowo w słowo, wykres z twierdzenia, naprawy (strefa, teksty, bezruch, mikro-push z `pull`), CLI bez nadpisywania; kandydaci z fałszywej wyszukiwarki (co 2–3 bity, tylko dostawcy domeny, błąd źródła zostawia etykietę) |
| `test_facts.py` | `AUTO_OK` z rekordów Met i Commons (fixture cache), `NEEDS_HUMAN` dla liczby spoza rekordu, braku tytułu, słowa spoza rekordu, inskrypcji z obrazu, braku licencji i cache; bramka wydania z `AUTO_OK`; bramka liczb bez cytatu; napis zepchnięty z paska przy panoramie kamery i błąd bez wolnej wysokości; port dryfu. |
| `test_lookups.py` | OpenAlex (abstrakt, `mailto`, cache, offline), Crossref (lata, abstrakt, DOI nieznany), Wikipedia (tytuł z adresu, cache, inny host = błąd), brak `STUDIO_CONTACT`; `AUTO_OK (secondary)` z artykułu, cytat spoza artykułu blokuje, `AUTO_OK (primary)` z abstraktu DOI, zły rok z Crossref, DOI nieznany blokuje, Wikipedia zakazana w science, ranga źródła, liczebniki słowne w bramce. |
| `test_data_kinds.py` | mapa, oś czasu (rozsuwanie dat), karta cytatu, wykres, nazwy na mapie |
| `test_layout.py` | strefy w obu formatach, dopasowanie, kolizje |
| `test_timeline_contract.py` | wynik kompilacji vs schemat v5, `types.ts` vs generator |
| `test_episode.py` | kontrakt odcinka, hash rozdziału, czas filmu, prawdziwe sklejanie w ffmpeg |
| `test_package.py` | pakiet publikacji: opis, „Not ready”, limity YouTube, przypięty komentarz, notatki montażowe |
| `test_script.py`, `test_domain.py`, `test_verify.py`, `test_license_policy.py` | skrypt, domeny, weryfikacja cytatów, licencje |
| `test_align.py`, `test_captions.py` | wyrównanie i cache, strony napisów, mowa, pieczątki, graf miksu |
| `test_sources.py`, `test_http.py`, `test_wikimedia_author.py` | źródła, sesja HTTP, autor z Commons |
| `test_watch.py`, `test_cutout_shape.py` | kontrola filmu, wycinanka |
| `conftest.py`, `fixtures/` | wspólne fixture'y i próbki odpowiedzi API |

---

# Część C. Odcinki i stan

## C1. Odcinki w repo

| Odcinek | Kadr | Domena | Rozdziały | Stan |
|---|---|---|---|---|
| `episodes/axolotl` | 9:16 (kompiluje się też na 16:9) | science | `ch01_paris` (Paryż 1865, „larwy” się rozmnożyły), `ch02_metamorphosis` (przeobrażenie, hormon tarczycy) | draft 65,0 s, −14,1 LUFS, `watch` pass; głos i muzyka ElevenLabs; zdjęcie CC BY-SA za zgodą odcinka |
| `episodes/south_sea_1720` | 9:16 (kompiluje się też na 16:9) | essay | `ch01_monument` (krach South Sea 1720: ryciny Hogartha i moneta Jerzego I z Met, sala dywidend South Sea House z Commons, wykresy kursu, karty tytułowe) | odcinek testowy PR 3: szkic bez głosu (`--draft`, bez kredytów), liczby do ręcznej kontroli |
| `episodes/blackfiles_pilot_cable` | 16:9, Blender | history | `ch01_cold_open` (Valentia, 5 sierpnia 1858: mapa trasy z przelotem, Knightstown z manekinami ciągnącymi kabel, odbitka RMG z podkreśleniem „Agamemnon”, przekrój kabla, okaz z Met) | `test_clip`: pilot ok. 20 s, głos Kokoro (szkic, lokalnie, 0 kredytów), arkusz stillsów, 4 miniatury |
| `episodes/tulips` | 16:9 | history | `ch01_bulb` (żeglarz i cebulka, Clusius, ceny), `ch02_archives` (co mówią archiwa) | draft 163,1 s, −14,0 LUFS, `watch` pass, `.srt`, rozdziały YouTube, `upload.md` |

W każdym rozdziale w repo: `script.json`, `storyboard.json`, `timeline.json`, `review.md`. Poza repo: nagranie,
`audio/`, `output/` (rendery, plan ujęć, animatyk), wspólne `assets/` i `output/` odcinka.

## C2. Znane słabe miejsca (warto sprawdzić najpierw)

1. **Rejestr figur zduplikowany** w `storyboard.py` (`FIGURES`) i `figures.tsx`; nic nie pilnuje zgodności (plan v4 etap 2).
2. **Brak napisu „Schematic”** na rysowanych figurach (wymóg z `review-video`); w Stage nie ma takiego mechanizmu.
3. **Krzywe ruchu** są nadal w `state.ts`, nie w świecie (przeniesienie wymaga zmiany timeline).
4. **Napisy omijają bohatera tylko w 9:16** i tylko między wysokościami 1290/1410/1170/330; model kamery pomija dryf
   i animację wejścia elementu.
5. **Skracanie pauz w 9:16** skraca też pauzy dramatyczne (pytanie, `still`); storyboard musi się zmieścić w krótszym czasie.
6. **`audio.py`, `align.py`, `mix.py`** są poza `code_hash`: ich zmiana nie wymusza nowego renderu (użyj `--force`).
7. **Render** wymusza `--browser-executable` (środowisko bez pobierania przeglądarki Remotion).
8. **Cytaty bez otwartego pełnego tekstu** zostają UNVERIFIED i wymagają człowieka (`meta.reviewed`).
9. **Brak rycin z epoki** w tulipanach: Commons zwracał 429 (teraz ponowienia i cache, nie sprawdzone na żywo); muzyka rozdziału 1 tulipanów to utwór aksolotla.
10. **`STUDIO_CONTACT`** musi być ustawione przed pobieraniem nowych plików z Commons (zasady User-Agent Wikimedia).
11. **Context7** (dokumentacja Remotion) nie był sprawdzany w ostatnich etapach (limit zapytań); kod używa tylko API już obecnych w repo.

## C3. Co dalej (`PLAN.md` §13)

- v4 etap 3: zostały sprawdzenie 720×480 na telefonie, scena „paper” (hosty bibliotek), przegląd Gemini.
- v4 etap 2: przerysowanie aksolotla na poziomie ryciny + wspólny rejestr figur (czeka na decyzję o kierunku).
- v4 etap 4: skill pisze szkic storyboardu ze skryptu.
- v4 etapy 5–8: drugi odcinek od zera, prawdziwe efekty dźwiękowe, drugi świat, wzorce konkurencji i publikacja.
