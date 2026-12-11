# Źródła potwierdzają plan i poprawiają liczby

Claude powinien narysować prowadzącego od zera jako **rig w czystym SVG i React** (rig to „kukiełka”: postać pocięta na części połączone stawami, którymi steruje się liczbami) i liczyć każdy ruch wyłącznie z numeru klatki. Ponowne sprawdzenie na stronach źródłowych utrzymało ten wybór i całą architekturę, a zmieniło głównie liczby i kilka reguł. Mrugnięcie ma dokładnie 2 klatki zamykania, 1 zamkniętą i 3 otwierania przy 24 fps. Usta otwierają się 1–2 klatki przed dźwiękiem. Szczyt gestu trafia w akcentowaną sylabę, a nie przed nią. Tablica ust ma 8 kształtów (A–G i X), wspólnych dla Toon Boom Harmony i programu Rhubarb. Sprężyna Remotion po przekroczeniu tłumienia krytycznego przestaje reagować na dalsze zwiększanie tłumienia, a funkcje `getPointAtLength()` i `getTangentAtLength()` zwracają `null` poza końcem ścieżki. Po stronie YouTube potwierdziła się strefa bezpieczna 48/192/288/672 px (z szablonu Google dla reklam) oraz brak obowiązku oznaczania animacji. Zasada zarabiania nosi dziś nagłówek „Generic or Repetitive Content” i wprost dopuszcza serię ze stałymi postaciami, o ile każdy odcinek ma odrębną historię, temat lub pomysł. Nadal nieprzeczytane pozostają strony Adobe (helpx.adobe.com) i Animation Mentor, więc wszystko, co pochodziło stamtąd, zostało zdegradowane do wartości domyślnych do strojenia. Nic z tego raportu nie było uruchamiane ani renderowane, a opisanego przypadku agenta, który zbudował w Remotion pełny rig z lip-synciem (ruchem ust zgranym z głosem), nadal nie znaleziono. Test prowadzącego pozostaje więc prawdziwym eksperymentem.

## Co zmieniła weryfikacja

Tabela zbiera tylko te poprawki, które zmieniają plan, reguły albo testy. W całym raporcie stosowane są trzy oznaczenia. **Potwierdzone** znaczy: przeczytane na stronie źródłowej. **Skorygowane** znaczy: źródło mówi coś innego niż wcześniejszy raport (podane „było → jest”). **Domyślne** znaczy: wartość robocza bez źródła, do strojenia okiem.

