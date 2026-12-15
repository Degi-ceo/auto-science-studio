# auto-science-studio

Pipeline „skrypt JSON + nagranie głosu → pionowy short popularnonaukowy" (Python + Remotion).

Zasady, których kod pilnuje sam:

- każde twierdzenie w skrypcie ma źródło i dosłowny cytat, sprawdzany w tekście pracy,
- każdy obraz ma zapisaną licencję i autora; brak assetu zatrzymuje build,
- obraz i napisy są dopasowane do słów nagrania, nie do równych odstępów.

Stan prac i decyzje: [`PLAN.md`](PLAN.md) (sekcje 9 i 10). Wygląd: [`docs/design_spec.md`](docs/design_spec.md).

## Instalacja

Wymagane: Python 3.10+, Node 18+, ffmpeg, przeglądarka Chromium (headless shell).

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.lock      # albo requirements.txt
cd remotion && npm ci && cd ..
```

Przeglądarkę do renderu wskazuje zmienna `STUDIO_BROWSER` (domyślnie `/opt/pw-browsers/chromium_headless_shell`).
Kontakt w nagłówku `User-Agent` dla Wikimedia ustawia `STUDIO_CONTACT`.

Hosty sieciowe, których potrzebuje pipeline: `commons.wikimedia.org`, `thumb.wikimedia.org`,
`www.ebi.ac.uk` (Europe PMC), `huggingface.co` i `us.aws.cdn.hf.co` (model mowy), `github.com` (model wycinania tła).

## Obieg pracy na jeden odcinek

1. **Research.** `prompts/research.md` → `episodes/<slug>/fact_sheet.md` (twierdzenia z dosłownymi cytatami i DOI).
2. **Obrazy.** Kandydaci z licencjami:
   ```bash
   .venv/bin/python -m studio.find_assets "Ambystoma mexicanum" --n 8
   .venv/bin/python -m studio.find_assets --figures PMC10364608
   ```
3. **Twoje notatki (5 minut).** Skopiuj `prompts/owner_notes_template.md` do `episodes/<slug>/owner_notes.md` i wpisz,
   co cię zdziwiło, w co nie wierzysz, z czym ci się kojarzy. Skrypt bierze z nich reakcje; bez pliku pisze je model,
   a ty je zatwierdzasz w recenzji.
3a. **Skrypt.** `prompts/voice_profile.md` (zasady głosu) i `prompts/script_generator.md` →
    `episodes/<slug>/episode.json` (meta, domena, kadr, wspólne źródła, kolejność rozdziałów; `schemas/episode.schema.json`)
    i `episodes/<slug>/chapters/<id>/script.json` (same bloki: narracja i twierdzenia; `schemas/chapter_script.schema.json`).
3b. **Storyboard.** Co widać na ekranie, per rozdział: `chapters/<id>/storyboard.json` (PLAN.md 4.4). Plan co do
    sekundy: `chapters/<id>/output/shot_plan.md`, animatyk: `--draft --animatic --chapter <id>`.
4. **Podgląd bez głosu.**
   ```bash
   .venv/bin/python build_video.py --episode <slug> --draft --stills 1,10,20   # klatki PNG
   .venv/bin/python build_video.py --episode <slug> --draft                    # niemy film
   ```
5. **Recenzja.** Build zapisuje `chapters/<id>/review.md`. Wypełnij werdykty według `prompts/review_claims.md`,
   popraw skrypt, a gdy wszystko się zgadza, ustaw w `episode.json` `"reviewed": true` (robi to człowiek).
6. **Głos.** Nagraj narrację każdego rozdziału jako `chapters/<id>/voiceover.wav` (albo `.mp3`, `.m4a`).
   Czytaj dokładnie tekst ze skryptu: build wymaga, by co najmniej 85% słów zgadzało się z nagraniem.
7. **Final.**
   ```bash
   .venv/bin/python build_video.py --episode <slug>
   ```
   Wynik: `episodes/<slug>/output/final_short_9x16.mp4`, `subtitles.srt`, `chapters_yt.txt` (znaczniki do opisu)
   i `description.txt` (źródła + autorzy zdjęć). Każdy rozdział renderuje się osobno
   (`chapters/<id>/output/chapter_<kadr>.mp4`); rozdział bez zmian nie renderuje się ponownie, a film skleja
   `studio/assemble.py` w kilka sekund. `--chapter <id>` buduje tylko ten rozdział, `--force` wymusza render.

Etapy można uruchamiać osobno: `--stage validate|assets|align|timeline|render`. `--format long_16x9` kompiluje
te same storyboardy na kadr 16:9 (zapis do `chapters/<id>/output/timeline_long_16x9.json`, `timeline.json` zostaje); działa dla
elementów ustawionych strefami (`layout.zone`), a stare `home` są w pikselach 9:16.

Kontrakt z Remotion: `schemas/timeline.v5.schema.json`. Po zmianie schematu: `cd remotion && npm run gen:types`
(generuje `src/stage/types.ts`; pytest sprawdza zgodność). `--offline` pomija pobieranie
tekstów źródeł przy weryfikacji cytatów.

## Co gdzie leży

| Ścieżka | Rola |
|---|---|
| `build_video.py` | jedyne polecenie |
| `domains/`, `studio/domain.py` | profile domen (science / history / essay): co jest dowodem, źródła, licencje, limity |
| `studio/episode.py`, `assemble.py` | odcinek z rozdziałów: wczytanie, hash rozdziału, sklejanie filmu (ffmpeg), napisy .srt |
| `studio/script.py`, `lint.py`, `verify.py` | walidacja skryptu według domeny, styl, zgodność cytatów ze źródłami |
| `studio/sources/`, `assets.py`, `credits.py` | pobieranie obrazów i rycin, licencje, podpisy |
| `studio/align.py`, `audio.py`, `captions.py` | głos → czasy słów, napisy, odcinki mowy |
| `studio/storyboard.py`, `shotplan.py`, `animatic.py` | storyboard → `timeline.json`, plan scen, animatyk |
| `studio/mix.py`, `watch.py` | miks dźwięku po renderze, kontrola gotowego filmu |
| `remotion/src/stage/` | rysowanie kadrów z `timeline.json` (kompozycja `Stage`) |
| `episodes/<slug>/` | wejścia i wyniki jednego odcinka |
| `tests/` | `.venv/bin/python -m pytest -q` |

## Licencje obrazów

Dozwolone: domena publiczna, CC0, CC BY (w tej kolejności preferencji). CC BY-SA jest domyślnie odrzucane
(ryzyko przy monetyzacji); odcinek może je jawnie dopuścić polem `meta.allow_share_alike: true` w `episode.json`.
Pozostałe licencje są odrzucane.
CC BY i CC BY-SA wymagają podania autora i licencji: pipeline pokazuje podpis w kadrze i wypisuje pełną listę
w `description.txt`, którą trzeba wkleić do opisu filmu. Skutki klauzuli „na tych samych warunkach" (BY-SA) dla
całego filmu nie są jednoznaczne; to nie jest porada prawna, więc tam, gdzie się da, wybieraj CC0 i CC BY.
Ryciny z prac naukowych: wyłącznie open access na CC BY lub CC0, z cytowaniem na karcie.
Tło wycina model `u2net` (Apache-2.0); domyślny model `rembg` ma licencję niekomercyjną i nie jest używany.