| Temat | Było we wcześniejszym raporcie | Jest po weryfikacji | Skutek dla planu |
|---|---|---|---|
| Mrugnięcie zwykłe | 2 zamykanie / 0–1 zamknięte / 3 otwieranie; źródła sprzeczne co do tego, która połowa jest wolniejsza | **2 / 1 / 3 klatki przy 24 fps**; wersja 2 / 0 / 3 to mrugnięcie szybkie; zamykanie zawsze szybsze ([Bloop Animation](https://www.bloopanimation.com/blinking-animation/)) | Przy 30 fps: 2–3 / 1 / 4. Jedyne źródło odwrotnego kierunku (Animation Mentor) jest nieczytelne, więc spór uznajemy za rozstrzygnięty |
| Odstęp między mrugnięciami | 2–6 s, bez źródła | Fizjologia: **2–10 s**, średnio ok. 17 na minutę, rzadziej przy skupieniu ([Wikipedia: Blinking](https://en.wikipedia.org/wiki/Blinking)) | Planista mrugnięć losuje z zakresu 60–300 klatek |
| Skok wzroku | „2 klatki” kontra „3 klatki”, 80% drogi w pierwszej klatce | To ta sama rzecz liczona z pozą startową lub bez; **jedna klatka pośrednia przesunięta ku końcowi**; „80%” nie ma źródła ([Keith Lango](https://keithlango.blogspot.com/2005/12/saccadic-eye-movement.html)) | Klatka pośrednia na 70–90% drogi (wartość domyślna) |
| Główny ruch | „pozy co 3 klatki” | To były tylko pozy pośrednie obrotu głowy; ruch do akcentu trwa **7 klatek** (9 z obrotem głowy), uspokojenie **7 klatek**, zamach 4 ([School of Motion](https://www.schoolofmotion.com/blog/how-to-animate-character-takes)) | Przy 30 fps szablon dużej reakcji: 5 / 9 / 9 |
| Wyprzedzenie ust | 2 klatki albo 1/8 sekundy | **1–2 klatki przed dźwiękiem, i dotyczy otwarcia szczęki**; 1/8 s niepotwierdzone, strona zablokowana ([Pluralsight](https://www.pluralsight.com/resources/blog/software-development/proven-tips-animating-believable-lip-sync)) | Przesuwamy tylko otwarcia, o 2 klatki przy 30 fps |
| Szczyt gestu | Na sylabie akcentowanej „albo 1–2 klatki przed” | **Na sylabie akcentowanej**; średnie przesunięcie bliskie zeru przy bardzo dużym rozrzucie ([Bosker, streszczenie konferencyjne](https://www.uni-trier.de/fileadmin/fb2/DGF/AGs/AG01/DGfS2026_AG1_01_Bosker.pdf)) | Celujemy w środek samogłoski akcentowanej; wariant „przed” usunięty |
| Tablica ust | 9 rysunków (A–F plus G, H, X) | **8 kształtów A–G + X**, wspólnych dla Harmony i Rhubarba; H to opcja Rhubarba ([Toon Boom: About Lip-sync](https://docs.toonboom.com/help/harmony-24/premium/sound/about-lip-sync.html), [Rhubarb README](https://github.com/DanielSWolf/rhubarb-lip-sync/blob/master/README.adoc)) | Rysujemy 8 ust; Rhubarb uruchamiany bez kształtu H |
| Sprężyna Remotion | Ok. 16% przestrzelenia, szczyt ok. 11. klatki (wyliczenie) | **16,3% w 11. klatce** przy 30 fps; nowość: brak gałęzi „przetłumionej” w kodzie ([spring-utils.ts](https://github.com/remotion-dev/remotion/blob/main/packages/core/src/spring/spring-utils.ts)) | Tłumienie powyżej krytycznego nic nie zmienia; tempo sprężyny bez odbicia reguluje się sztywnością, masą albo `durationInFrames` |
| `@remotion/paths` | `getPointAtLength()` zawsze zwraca punkt | Od wersji 4.0.498 **zwraca `null`** poza końcem ścieżki; to samo `getTangentAtLength()` ([Remotion](https://www.remotion.dev/docs/paths/get-point-at-length)) | Kod riga obcina długość do `getLength()` albo obsługuje `null` |
| Rozmycie ruchu | `Trail` i `CameraMotionBlur` jako równorzędne opcje | Oba **„not recommended anymore”**; zalecany eksperymentalny `HtmlInCanvasMotionBlur` ([Remotion: Motion blur](https://www.remotion.dev/docs/motion-blur)) | Nadal odłożone; z Waszym własnym plikiem Chromium nietestowane |
| „Martwy bezruch” | Najwyżej 8–12 klatek | Żadne źródło nie podaje limitu; mocna poza trzymana 2 s jest uznawana za normalną, jeśli żyją oczy, oddech i elementy luźne ([Animworks](https://anim.works/?p=25924)) | Limit 8–12 klatek dotyczy tylko pełnego bezruchu całego obrazu postaci i jest wartością domyślną |
| Zasada YouTube | „Inauthentic content” | Sekcja nazywa się **„Generic or Repetitive Content”**; seria ze stałymi postaciami jest wprost dozwolona pod warunkiem odrębnej historii, tematu lub pomysłu w każdym filmie ([YouTube Help](https://support.google.com/youtube/answer/1311392?hl=en)) | Nowa reguła domowa i nowa bramka „odrębność odcinka” |
| Oznaczanie AI | Animacja nie wymaga oznaczenia | Potwierdzone; nowość: **muzyka z AI jest na liście rzeczy do oznaczenia**, a etykiet z metadanych C2PA nie da się zdjąć ([YouTube Help](https://support.google.com/youtube/answer/14328491?hl=en)) | Muzyka z biblioteki albo oznaczenie; kontrola metadanych przed wgraniem |
| Specyfikacja Shorts | Nie ustalono | Do 3 minut, kwadrat lub pion, maks. 1080p; **Short dłuższy niż minuta z roszczeniem praw autorskich jest blokowany globalnie** ([YouTube Help](https://support.google.com/youtube/answer/15424877?hl=en)) | Odcinki poniżej 60 s, zwłaszcza z materiałem archiwalnym |
| Strefa bezpieczna | 288/672/48/192 z serwisów trzecich, sprzeczne z innymi | **Potwierdzone w szablonie Google** (dla reklam): pole 840 × 960 px ([Google PDF](https://services.google.com/fh/files/helpcenter/ytadsafezones.pdf)) | Pole x 48–888, y 288–1248 wchodzi do pliku stylu jako stała |
| Filtry ffmpeg | Nazwy opcji niepotwierdzone | Domyślne: `freezedetect` −60 dB i 2 s; `blackdetect` 2,0 s; `scdet` próg 10 ([FFmpeg](https://ffmpeg.org/ffmpeg-filters.html)) | Domyślne czasy są za długie dla Shorts i trzeba je jawnie skrócić |
| South Park | Nie potwierdzono, czy animuje „na dwójkach” | **Potwierdzone: zmiana co 2 klatki przy 24 fps**; reguły „mrugnij, zanim powiesz” i „głowa obraca się przed ciałem” ([South Park Studios](https://southpark.cc.com/news/78zs1w/fan-question-do-you-hand-draw-every-scene), [Game Informer](https://gameinformer.com/b/features/archive/2016/10/21/the-secrets-behind-south-park-s-pain-staking-animation)) | Kolejność obrotu: mrugnięcie, głowa, ciało |
| Nadal nieczytelne | — | helpx.adobe.com, animationmentor.com, awn.com, design.tutsplus.com, rozdziały książek na oreilly.com, strony wideo YouTube | Wszystko, co stamtąd pochodziło, ma status „domyślne” |

## Co wiemy na pewno, a co nadal jest wnioskiem

Poprzednia edycja powstała, gdy sieć blokowała większość dokumentacji. Teraz badacze pobrali i przeczytali same strony, więc podział na poziomy zaufania wygląda inaczej.

**Poziom 1: przeczytane na stronie źródłowej.** Dokumentacja Remotion na żywej stronie (zgodna z tym, co wcześniej czytano z repozytorium dla wersji 4.0.549), dokumentacja Toon Boom Harmony 24, Spine, Rive, RubberHose i Duik, strony MDN i W3C o SVG, oficjalny podręcznik filtrów ffmpeg, strony pomocy YouTube i Google Ads, szablon stref bezpiecznych Google, strona Kurzgesagt, FAQ South Park Studios, artykuły instruktorskie z liczbami klatek (Bloop Animation, School of Motion, Pluralsight, Keith Lango, Escape Studios, Animworks) oraz badanie gestów z Frontiers in Psychology.

**Poziom 2: nieprzeczytane.** Strony Adobe Character Animator (helpx.adobe.com odpowiada „Access Denied”), Animation Mentor, AWN, Tuts+ i rozdziały książek na oreilly.com odrzucają automatyczne pobieranie; badacze nie próbowali tego obchodzić. Filmów YouTube (w tym „How to Make a Kurzgesagt Video in 1200 Hours” i materiałów TED-Ed) nie dało się odczytać. Książek Williamsa i Blaira nadal nikt nie miał w ręku, więc żadna liczba w tym raporcie nie jest im przypisana. Część źródeł z poprzedniej edycji nie była w tej rundzie sprawdzana ponownie: artykuły o kinematyce odwrotnej, prace Keyframer, LogoMotion i MoVer, opisy Lottie, flubber, vtracer. Są oznaczone w tekście słowami „bez ponownej weryfikacji”.

**Poziom 3: wnioski i wartości domyślne.** Tu nadal należą: wszystkie opóźnienia poszczególnych części ciała, procent przestrzelenia i długość uspokojenia, wyprzedzenie głowy przez oczy, parametry oddechu, długości faz gestu, wagi głębi przy obrocie głowy, cały kod oraz progi testów automatycznych. Przeliczenia z 24 na 30 fps (mnożenie przez 1,25) to arytmetyka badaczy, nie dane ze źródeł.

Weryfikacja nie wypełniła trzech luk. Nie ma pomiaru wydajności SVG w Waszym kontenerze. Nie ma oficjalnej strefy bezpiecznej dla zwykłych (niereklamowych) Shorts. Nie ma też jednoznacznego zdania YouTube o w pełni syntetycznym głosie lektora, który nie naśladuje żadnej prawdziwej osoby.

## Czysty SVG w React wygrywa, bo reszta wymaga WebGL albo ukrywa postać przed agentem

Remotion stawia jeden twardy warunek: każda klatka musi być czystą funkcją numeru klatki. Film renderuje się w kilku kartach przeglądarki naraz, karty nie dzielą stanu, a animacje działające niezależnie od `useCurrentFrame()` się rozsypują; jedyną dozwoloną losowością jest `random()` z ziarnem ([Remotion: Flickering](https://www.remotion.dev/docs/flickering)). Ta sama strona radzi unikać właściwości CSS `background-image` i `mask-image`, więc maski w rigu mają być elementami SVG, nie stylami CSS. Rig, w którym kąty stawów wylicza się z numeru klatki, spełnia te warunki z natury.

Drugi warunek stawia kontener. Remotion wymienia pakiety zależne od WebGL (rysowania przez kartę graficzną): `@remotion/effects`, `@remotion/three`, Skia i biblioteki map ([Remotion: WebGL](https://www.remotion.dev/docs/webgl)), a Wasz `PLAN.md` odnotowuje, że `@remotion/effects` daje u Was pusty obraz. Dla treści bez WebGL dokumentacja mówi, że najlepszy jest domyślny renderer, więc flagi `--gl` **nie należy ustawiać** ([Remotion: --gl](https://www.remotion.dev/docs/gl-options)). Lista efektów liczonych przez kartę graficzną, a więc wolnych bez niej, obejmuje `box-shadow`, gradienty CSS, `filter: blur()` i `filter: drop-shadow()`; Remotion radzi zastępować je gotowym obrazem ([Remotion: Performance](https://www.remotion.dev/docs/performance)).

| Opcja | Decyzja | Dlaczego | Status po weryfikacji |
|---|---|---|---|
| Czysty SVG + React, `interpolate()`, `spring()`, `Easing` | **Rdzeń** | Deterministyczne, bez WebGL, agent widzi i poprawia każdą część po nazwie | Potwierdzone ([spring()](https://www.remotion.dev/docs/spring), [Easing](https://www.remotion.dev/docs/easing)) |
| `@remotion/paths` | **Wybrane** | 21 funkcji, licencja MIT. Nowe względem wcześniejszej listy: `interpolatePaths()` (morfing przez kilka kształtów z opcją `posterize`), `cutPath()`, `centerPath()` ([paths](https://www.remotion.dev/docs/paths)) | Skorygowane: lista była niepełna, a `getPointAtLength()` i `getTangentAtLength()` zwracają `null` poza długością ścieżki |
| `@remotion/noise` | **Wybrane** | `noise2D/3D/4D(seed, …)` zwraca wartość od −1 do 1, powtarzalną dla tego samego ziarna; MIT ([noise](https://www.remotion.dev/docs/noise)) | Potwierdzone; pakiet nie jest jeszcze zainstalowany w projekcie |
| `@remotion/shapes` | Pomocniczo | 11 gotowych kształtów z funkcjami `make*()` zwracającymi ścieżkę; MIT ([shapes](https://www.remotion.dev/docs/shapes)) | Skorygowane: doszły Arrow, Callout, Heart, Spark; pakiet nie jest zainstalowany |
| `@remotion/animation-utils` | Pomocniczo | `makeTransform()` składa przekształcenia w jeden napis; MIT ([makeTransform](https://www.remotion.dev/docs/animation-utils/make-transform)) | Potwierdzone |
| Rhubarb Lip Sync | **Wybrane, gdy pojawi się głos** | Z pliku dźwiękowego daje listę kształtów ust z czasami; rozpoznawacz `pocketSphinx` tylko dla angielskiego, co pasuje do kanału ([Rhubarb README](https://github.com/DanielSWolf/rhubarb-lip-sync/blob/master/README.adoc)) | Potwierdzone; nieuruchomione u Was |
| `@remotion/rive` | Odrzucone | Jedyny komponent `<RemotionRiveCanvas>` odtwarza jedną liniową animację, dokumentacja nie wspomina o maszynach stanów ([RemotionRiveCanvas](https://www.remotion.dev/docs/rive/remotionrivecanvas)); darmowy plan Rive dodaje do eksportu planszę z logo ([Rive: Pricing](https://rive.app/docs/account-admin/pricing.md)) | Potwierdzone. Skorygowane ceny: Cadet było 9 USD → 17 USD miesięcznie albo 108 USD rocznie za stanowisko (stare kwoty to ceny roczne podzielone przez 12) |
| Spine | Odrzucone jako zależność, **przyjęte jako wzór modelu danych** | Środowiska uruchomieniowe wymagają licencji edytora dla każdego użytkownika ([Spine Runtimes License](https://esotericsoftware.com/spine-runtimes-license)) | Potwierdzone |
| `@remotion/gsap` | Odrzucone dla riga | Animuje tylko elementy DOM/SVG, nie liczby podawane do komponentów ([useGsapTimeline](https://www.remotion.dev/docs/gsap/use-gsap-timeline)) | Potwierdzone |
| `@remotion/lottie`, Skia, PixiJS, flubber, Motion Canvas, Theatre.js | Odrzucone | Uzasadnienia z poprzedniej edycji: „upieczona” oś czasu, WebGL, gęste wielokąty zamiast krzywych, osobny potok renderowania | Bez ponownej weryfikacji |
| Rozmycie ruchu | Odłożone | `HtmlInCanvasMotionBlur` zależy od eksperymentalnej funkcji Chrome; zdanie „Rendering always works” dotyczy przeglądarki dołączonej do Remotion, a Wy renderujecie własnym plikiem Chromium ([HtmlInCanvasMotionBlur](https://www.remotion.dev/docs/motion-blur/html-in-canvas-motion-blur)) | Skorygowane: `Trail` i `CameraMotionBlur` nie są już zalecane |
| Filtry SVG na żywo, `filter: blur()`, `drop-shadow()` na postaci | Unikać | Liczone programowo w każdej klatce | Potwierdzone |

Jedyny znaleziony przykład „z pierwszej ręki” to dwa pliki instrukcji dla agentów w projekcie OpenMontage. Opisują rig SVG jako pakiet danych: części z jawnym numerem warstwy i rodzicem, stawy z osią obrotu i limitem kąta (głowa od −20 do 20 stopni, ręka od −70 do 95), usta jako osobne zasoby ([OpenMontage: character-rigging](https://github.com/calesthio/OpenMontage/blob/main/.agents/skills/character-rigging/SKILL.md)). Ten projekt animuje jednak biblioteką GSAP, a nie w Remotion, i nie opisuje ani lip-syncu, ani obrotu głowy. Potwierdza kształt danych, ale nie dowodzi, że całość się uda.

Licencja: Remotion jest darmowy dla osób fizycznych i firm do 3 osób, także komercyjnie ([Remotion: License](https://www.remotion.dev/docs/license/pricing)). Nowa informacja: w Remotion 5.0 do limitu będą wliczani także podwykonawcy, freelancerzy i założyciele ([zmiany w 5.0](https://www.remotion.dev/docs/license/5-0-changes)). Czy Wasz kanał się mieści, zależy od formy działalności, której tu nie ustalano.

## Rig to kości, sloty i wymienne rysunki, odrysowane ręcznie z PNG

### Wierność wzorcowi: odrysować część po części

Dokumentacja Harmony definiuje rig jako szablon oparty na modelu postaci, w którym wszystkie ruchome części są rozbite na osobne warstwy ułożone w hierarchię, i ostrzega przed typowym błędem: odrysowaniem części tylko tak, jak widać ją na modelu. Części muszą być kompletne i nachodzić na siebie ([Toon Boom: Character Breakdown](https://docs.toonboom.com/help/harmony-24/premium/rigging/about-character-breakdown.html)). Dla Waszego chłopca oznacza to, że Claude dorysowuje to, czego na płaskich PNG nie widać: górę ramienia pod kurtką, szyję pod kołnierzem, czoło pod goglami.

Rekomendacja z poprzedniej edycji pozostaje bez zmian i nadal jest wnioskiem badaczy. Obszar roboczy SVG ma wymiary wzorcowego PNG. Paleta, grubość obrysu i proporcje są mierzone automatycznie. Każda część jest kodowana ręcznie z małą liczbą punktów. Wierność sprawdza pętla: render pozy neutralnej, nałożenie 50% na PNG, obraz różnicy, poprawka największej rozbieżności. Bramką pozostaje Wasze „tak, to ten sam chłopiec”.

Weryfikacja doprecyzowała dwa szczegóły SVG ważne przy grubym granatowym obrysie. Po pierwsze, `paint-order="stroke"` maluje obrys pod wypełnieniem ([MDN: paint-order](https://developer.mozilla.org/en-US/docs/Web/SVG/Reference/Attribute/paint-order)). Wypełnienie zakrywa wtedy wewnętrzną połowę linii, więc żeby zachować grubość z PNG, `strokeWidth` trzeba podwoić (to wniosek badaczy z zasady działania, do sprawdzenia na pierwszej klatce). Po drugie, `vector-effect="non-scaling-stroke"` utrzymuje stałą grubość linii przy skalowaniu części ([MDN: vector-effect](https://developer.mozilla.org/en-US/docs/Web/SVG/Reference/Attribute/vector-effect)), co chroni obrys przy zgniataniu i rozciąganiu.

### Model danych: kości osobno, kolejność rysowania osobno

Harmony zaleca hierarchię: tułów, szyja, głowa; ręce przypięte do tułowia, nogi do bioder; przedramię jest dzieckiem ramienia, dłoń dzieckiem przedramienia; nad wszystkim „master peg”, czyli uchwyt całej postaci, z osią najlepiej między stopami ([Toon Boom: How to Rig a Cut-out Character](https://docs.toonboom.com/help/harmony-24/premium/getting-started/character-building.html), [About Pivots](https://docs.toonboom.com/help/harmony-24/premium/rigging/about-pivot.html)). Oś obrotu każdej części leży dokładnie w środku stawu. To potwierdza drzewo z poprzedniej edycji:

```
Korzeń (pozycja, skala, odbicie lustrzane; oś między stopami)
└─ Biodra                      ← nogi wiszą tutaj, więc pochylenie tułowia nie ciągnie stóp
   ├─ Noga dalsza:  udo → łydka → stopa
   ├─ Tułów (oś w talii)
   │  ├─ Ręka dalsza:  ramię → przedramię → dłoń (wymienna)
   │  ├─ Szyja → Głowa (oś u podstawy czaszki)
   │  │     ├─ Płaszczyzna twarzy: oczy, brwi, nos, usta
   │  │     └─ Gogle, uszy
   │  └─ Ręka bliższa: ramię → przedramię → dłoń (wymienna)
   └─ Noga bliższa: udo → łydka → stopa
```

Rozdzielenie „co czym porusza” od „co jest na wierzchu” było wcześniej wnioskiem badaczy. Teraz ma dwa źródła. Harmony pozwala przesunąć warstwę w głąb, żeby na przykład dłoń pojawiła się przed ramieniem bez psucia hierarchii ([About Z Nudging](https://docs.toonboom.com/help/harmony-24/premium/rigging/about-z-nudge.html)). Spine robi to systemowo: kości tworzą drzewo przekształceń, a **sloty** tworzą osobną, płaską listę kolejności rysowania; do slotu przypina się to, co akurat ma być widoczne ([Spine: Basic concepts](https://en.esotericsoftware.com/spine-basic-concepts), [Slots](https://en.esotericsoftware.com/spine-slots)). Rekomendacja badaczy: przejąć ten model wprost. Rig to trzy tablice danych: `bones` (rodzic, oś, kąt, skala, długość, dozwolony zakres kąta), `slots` w kolejności od tyłu do przodu (która kość, który rysunek aktualnie) i `attachments`, czyli fragmenty SVG przypisane do slotów. Kod liczy pozycje kości od korzenia w dół (to kinematyka prosta, FK), a potem rysuje sloty po kolei. Dalsza ręka jest wtedy za tułowiem, choć tułów nią porusza.

### Stawy i ręce

Klasyczny staw w Harmony to półkoliste nachodzenie części z osią w środku; dokumentacja uczciwie podaje jego wadę: przy zbyt dużym zgięciu pojawia się szpara ([Classical Articulations](https://docs.toonboom.com/help/harmony-24/premium/rigging/create-classical-articulation.html)). Lepszy jest „auto-patch”: obie części rysuje się z pełnym obrysem, a na staw nakłada samo wypełnienie górnej części ([Auto-Patch](https://docs.toonboom.com/help/harmony-24/premium/rigging/about-auto-patch-articulation.html)). W SVG to dokładnie rysowanie w dwóch przejściach zalecane w poprzedniej edycji: najpierw wszystkie części kończyny z grubą granatową linią, potem te same części samym wypełnieniem. Stara strona „Patch Articulation” z Harmony 12.2 już nie istnieje, więc podstawą jest teraz auto-patch.

Ręce prowadzącego mają być sterowane pozycją dłoni. Służy do tego kinematyka odwrotna (IK): podajesz, gdzie ma być dłoń, a kod wylicza kąty barku i łokcia. Dokumentacja Duik potwierdza, że w 2D z dwoma stawami są dokładnie dwa rozwiązania (łokieć po jednej albo drugiej stronie) ([Duik: Kinematics](https://duik.org/guide/Angela/guide/constraints/kinematics.html)), a Spine, że trzech i więcej kości się w ten sposób nie rozwiązuje ([Spine: IK constraints](https://en.esotericsoftware.com/spine-ik-constraints)). Sam wzór z twierdzenia cosinusów pochodzi z artykułów, których w tej rundzie nie sprawdzano ponownie ([Ryan Juckett](https://www.ryanjuckett.com/analytic-two-bone-ik-in-2d/)). Z dokumentacji trzech narzędzi wynika wspólny, mały zestaw parametrów kończyny, który warto mieć od początku:

| Parametr w kodzie | Co robi | Odpowiednik w narzędziach | Status |
|---|---|---|---|
| `bend` od −1 do 1 | Strona i głębokość zgięcia łokcia; wartości pośrednie udają skrót perspektywiczny | Duik „Side”, RubberHose „Direction” ([RubberHose](https://battleaxe.co/rubberhose/docs/controls)) | Skorygowane: było przełącznik góra/dół → jest wartość ciągła |
| `softness` | Łagodzi „strzał” ręki przy prostowaniu | Spine „Softness”, RubberHose „Realism” | Skorygowane: „Realism” to miękkość prostowania, a nie skrót perspektywiczny, jak sądzono |
| `roundness` od 0 do 1 | Ostry łokieć albo łagodny łuk („gumowy wąż”) | RubberHose „Roundness” | Skorygowane: dawniej „Bend Radius” |
| `autoStretch` | Wydłuża rękę, gdy cel jest za daleko | Duik „Auto-Stretch”, Spine „Stretch” | Potwierdzone |
| Limit kąta na staw | Blokuje niemożliwe pozy | OpenMontage `rotation: [min, max]` | Potwierdzone jako praktyka |

Spine podaje też gotową definicję miękkości: spowalnianie zaczyna się, gdy cel jest bliżej niż `softness` od maksymalnego zasięgu, a pełny wyprost następuje dopiero o tyle samo poza nim. Kod IK pozostaje własnym, nieprzetestowanym kodem badaczy i wymaga testów jednostkowych.

Dłonie w koralowych rękawicach jako **zestaw wymiennych rysunków** przestały być tylko wnioskiem. Harmony pisze wprost, że palców zwykle się nie rozdziela, a cała dłoń to jedna warstwa z bankiem gotowych dłoni, co daje „mniej mechaniczny efekt” ([Character Breakdown](https://docs.toonboom.com/help/harmony-24/premium/rigging/about-character-breakdown.html)).

### Twarz: oczy, gogle, obrót głowy

Harmony dzieli oko na trzy warstwy: gałkę, źrenicę i powiekę; powieka służy do mrugania i do przycinania źrenicy przy krawędzi ([Character Breakdown](https://docs.toonboom.com/help/harmony-24/premium/rigging/about-character-breakdown.html)). To zastępuje wcześniejsze, niezweryfikowane odwołanie do Adobe. Przy przycinaniu w SVG trzeba pamiętać, że `clipPath` bierze pod uwagę samą geometrię i **ignoruje obrys** ([W3C CSS Masking](https://www.w3.org/TR/css-masking-1/)). Źrenica przycięta do białka trzyma się więc krawędzi wypełnienia, a granatowy kontur oka trzeba narysować jeszcze raz na wierzchu. Tezy, że `clipPath` jest tańszy od `mask`, żadne źródło nie mierzy; to rozsądny domysł do sprawdzenia lokalnie.

Identyfikatory masek muszą być unikalne dla każdej kopii postaci. React dokumentuje `useId()` tylko dla atrybutów dostępności ([React: useId](https://react.dev/reference/react/useId)), a znaków, jakie generuje, źródło nie pokazuje. Bezpieczniej więc budować identyfikatory z jawnej właściwości `rigId` albo najpierw sprawdzić na jednej klatce, że odwołania `url(#…)` działają.

Obrót głowy ma teraz mocniejsze oparcie. „Master Controller” w Harmony tworzy suwak lub punkt 2D, który miesza pozy kluczowe; wystarczą kąty takie jak 0°, 45° i 90°, a pośrednie powstają same ([Grid Wizard](https://docs.toonboom.com/help/harmony-24/premium/master-controller/about-grid-wizard.html)). Warunek jest twardy: wszystkie pozy muszą używać tych samych warstw i rysunków, a różnić się tylko przekształceniami ([Slider Wizard](https://docs.toonboom.com/help/harmony-24/premium/master-controller/about-slider-wizard.html)). W kodzie znaczy to to samo co wymóg `interpolatePaths()`: ścieżki muszą mieć zgodne polecenia początku i zamknięcia ([interpolatePaths](https://www.remotion.dev/docs/paths/interpolate-paths)). Wszystko, czego nie da się tak zmieszać, trzeba podmienić skokowo. Rive opisuje ten sam pomysł jako „Joystick”: jedna wartość 2D przewija dwie osie czasu póz ([Rive: Joysticks](https://rive.app/docs/editor/manipulating-shapes/joysticks.md)).

Praktyczna rekomendacja pozostaje „fałszywym 3D”: głowa dostaje dwa parametry od −1 do 1, a elementy twarzy przesuwają się proporcjonalnie do tego, jak bardzo „wystają”. Wagi (nos ok. 1,0; usta 0,85; oczy i brwi 0,8; uszy od −0,3 do −0,5) są nadal wartościami domyślnymi bez źródła. Gogle pozostają sprzymierzeńcem, bo duży element przesuwający się po czole mocno sprzedaje obrót. Zakres to mniej więcej widok 3/4.

### Usta: 8 rysunków A–G i X

Dokumentacja Harmony nazywa swoją tablicę „standardową tablicą ust w branży”: A (m, b, p), B (s, d, k, t i podobne), C (e, a), D (szerokie A, E), E (o), F (u, oo), G (f, ph), X (cisza). Litery są tylko identyfikatorami, a program jedynie wpisuje literę w każdą klatkę; rysunki muszą już istnieć i nazywać się tymi literami ([Toon Boom: About Lip-sync](https://docs.toonboom.com/help/harmony-24/premium/sound/about-lip-sync.html)). Rhubarb opisuje ten sam zestaw, wywodzący się ze studia Hanna-Barbera: sześć podstawowych kształtów A–F oraz opcjonalne G (zęby na wardze), H (długie „L”) i X (spoczynek). Zwraca czasy w sekundach z dokładnością 0,01 s, a opcja `--extendedShapes` wybiera, których dodatkowych kształtów użyć ([Rhubarb README](https://github.com/DanielSWolf/rhubarb-lip-sync/blob/master/README.adoc)).

Rekomendacja po korekcie: **8 rysunków ust nazwanych A, B, C, D, E, F, G, X**, podmienianych skokowo, a Rhubarb uruchamiany z `--extendedShapes GX` i z tekstem kwestii podanym przez `--dialogFile`. Kształt H można dodać później, jeśli test pokaże, że „L” wygląda źle. Dwie zasady z materiałów szkoleniowych Toon Boom wchodzą do riga. Zęby są sztywne i nie zmieniają kształtu między ustami. Tablica ust jest ściągawką, nie nakazem, bo ludzie „rozmazują” frazy i nie trzeba animować każdej litery ([Toon Boom Learn](https://learn.toonboom.com/modules/lip-sync-animation1/topic/phrasing-and-lip-syncing)). Toon Boom każe też rysować tablicę ust na głowie w widoku 3/4 ([Toon Boom Learn: mouth chart](https://learn.toonboom.com/modules/lip-sync-animation1/topic/activity-1-creating-a-mouth-chart)); jeśli prowadzący mówi także na wprost, potrzebny będzie drugi komplet (to rozszerzenie badaczy).

Przykład z dokumentacji Rhubarba zawiera kształt trwający 0,04 s, czyli około jednej klatki. Surowy wynik wymaga więc obróbki: wymuszenia minimalnego czasu kształtu i zakazu gubienia A (zamknięte usta) oraz G. Zestawu ust Adobe Character Animator (11 dźwiękowych i 3 nieme) nie udało się potwierdzić i plan od niego nie zależy.

## Mało ruchu, ale ostrego: liczby dla 30 fps po weryfikacji

### Skąd bierze się „tani” wygląd

Najlepiej udokumentowana diagnoza brzmi: przytrzymanie umiera, gdy wszystko zamiera jednocześnie, czyli głowa, dłonie, klatka i palce blokują się w tej samej chwili, podczas gdy prawdziwe ciało oddycha, a oczy skaczą ([Animworks: Art of the Hold](https://anim.works/?p=25924)). To samo źródło mówi, że słaba poza trzymana dwie sekundy to niezręczne zamrożenie, a mocna poza trzymana dwie sekundy to wyraziste stwierdzenie. O jakości decyduje więc siła pozy i to, co dzieje się w trakcie trzymania, a nie sam czas bezruchu.

Źródła opisują trzy rodzaje żywego przytrzymania. W pierwszym postać dochodzi do pozy odrobinę przed skrajnym kształtem i dopełza do niego pod koniec. W drugim dochodzi do skrajności i lekko się rozluźnia, a klatka piersiowa i barki unoszą się z oddechem. W trzecim ciało stoi, a ruch niosą elementy luźne i oczy ([Animworks](https://anim.works/?p=25924)). Wszystkie trzy da się zapisać jako dane.

Drugi filar to mały, surowy zestaw reguł. Animator South Parku mówi o „bardzo ograniczonym zestawie zasad”, takich jak mrugnięcie przed kwestią i obrót głowy przed ciałem ([Game Informer](https://gameinformer.com/b/features/archive/2016/10/21/the-secrets-behind-south-park-s-pain-staking-animation)). Kurzgesagt na własnej stronie potwierdza, że głos lektora wyznacza czas dla animatorów ([Kurzgesagt](https://kurzgesagt.org/youtube/)). Cytat o tym, że każdy ruch jest u nich ustawiany ręcznie, pochodzi z filmu, którego nie dało się odczytać; wypada z raportu jako niepotwierdzony.

### Tabela czasów

Źródła podają klatki dla 24 fps. Kolumna „30 fps” to przeliczenie badaczy (mnożenie przez 1,25).

| Akcja | Źródło (24 fps) | Wartość robocza przy 30 fps | Status |
|---|---|---|---|
| Mrugnięcie zwykłe | 2 zamykanie / 1 zamknięte / 3 otwieranie ([Bloop](https://www.bloopanimation.com/blinking-animation/)) | 2–3 / 1 / 4 (7–8 klatek) | Skorygowane: było 2 / 1–2 / 3–4 |
| Mrugnięcie szybkie (niepokój, złość) | 2 / 0 / 3 ([Bloop](https://www.bloopanimation.com/blinking-animation/)) | 2 / 0 / 3–4 | Potwierdzone (nowy wariant) |
| Mrugnięcie długie (zmiana myśli, długi obrót głowy) | 3 / 2 / 4 ([Bloop](https://www.bloopanimation.com/blinking-animation/)) | 4 / 2–3 / 5 | Potwierdzone |
| Odstęp między mrugnięciami | fizjologia: 2–10 s ([Wikipedia](https://en.wikipedia.org/wiki/Blinking)) | losowo co 60–300 klatek; wymuszone przed kwestią i przy obrocie głowy | Skorygowane: było 60–180 |
| Mikroskok wzroku | 1–2 klatki, rzadko 3; bez klatek pośrednich albo z jedną ([Escape Studios](https://escapestudiosanimation.blogspot.com/2020/02/how-to-animate-eye-darts.html), [Animation Apprentice](https://www.animationapprentice.org/blog/how-to-animate-eye-darts.html)) | poza startowa, 1 klatka pośrednia na 70–90% drogi, poza końcowa; skokowo | Potwierdzone; ułamek drogi to wartość domyślna |
| Zmiana celu spojrzenia | 3–4 klatki ([Bloop](https://www.bloopanimation.com/blinking-animation/)) | 4–5 klatek | Potwierdzone |
| Postój oczu między skokami | brak źródła | 8–40 klatek, losowo z ziarnem | Domyślne |
| Zamach (antycypacja) | 4 klatki; 6 przed ruchem „na pstryk” ([School of Motion](https://www.schoolofmotion.com/blog/how-to-animate-character-takes)) | 5 klatek; 8 przed pstryknięciem | Potwierdzone; amplituda 10–25% to wartość domyślna |
| Ruch do akcentu (duża reakcja) | 7 klatek; 9 z obrotem głowy; 1 klatka w wariancie „na pstryk” ([School of Motion](https://www.schoolofmotion.com/blog/how-to-animate-character-takes)) | 9 klatek; ok. 11 z obrotem głowy | Skorygowane: było „pozy co 3 klatki” |
| Zwykły gest | brak źródła (liczby School of Motion dotyczą największej reakcji) | 4–8 klatek ostry, 8–12 zwykły | Domyślne |
| Przestrzelenie celu | brak liczby; w przepisie School of Motion akcent sam jest przestrzeleniem, z którego postać wraca | 5–15% poza cel jako jawna poza skrajna | Domyślne |
| Uspokojenie | 7 klatek ([School of Motion](https://www.schoolofmotion.com/blog/how-to-animate-character-takes)) | 9 klatek dla ciała; 6–10 dla lekkich części | Potwierdzone dla ciała; reszta domyślna |
| Obrót głowy | pozy pośrednie co 3 klatki, mrugnięcie prawie zawsze ([School of Motion](https://www.schoolofmotion.com/blog/how-to-animate-character-takes), [Bloop](https://www.bloopanimation.com/blinking-animation/)) | ok. 11 klatek, dwie pozy pośrednie co ok. 4 klatki, mrugnięcie 2–3 / 1 / 4 w środku | Skorygowane: było 8–12; wolny obrót 24–30 klatek i łuk w dół 2–4% pozostają domyślne |
| Trzymanie pozy | mocna poza 2 s jest w porządku, jeśli coś żyje ([Animworks](https://anim.works/?p=25924)) | ciało może stać do ok. 60 klatek; pełny bezruch wszystkiego najwyżej 8–12 klatek | Skorygowane (limit złagodzony); 8–12 to wartość domyślna |
| Usta względem dźwięku | otwarcie szczęki 1–2 klatki wcześniej ([Pluralsight](https://www.pluralsight.com/resources/blog/software-development/proven-tips-animating-believable-lip-sync)) | otwarcia 2 klatki wcześniej | Potwierdzone; 1/8 s odrzucone jako niepotwierdzone |
| Minimalny czas kształtu ust | „B” trzymane 2 klatki; zamkniętych B, M, P nie wolno pomijać ([Pluralsight](https://www.pluralsight.com/resources/blog/software-development/proven-tips-animating-believable-lip-sync)) | min. 2 klatki, 3 dla zamkniętych; nie każda sylaba dostaje kształt | Potwierdzone |

Budżet ujęcia 2-sekundowego z poprzedniej edycji (około jednej trzeciej ruchu i dwóch trzecich trzymania) nie ma źródła i pozostaje orientacją.

### Kolejność ruchu części

Źródła potwierdzają zasadę i kolejność, ale nie liczby. Części ruszają i zatrzymują się w różnych momentach; biodra zwykle prowadzą, potem klatka, potem głowa ([Thread Reader: OVERLAP](https://threadreaderapp.com/thread/1036999704096124929.html)). Przy obrocie jest odwrotnie: głowa przed ciałem ([Game Informer](https://gameinformer.com/b/features/archive/2016/10/21/the-secrets-behind-south-park-s-pain-staking-animation)). Luźne części dochodzą „kilka klatek” później ([Wikipedia: Twelve basic principles](https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation)). Ta sama strona potwierdza, że Johnston i Thomas ostrzegali przed „bliźniakami”, czyli postacią o lustrzanych połowach.

| Część | Opóźnienie przy 30 fps | Status |
|---|---|---|
| Kolejność przy ruchu ciała: biodra → klatka → głowa | — | Potwierdzone |
| Kolejność przy obrocie: mrugnięcie → głowa → ciało | — | Potwierdzone (złożenie dwóch reguł) |
| Tułów 1, ramię 1–2, głowa 2–3, przedramię 3, dłoń 4–5 klatek | jak obok | Domyślne |
| Luźne elementy (pasek gogli, kołnierz) | 4–8 klatek na sprężynie | Domyślne |
| Oczy wyprzedzają głowę | 2–4 klatki | Domyślne: żadne czytelne źródło tego nie podaje |
| Cały rozrzut jednej zmiany pozy | 4–8 klatek | Domyślne |
| Druga ręka: +2–3 klatki, 85–90% amplitudy | jak obok | Domyślne (sama zasada potwierdzona) |

W kodzie nadal wystarcza `tor(f − opóźnienie)`, co pozostaje czystą funkcją klatki.

### Sprężyny: czego naprawdę słucha `spring()`

Domyślne ustawienia `spring()` to masa 1, tłumienie 10, sztywność 100 i brak obcinania przestrzelenia ([Remotion: spring()](https://www.remotion.dev/docs/spring)). Kod źródłowy liczy współczynnik tłumienia jako tłumienie podzielone przez podwojony pierwiastek z iloczynu sztywności i masy. Poniżej wartości 1 używa wzoru z drganiami, a od 1 w górę zawsze wzoru „krytycznego”, bo osobnej gałęzi dla większego tłumienia nie ma ([spring-utils.ts](https://github.com/remotion-dev/remotion/blob/main/packages/core/src/spring/spring-utils.ts)). Stąd najważniejsze odkrycie tej rundy: przy sztywności 100 tłumienie 20, 50 i 200 dają **identyczną krzywą**. Kto chce wolniejszego ruchu bez odbicia, zmienia sztywność, masę albo `durationInFrames` (rozciąga krzywą do zadanej liczby klatek), a nie tłumienie. Kontrola rachunku: wyliczone 23 klatki dla tłumienia 200 zgadzają się z przykładem w dokumentacji `measureSpring()` ([Remotion: measureSpring](https://www.remotion.dev/docs/measure-spring)).

Tabela to wyliczenia ze wzoru w kodzie Remotion przy 30 fps; pierwsze cztery wiersze pochodzą z notatek weryfikacyjnych, pozostałe przeliczono tym samym wzorem na potrzeby tej edycji. Przypisanie do części ciała jest rekomendacją, bo żadne źródło instruktorskie nie wiąże tłumienia z częścią ciała.

| Sztywność | Tłumienie | Przestrzelenie | Szczyt (klatka) | Spokój od klatki | Do czego | Status |
|---|---|---|---|---|---|---|
| 100 | 10 (domyślne) | 16,3% | 11 | 28 | Nie używać na ciele | Potwierdzone wzorem ze źródła |
| 100 | 12 | 9,5% | 12 | 28 | — | Wyliczone |
| 100 | 15 | 2,8% | 14 | 22 | — | Wyliczone |
| 100 | 20 i więcej | 0% | — | 23 | Kamera, plansze (wolno) | Wyliczone; każda wartość ≥ 20 daje to samo |
| 180 | 16 | 9,6% | 9 | 21 | Kreskówkowa ręka | Skorygowane: było 9,5% |
| 300 | 21 | 9,1% | 7 | 16 | Ostry gest, dłoń | Skorygowane: było 9,5% |
| 300 | 24 | 4,7% | 8 | 13 | Głowa, tułów | Skorygowane: było 4,6% |
| 300 | 28 | 1,3% | 9 | 13 | Subtelny ruch | Skorygowane: było 1,5%, szczyt ok. 10 |
| 300 | 35 i więcej | 0% | — | 13 | Kamera, napisy (szybko) | Wyliczone; każda wartość ≥ 35 daje to samo |

Dla luźnych elementów (pasek gogli, kołnierz) badacze wskazują wygodniejszy opis sprężyny: przez „czas połowicznego dojścia” i współczynnik tłumienia, z dokładnymi wzorami dla dowolnego kroku czasu ([The Orange Duck](https://theorangeduck.com/page/spring-roll-call)). Pozwala to stroić osobno szybkość uspokojenia i sprężystość. Stała przestrzelenia 1,70158 i gotowe krzywe Béziera z poprzedniej edycji nie zostały sprawdzone ponownie i mają status domyślnych.

Przepis School of Motion podpowiada jeszcze jedno: przestrzelenie lepiej modelować jako jawną pozę skrajną, z której postać wraca w 7 klatek, niż wyłącznie sprężyną. Agent ma wtedy pełną kontrolę nad tym, jak wygląda najdalszy punkt ruchu.

### „Na dwójkach”

South Park Studios pisze wprost, że postacie i rekwizyty są przesuwane co 2 klatki przy 24 klatkach na sekundę, „jak w większości seriali animowanych” ([South Park Studios](https://southpark.cc.com/news/78zs1w/fan-question-do-you-hand-draw-every-scene)). Ogólna zasada: zwykłe ruchy „na dwójkach” (jeden rysunek na dwie klatki), bardzo szybkie „na jedynkach”, a przesuw kamery zawsze co klatkę ([Wikipedia: Inbetweening](https://en.wikipedia.org/wiki/Inbetweening)). Przy 30 fps nie da się równo trafić w 12 póz na sekundę; najbliższe są 15 póz (trzymanie 2 klatek) albo 10 póz (trzymanie 3 klatek). Remotion ma do tego opcję `posterize` w funkcjach interpolujących. To nadal eksperyment na czas po teście prowadzącego: pozy postaci skokowo, a kamera, napisy i usta co klatkę.

### Warstwa życia i gesty zgrane z mową

Oddech w źródłach to „subtelny ruch klatki piersiowej”, za którym lekko dryfują barki ([Animworks](https://anim.works/?p=25924)). Liczby z poprzedniej edycji (cykl ok. 4 s, wdech 40% i wydech 60%, klatka o ok. 2% w pionie, dryf głowy 1–2 stopnie z szumu, przeniesienie ciężaru co 3–6 s) pozostają wartościami domyślnymi bez źródła.

Gesty mają teraz podstawę w przeczytanym badaniu. W 20 minutach wykładu z 1334 gestami **83,1% uderzeń gestu nakładało się na sylabę akcentowaną**; jednocześnie wiele akcentów nie miało żadnego gestu ([Shattuck-Hufnagel i Ren 2018](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2018.01514/full)). Streszczenie literatury mówi, że szczyt gestu średnio trafia w szczyt intonacji sylaby akcentowanej, ale rozrzut między mówcami przekracza 400 ms ([Bosker](https://www.uni-trier.de/fileadmin/fb2/DGF/AGs/AG01/DGfS2026_AG1_01_Bosker.pdf)). Badanie kiwnięć głową dodaje, że przedział wyrazistości gestu zaczyna się od początku akcentowanego słowa ([Esteve-Gibert i in. 2017](https://repositori.upf.edu/server/api/core/bitstreams/35c60503-71f3-45ff-acb1-115509e6309b/content)).

Reguła do kodu po korekcie: szczyt uderzenia ustawić na środek samogłoski akcentowanej w podkreślanym słowie (czas z wyrównania mowy), przygotowanie zacząć nie wcześniej niż z początkiem tego słowa, a gest dawać tylko na wybrane akcenty. Przesunięcie o klatkę lub dwie w dowolną stronę jest nieszkodliwe. Długości faz (uderzenie 3–5 klatek, przytrzymanie do końca frazy, powrót 8–12 klatek) pozostają domyślne. Wcześniejsze „przygotowanie 5–8 klatek przed słowem” koliduje z nowym ustaleniem i zostaje zastąpione startem razem ze słowem. Zasada, by nie wracać do pozy spoczynkowej po każdym geście, oraz dziesięciopozycyjny słownik gestów pozostają rekomendacją badaczy.

## Praca etapami z bramkami: tanie poprawki przed drogimi

### Kolejność etapów i dokumenty postaci

Kurzgesagt opisuje u siebie pięć faz: badania, scenariusz, ilustracja, lektor i animacja, muzyka z dźwiękiem. Do każdego filmu powstaje arkusz źródeł, scenariusz przechodzi około tuzina wersji, a głos lektora daje czas animatorom ([Kurzgesagt](https://kurzgesagt.org/youtube/)). Liczba 1200 godzin na film jest znana tylko z relacji o ich nagraniu ([kottke.org](https://kottke.org/20/02/how-to-make-a-kurzgesagt-video-in-just-1200-hours)). W TED-Ed scenariusz ma 800–900 słów, przechodzi sprawdzenie faktów, a dopiero potem dostaje lektora i animatora; od zgłoszenia do publikacji mijają co najmniej cztery miesiące. Autorzy dostają też wskazówkę, by obraz zastępował część słów ([EdSurge](https://www.edsurge.com/news/2018-08-16-behind-the-scenes-of-ted-ed-s-wildly-popular-youtube-channel-for-students)). Reżyser jednego z filmów TED-Ed opisuje pracę nad postacią jako miniatury, potem patyczaki, potem gotowe pozy ([TED Blog](https://www.ted.com/blog/the-making-of-ted-eds-first-360-animation/)).

Dla Was wynikają z tego trzy rzeczy. Długości ujęć z prowadzącym powinny wynikać z czasów słów. Pozy powinny być zatwierdzane jako nieruchome klatki, zanim agent połączy je ruchem. W scenariuszu Shorta należy wycinać każde zdanie, które obraz już mówi.

Arkusz postaci w kodzie pozostaje rekomendacją badaczy: plik stałych stylu oraz kompozycje Remotion renderujące „stykówki” (plansze ze wszystkimi minami, ustami, pozami, także jako czarne sylwetki), które po Waszej akceptacji stają się obrazami wzorcowymi do porównań piksel po pikselu. Z materiałów Toon Boom badacze wyprowadzili cztery sprawdzenia zgodności z modelem. Każdy rysunek ust istnieje i nazywa się swoją literą. Zęby mają tę samą geometrię we wszystkich ustach. Kluczowe punkty twarzy leżą na tych samych poziomych liniach pomocniczych w każdym widoku. Kolory pochodzą wyłącznie z nazwanych próbek ([Toon Boom Learn](https://learn.toonboom.com/modules/lip-sync-animation1/topic/mouth-charts)). Lista jest wyprowadzona z kilku stron, a nie cytowana jako gotowa norma. Definicja „off-model” i standard pięciu widoków obrotu pozostają niepotwierdzone u źródła.

### Samokontrola agenta i filtry ffmpeg z właściwymi ustawieniami

Wnioski o sprawdzeniach programowych z prac MoVer i LogoMotion (pętla poprawek podnosi odsetek poprawnych animacji; oglądanie tylko ostatniej klatki przepuszcza błędy w środku ruchu) nie były sprawdzane ponownie i pozostają bez zmian ([MoVer](https://arxiv.org/abs/2502.13372), [LogoMotion](https://arxiv.org/html/2405.07065v2)). Agent sprawdza geometrię liczbowo i ogląda kilka klatek z każdego ruchu.

Nowością są potwierdzone nazwy i wartości domyślne filtrów ffmpeg ([FFmpeg Filters](https://ffmpeg.org/ffmpeg-filters.html)). Ustawienia proponowane dla Shorta to punkt startowy badaczy, do kalibracji na Waszym materiale i do potwierdzenia poleceniem `ffmpeg -h filter=<nazwa>` na zainstalowanej wersji.

| Filtr | Co wykrywa | Wartości domyślne (potwierdzone) | Proponowane dla Shorta 30 fps (domyślne badaczy) |
|---|---|---|---|
| `freezedetect` | Zamrożony obraz | szum −60 dB, czas 2 s | `n=-60dB:d=0.7`, minus zaplanowane przytrzymania z listy ujęć |
| `blackdetect` | Czarne klatki | min. czas **2,0 s** (było: zakładano 0,5 s), próg piksela 0,10, udział 0,98 | `d=0.03`, czyli jedna klatka |
| `scdet` | Cięcia | próg 10, dobre wartości 8–14 | `t=10`; porównać czasy z planowanymi granicami ujęć |
| `signalstats` (pole YDIF) | Średnia zmiana jasności między klatkami | — | Seria liczb na klatkę: ciągi bliskie zera to martwy obraz, pojedyncze skoki poza cięciami to przeskoki |
| `mpdecimate` | Klatki zduplikowane | progi 64×12, 64×5, 0,33 | Różnica liczby klatek mówi, ile filmu to obraz trzymany |
| `loudnorm`, `ebur128` | Głośność | cel domyślny −24 LUFS; podręcznik wspomina −16 LUFS dla sieci | Dwa przebiegi; cel −14 LUFS to zwyczaj internetowy, nie liczba z YouTube |

Uwaga praktyczna: w płaskiej animacji wektorowej zamrożenie jest dokładne, więc `freezedetect` działa ostro. Jeśli kiedyś dodacie ziarno na każdej klatce, filtr przestanie cokolwiek wykrywać i render kontrolny trzeba będzie robić bez ziarna.

### Kadr pionowy i zasady YouTube po przeczytaniu stron

**Strefa bezpieczna.** Szablon Google dla pionu 1080 × 1920 ma marginesy 288 px od góry, 672 od dołu, 48 z lewej i 192 z prawej, a zmierzona przezroczysta część oficjalnej nakładki to 840 × 960 px ([Google PDF](https://services.google.com/fh/files/helpcenter/ytadsafezones.pdf), [nakładka PNG](https://services.google.com/fh/files/misc/youtubesafezoneoverlay_vertical_final.png)). Liczby są więc potwierdzone, z dwoma zastrzeżeniami: szablon jest opublikowany dla reklam, a Google nie gwarantuje go dla każdego urządzenia. Żadna strona pomocy o zwykłych Shorts nie podaje strefy. Wgranie jednego niepublicznego testu z siatką pikseli pozostaje w planie. Gdyby te same filmy miały trafić na TikToka, oficjalny szablon TikToka po przeskalowaniu daje 240 px od góry, 660 od dołu i po 120 z boków ([TikTok Business Help](https://ads.tiktok.com/help/article/video-ads-specifications?lang=en)); wspólne pole to wtedy x 120–888, y 288–1247.

**Specyfikacja.** Short to film kwadratowy lub pionowy do 3 minut, w rozdzielczości najwyżej 1080p ([YouTube Help](https://support.google.com/youtube/answer/15424877?hl=en), [Get started](https://support.google.com/youtube/answer/10059070?hl=en)). Ogólne zalecenia kodowania to H.264, dźwięk AAC-LC, ta sama liczba klatek co w źródle i 8 Mb/s dla 1080p przy 30 fps ([YouTube Help: encoding](https://support.google.com/youtube/answer/1722171?hl=en)). Wasze 1080 × 1920 przy 30 fps mieści się w tym bez zmian. Dla formatu z materiałem archiwalnym ważne jest zdanie, że Short dłuższy niż minuta z aktywnym roszczeniem praw autorskich dowolnego typu jest blokowany globalnie, a poniżej minuty ograniczenia się nie zmieniły. To mocny argument, by odcinki trzymać poniżej 60 sekund.

**Zarabianie.** Próg programu partnerskiego przez Shorts to 1000 subskrybentów i 10 milionów kwalifikowanych wyświetleń Shorts w 90 dni ([YouTube Help: YPP](https://support.google.com/youtube/answer/72851?hl=en)). Od 1 lutego 2027 próg 10 milionów w ostatnich 90 dniach ma obowiązywać co miesiąc jako warunek udziału w przychodach z Shorts ([Shorts monetization](https://support.google.com/youtube/answer/12504220?hl=en)). Zarabianie jest więc celem odległym i nie powinno kształtować decyzji przy pierwszych odcinkach.

**Powtarzalność.** Strona zasad ma dziś sekcję „Generic or Repetitive Content”, zdefiniowaną jako treści, które wyglądają jak zrobione z szablonu albo wydają się powtarzalne po obejrzeniu kilku filmów z kanału pod rząd. Dozwolone są wprost: to samo intro i outro przy różnej treści oraz seria „śledząca zestaw postaci przez kolejne odcinki”, w której każdy film ma odrębną historię, temat lub pomysł. Niedozwolone są między innymi filmy, w których postacie trafiają wciąż w tę samą sytuację z tym samym wynikiem, pokazy slajdów i szablonowe fabuły z minimalną narracją lub wartością edukacyjną, a także treści z AI robione z szablonów, „bez dodania oryginalnego, autentycznego wglądu lub perspektywy twórcy”. Recenzenci patrzą na główny temat, najpopularniejsze i najnowsze filmy, tytuły, miniatury, opisy i sekcję „O kanale” ([YouTube Help](https://support.google.com/youtube/answer/1311392?hl=en)). Prasa branżowa potwierdza, że to przeredagowanie istniejącej zasady, a nie nowa ([Tubefilter](https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/)).

Co z tego wynika dla Was, to już interpretacja badaczy. Stały prowadzący, stały styl napisów i stała czołówka mieszczą się w przykładach dozwolonych. Ryzykiem jest identyczny szkielet odcinka: ta sama kolejność ujęć, te same żarty prowadzącego w tych samych miejscach, ten sam gest na otwarcie. Rig oparty na danych zmniejsza to ryzyko tylko wtedy, gdy dane naprawdę się różnią. Druga konsekwencja: wkład redakcyjny człowieka (wybór tematu, źródła, punkt widzenia) powinien być widoczny także w opisie filmu i w sekcji „O kanale”.

Dla materiału archiwalnego liczy się osobna zasada treści ponownie użytych. Obowiązuje ona także przy posiadaniu zgody autora i jest niezależna od prawa autorskiego. Dozwolone przykłady to materiał z wyraźnym montażem i efektami pokazującymi, że jest unikalny dla kanału, oraz materiał, przy którym twórca wyjaśnia, co dodał ([YouTube Help](https://support.google.com/youtube/answer/1311392?hl=en)). Wasz format (źródło w pełnym kadrze, narracja, która je interpretuje, i wtrącenia prowadzącego) odpowiada tym przykładom, pod warunkiem że narracja naprawdę wyjaśnia, a nie tylko odczytuje.

Trzecia sekcja zasad dotyczy person AI podających się za ludzkich ekspertów od zdrowia, prawa, finansów lub polityki. Rysunkowy chłopiec w goglach nią nie jest, ale odcinki o medycynie powinny być wyjaśnieniem ze źródłami, a nie poradą w ustach prowadzącego. To również interpretacja badaczy, bo strona nie podaje przykładu z kreskówką.

**Oznaczanie AI.** Strona nosi tytuł „Disclosing use of GenAI content” i wymaga oznaczenia tylko treści, które wyglądają realistycznie: prawdziwa osoba mówiąca coś, czego nie powiedziała, zmienione nagranie prawdziwego zdarzenia, realistyczna scena, która się nie wydarzyła, oraz muzyka będąca głównym tematem filmu. Treści nierealistyczne, w tym animacja, oraz pomoc produkcyjna (scenariusz, miniatura, napisy, infografika) nie wymagają oznaczenia, a samo oznaczenie nie ogranicza zasięgu ani zarabiania ([YouTube Help](https://support.google.com/youtube/answer/14328491?hl=en)). Trzy praktyczne uwagi. Lista przykładów do oznaczenia zaczyna się od „AI generated music” bez zastrzeżenia o „głównym temacie”, więc bezpieczniej użyć muzyki z biblioteki albo oznaczyć film. YouTube może sam nałożyć etykietę, gdy plik zawiera metadane C2PA (znacznik pochodzenia zapisywany przez część narzędzi generujących), i takiej etykiety nie da się zdjąć. Zwykły syntetyczny lektor nie jest wymieniony na żadnej z list; odpowiedź „AI use: No” dla rysunkowej animacji z takim głosem jest odczytaniem kryteriów, nie cytatem.

**Retencja.** Żadna strona YouTube nie podaje liczby dla długości haczyka, długości ujęcia ani wpływu napisów; wszystkie takie liczby z poprzednich notatek pozostają danymi firm trzecich. Pierwszoosobowe jest tylko to, że przy wgrywaniu YouTube oferuje przycisk „Get feedback” z analizą haczyka i tempa ([YouTube Help](https://support.google.com/youtube/answer/10059070?hl=en)). Warto przepuścić przez niego odcinek pilotażowy.

## Rekomendowany plan po weryfikacji

Całość poniżej to rekomendacja złożona z ustaleń opisanych wyżej. Zgodnie z Waszym `CLAUDE.md` źródłem prawdy jest `PLAN.md`, więc plan powinien tam trafić jako kolejne kamienie milowe, a zmiana kontraktu `timeline.json` wymaga wpisu w sekcji 10.

### Stos

Rdzeń: Remotion 4.0.549, React, czysty SVG; `interpolate()`, `spring()`, `Easing`, `random()`; `@remotion/paths` (już zainstalowany) oraz `@remotion/noise` i opcjonalnie `@remotion/shapes`, do doinstalowania w tej samej przypiętej wersji. Flaga `--gl` pozostaje nieustawiona. W części Pythonowej: Rhubarb Lip Sync z opcjami `--extendedShapes GX` i `--dialogFile`, vtracer wyłącznie do pomiaru wzorca, ffmpeg z jawnie ustawionymi progami i porównywanie obrazów. Odrzucone bez zmian: Rive, Lottie, Skia, Spine jako zależność, PixiJS, GSAP jako napęd riga, flubber do twarzy, Motion Canvas, żywe filtry i rozmycie ruchu na postaci.

### Architektura riga

| Warstwa | Co zawiera | Zasada | Zmiana po weryfikacji |
|---|---|---|---|
| 1. Styl | Paleta, grubości linii, kierunek światła, **strefa bezpieczna x 48–888, y 288–1248** | Jedno miejsce prawdy | Strefa potwierdzona w szablonie Google |
| 2. Szkielet | `bones[]` z osią, długością i limitem kąta; FK; IK rąk z `bend` od −1 do 1, `softness`, `autoStretch` | Czysta matematyka z testami, bez Reacta | Model kości i slotów na wzór Spine; zgięcie ciągłe zamiast przełącznika |
| 3. Kolejność rysowania | `slots[]`: płaska lista od tyłu do przodu, niezależna od drzewa kości | Kolejność jawna w danych, nie w kolejności kodu | Nowa, osobna warstwa |
| 4. Części | Ręcznie zakodowane kształty jako `attachments`; banki wymiennych dłoni | Dwa przejścia (obrys, potem wypełnienie); części kompletne i nachodzące; identyfikatory masek z `rigId` | Auto-patch i banki dłoni potwierdzone w Harmony |
| 5. Twarz | Oko: gałka, źrenica, powieka; brwi; **8 ust A–G i X**; paralaksa głowy; miny jako zestawy liczb | Usta i skoki oczu skokowo; zęby identyczne we wszystkich ustach; kontur oka rysowany ponownie nad przycięciem | Było 9 ust → jest 8 |
| 6. Poza | Słownik: nazwa kości → kąt, przesunięcie, skala; biblioteka póz i gestów | Pozy z góry niesymetryczne; mieszać wolno tylko pozy o tej samej strukturze, resztę podmieniać | Warunek mieszania potwierdzony w Harmony |
| 7. Silnik ruchu | Lista uderzeń (klatka, poza, czas, krzywa, zamach, poza skrajna), opóźnienia części, warstwa życia, planista mrugnięć i wzroku, tor ust z obróbką wyniku Rhubarba | `poza(klatka, dane ujęcia)` jako czysta funkcja; każde wywołanie `getPointAtLength()` z obciętą długością | Przestrzelenie także jako jawna poza; obsługa `null` |
| 8. Sterowanie z osi czasu | Ujęcie podaje: tekst, czasy słów, słowa akcentowane z czasem samogłoski, gest, cel spojrzenia, minę | Agent pisze dane, nie nową animację na każde ujęcie | Czas akcentu jako osobne pole |

### Reguły domowe animacji

| # | Reguła | Liczba przy 30 fps | Status |
|---|---|---|---|
| 1 | Mrugnij przed każdą kwestią; zamykanie szybsze niż otwieranie | 2–3 / 1 / 4 klatki | Potwierdzone; liczby skorygowane (było 2 / 1–2 / 3–4) |
| 2 | Mrugnięcia nieregularne; wymuszone przy obrocie głowy i zmianie myśli | Co 60–300 klatek, losowo z ziarnem | Skorygowane (było co 60–180) |
| 3 | Skoki wzroku są skokowe i małe | Jedna klatka pośrednia; zmiana celu 4–5 klatek | Potwierdzone |
| 4 | Przy obrocie: mrugnięcie, potem głowa, potem ciało | Obrót ok. 11 klatek | Potwierdzone (South Park, Bloop); było „oczy 2–4 klatki przed głową” → to zostaje tylko jako wartość domyślna |
| 5 | Usta otwierają się przed dźwiękiem; zamknięte kształty zawsze widoczne; nie każda sylaba dostaje kształt | Otwarcia 2 klatki wcześniej; min. 2–3 klatki na kształt; A i G nigdy nie wypadają | Potwierdzone |
| 6 | Szczyt gestu trafia w akcentowaną sylabę; nie każdy akcent dostaje gest | Szczyt na środku samogłoski; przygotowanie od początku słowa | Skorygowane (było „lub 1–2 klatki przed”) |
| 7 | Jedna poza na ujęcie lub zdanie, najwyżej jeden akcent | Maks. 1 akcent na 20–30 klatek | Domyślne |
| 8 | Zmiana pozy krótka, potem żywe przytrzymanie | Duża reakcja: zamach 5, ruch 9, uspokojenie 9; zwykły gest krótszy | Liczby dużej reakcji potwierdzone; reszta domyślna |
| 9 | Części nie ruszają naraz; biodra, klatka, głowa | Tułów 1, głowa 2–3, przedramię 3, dłoń 4–5 klatek | Kolejność potwierdzona; liczby domyślne |
| 10 | Nic nie rusza się liniowo; odbicie tylko na lekkich częściach; tłumienie ponad krytyczne nic nie daje | Ciało 300 / 24–28; dłonie 300 / 21; kamera 300 / 35 | Zachowanie sprężyny potwierdzone; przydział domyślny |
| 11 | Postać nigdy nie zamiera cała naraz | Ciało może stać do ok. 60 klatek, jeśli żyją oczy, oddech lub elementy luźne; pełny bezruch maks. 8–12 klatek | Skorygowane (było: bezruch maks. 8–12 klatek bez rozróżnienia) |
| 12 | Żadnych bliźniaczych rąk | Druga ręka +2–3 klatki, 85–90% amplitudy | Zasada potwierdzona; liczby domyślne |
| 13 | Bez powrotu do pozy spoczynkowej między gestami | Gest przechodzi w gest albo trzyma do końca frazy | Domyślne |
| 14 | Prowadzący i kamera nie robią dużego ruchu jednocześnie; kamera zawsze co klatkę | Odstęp min. 10 klatek | Druga część potwierdzona; odstęp domyślny |
| 15 | Losowość tylko z ziarnem; żadnych animacji CSS, timerów ani `mask-image` | Wymóg Remotion | Potwierdzone |
| 16 | Wszystko ważne w strefie bezpiecznej | x 48–888, y 288–1248 | Potwierdzone (szablon reklamowy Google) |
| 17 | **Każdy odcinek ma własny pomysł i własny układ**: inna kolejność ujęć, inne wtrącenia prowadzącego, gest otwierający nie powtarza się w kolejnych odcinkach | Bez liczby; ocena przez porównanie z poprzednimi odcinkami | Nowa; wynika z brzmienia zasad YouTube |
| 18 | Prowadzący wyjaśnia i komentuje źródło, nie udziela porad zdrowotnych, prawnych ani finansowych | — | Nowa; interpretacja zasad YouTube |

### Bramki jakości

| Bramka | Co sprawdza | Jak | Kto zatwierdza |
|---|---|---|---|
| B0 Technika | Maski SVG renderują się poprawnie; dwie kopie riga nie psują sobie identyfikatorów; ta sama klatka renderowana dwa razy i przy różnej liczbie kart jest identyczna; `getPointAtLength()` poza ścieżką nie wywraca renderu; Rhubarb się uruchamia; czas renderu klatki zmierzony | Klatki testowe, porównanie plików, `npx remotion benchmark` | Agent |
| B1 Wierność | Poza neutralna zgadza się z PNG, łącznie z grubością obrysu przy `paint-order` | Nakładka 50%, obraz różnicy, sylwetki | **Właściciel** |
| B2 Stawy | Żaden staw nie pęka ani nie pokazuje szwu; ręka nie „strzela” przy prostowaniu; kąty w limitach | Plansza ze skrajnymi kątami; testy jednostkowe IK | Agent, rzut oka właściciela |
| B3 Arkusze | Miny, **8 ust nazwanych literami z identycznymi zębami**, obrót głowy w 5 pozycjach, 8–10 póz, sylwetki; kolory tylko z pliku stylu | Stykówki; po akceptacji wzorzec do porównań pikselowych | **Właściciel** |
| B4 Pozy kluczowe | Każda poza czytelna jako czarna plama, niesymetryczna, w strefie 48/192/288/672 | Stykówka póz ujęcia przed dodaniem ruchu | Agent |
| B5 Ruch | Zgodność z regułami domowymi | Z danych: czasy, kolejność części, szczyt gestu na samogłosce akcentowanej; wzrokowo 6–8 klatek z każdego ruchu | Agent |
| B6 Usta | Otwarcia nie spóźniają się; żaden kształt krótszy niż 2 klatki; A i G zachowane | Porównanie toru ust z listą Rhubarba; odsłuch 2–3 kwestii | Agent, potem właściciel |
| B7 Film | Brak zamrożeń, czarnych klatek, migotania, przeskoków; głośność | `studio.watch`, `review-video`; `freezedetect d=0.7`, `blackdetect d=0.03`, `scdet t=10`, seria YDIF, `ebur128` | Agent, potem **właściciel** |
| B8 Odrębność i publikacja | Odcinek różni się od poprzednich układem ujęć i wtrąceniami; długość poniżej 60 s; brak metadanych C2PA; muzyka z biblioteki albo oznaczenie; opis pokazuje źródła i wkład redakcyjny | Porównanie `timeline.json` z kilkoma poprzednimi odcinkami; lista kontrolna przed wgraniem; opcjonalnie „Get feedback” w YouTube | Agent przygotowuje, **właściciel** decyduje |

Limit napraw pozostaje taki jak w Waszym `CLAUDE.md`: po dwóch nieudanych próbach tego samego błędu agent zatrzymuje się, opisuje sprawę i pyta.

### Kolejność budowy

| Krok | Co powstaje | Warunek przejścia dalej |
|---|---|---|
| 1 | Próba techniczna: klatka z `clipPath`, dwie kopie prostego kształtu z osobnymi `rigId`, wywołanie `getPointAtLength()` poza długością ścieżki, pomiar czasu renderu; instalacja `@remotion/noise` w wersji 4.0.549; próbne uruchomienie Rhubarba | B0 |
| 2 | Pomiar wzorca z PNG: paleta, grubość obrysu, proporcje, położenie stawów; zapis w pliku stylu razem ze strefą bezpieczną | Liczby spisane, zgodne z PNG |
| 3 | Statyczny chłopiec w pozie neutralnej, kodowany część po części, z dorysowaniem zasłoniętych fragmentów | B1 (pierwsza akceptacja właściciela) |
| 4 | Szkielet w modelu kości i slotów: FK, IK rąk z ciągłym zgięciem i miękkością, limity kątów, dwa przejścia rysowania, banki dłoni | B2 |
| 5 | Twarz: trójwarstwowe oczy, brwi, 8 ust A–G i X, paralaksa głowy z goglami, 6–8 min | B3 |
| 6 | Biblioteka: 8–10 póz i 10 gestów jako dane; stykówki jako obrazy wzorcowe | B3, B4 |
| 7 | Silnik ruchu: uderzenia z jawną pozą skrajną, opóźnienia, sprężyny według tabeli, trzy rodzaje żywego przytrzymania, planista mrugnięć (60–300 klatek) i wzroku | Testy jednostkowe; B5 na pojedynczym geście |
| 8 | **Test prowadzącego (8–10 s, 1080 × 1920):** wejście, mrugnięcie, spojrzenie w kamerę, wskazanie obiektu, obrót głowy do 3/4 z mrugnięciem, jedno zdanie z ruchem ust i gestem na akcencie, wzruszenie ramion, żywe przytrzymanie do cięcia | B5, B6, B7; **decyzja właściciela: idziemy dalej, stroimy liczby albo zmieniamy podejście** |
| 9 | Strojenie wartości oznaczonych jako „domyślne”: opóźnienia części, wyprzedzenie głowy przez oczy, oddech, przestrzelenia; ewentualna próba póz skokowych co 2 lub 3 klatki | Poprawiony test zaakceptowany |
| 10 | Lip-sync produkcyjny: Rhubarb z tekstem kwestii → obróbka (minimalny czas, ochrona A i G, przesunięcie otwarć o 2 klatki) → tor ust | B6 na prawdziwym głosie |
| 11 | Włączenie do potoku: typ ujęcia „wtrącenie prowadzącego” w `timeline.json` (z wpisem w sekcji 10 PLAN.md), jedno wtrącenie w istniejącym odcinku; niepubliczny Short z siatką pikseli do sprawdzenia strefy | B7 |
| 12 | Postacie do scen fabularnych na tym samym szkielecie i silniku; pierwszy pełny odcinek poniżej 60 s; lista kontrolna publikacji | B8 |

Krok 8 pozostaje celowo mały i wczesny, bo zawiera po jednym egzemplarzu każdej trudnej rzeczy. Przed nim potrzebna jest jedna Wasza decyzja: źródło testowego głosu. Bez dźwięku usta można sprawdzić tylko metodą zastępczą z czasów słów, a wygenerowanie głosu w ElevenLabs wymaga Waszej wyraźnej zgody na wydanie kredytów.

## Wnioski

Weryfikacja przesunęła ciężar niepewności. Poprzednio niepewne było prawie wszystko poza Remotion. Teraz narzędzia, model riga, tablica ust, czasy mrugnięć, wyprzedzenie ust, zachowanie sprężyn, filtry kontrolne i zasady platformy stoją na przeczytanych stronach. Wyraźnie zarysowała się natomiast grupa liczb, których **żadne dostępne źródło nie podaje**: opóźnienia poszczególnych części ciała, procent przestrzelenia, wyprzedzenie głowy przez oczy, parametry oddechu. To one decydują o „charakterze” ruchu i to one będą strojone okiem na teście prowadzącego. Test przestaje być sprawdzianem całego podejścia, a staje się kalibracją kilkunastu konkretnych wartości, co jest zadaniem znacznie mniejszym i lepiej określonym.

Druga zmiana dotyczy tego, czym grozi automatyzacja. Brzmienie zasad YouTube nie karze stałego prowadzącego ani pracy agenta; karze odcinki, które po kilku obejrzanych z rzędu wyglądają jak odbite z jednej formy. Rig sterowany danymi jest tu narzędziem obosiecznym, bo równie łatwo daje różnorodność, jak powtórkę. Dlatego odrębność odcinka trafiła do reguł domowych i bramek na równi z techniką. Otwarte pozostają trzy rzeczy, które rozstrzygnie tylko próba: czy ręcznie kodowany SVG odda charakter Waszych PNG, czy paralaksa z goglami wytrzyma obrót do 3/4 oraz ile trwa render klatki z pełnym rigiem bez karty graficznej. Gdybyście mogli wkleić fragmenty stron Adobe Character Animator lub Animation Mentor albo sięgnąć po papierowe wydanie Williamsa, warto zacząć od opóźnień części ciała i długości faz gestu, bo tam luka jest największa.
