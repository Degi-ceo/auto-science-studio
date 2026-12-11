# Claude buduje prowadzącego jako żywą kukiełkę z kodu

Claude powinien narysować prowadzącego od zera jako **rig w czystym SVG i React** (rig to „kukiełka”: postać pocięta na części połączone stawami, którymi steruje się liczbami), a każdy ruch liczyć wyłącznie z numeru klatki. To jedyna droga, która w Waszym kontenerze jest jednocześnie pewna technicznie (bez WebGL), w pełni czytelna i poprawialna dla agenta oraz zgodna z zasadami Remotion. Rive, Lottie, Skia, Spine i PixiJS odpadają: albo wymagają WebGL, który u Was daje pusty obraz, albo zamykają postać w formacie, którego agent nie widzi i nie poprawi. O jakości nie decyduje narzędzie, tylko dyscyplina: mało ruchu, ale ostrego (zmiana pozy w 4–10 klatek), potem długie „żywe” przytrzymanie z oddechem, mruganiem i ruchem oczu; części ciała ruszają z opóźnieniem 1–5 klatek względem siebie; nic nie porusza się liniowo. Praca idzie etapami z bramkami: najpierw wierna, nieruchoma kopia Waszego chłopca w goglach porównana piksel po pikselu z PNG, potem stawy, twarz, biblioteka póz, a dopiero na końcu 8–10-sekundowy test prowadzącego, zanim powstanie jakikolwiek odcinek. Uczciwe zastrzeżenie: sieć zablokowała większość dokumentacji źródłowej, więc twarde są tu głównie fakty o Remotion i o programie Rhubarb (czytane z GitHuba); prawie wszystkie konkretne liczby klatek dla 30 fps to rekomendacje badaczy przeliczone z nielicznych źródeł i trzeba je dostroić okiem na pierwszym teście. Nie znaleziono ani jednego opisanego przypadku, w którym agent AI zbudował pełny rig postaci z lip-syncem w Remotion, więc test prowadzącego jest prawdziwym eksperymentem, a nie formalnością.

## Co wiemy na pewno, a co jest wnioskiem badaczy

Ten raport miesza trzy rodzaje twierdzeń i warto je od razu rozdzielić, bo od tego zależy, ile im ufać.

**Poziom 1: przeczytane w całości.** Dokumentacja Remotion została przeczytana z plików źródłowych w repozytorium GitHub w wersji **4.0.549**, czyli dokładnie tej, którą macie przypiętą. Z GitHuba przeczytano też w całości opis programu Rhubarb Lip Sync, bibliotek flubber i d3-interpolate-path oraz narzędzi do wektoryzacji (vtracer, potrace, autotrace). Dwie prace naukowe o animacji pisanej przez modele językowe (Keyframer, LogoMotion) przeczytano w większości. Do tego dochodzi Wasz własny zapis w `PLAN.md`, że `@remotion/effects` daje w tym kontenerze pusty obraz.

**Poziom 2: tylko streszczenia z wyszukiwarki.** Strony Toon Boom, Adobe, Spine, Rive, Animation Mentor, School of Motion, Kurzgesagt, YouTube Help i wiele innych były zablokowane przez politykę sieci. Wnioski z nich pochodzą ze streszczeń wyników wyszukiwania, nie z lektury strony. W kilku miejscach wyszukiwarka nie wskazała nawet, z której strony pochodzi dane zdanie. Te źródła są w tekście podlinkowane, ale traktujcie je jako „najpewniej prawda”, nie „sprawdzone”.

**Poziom 3: wnioski i rekomendacje badaczy.** Tu należą: przeliczenia klatek z 24 na 30 fps, tabela opóźnień części ciała, tabela sprężyn, wagi głębi przy obrocie głowy, cały kod (np. wzór na zgięcie łokcia), progi automatycznych testów i cały plan budowy. Nic z tego nie zostało w tej sesji uruchomione ani wyrenderowane. W dalszej części takie miejsca są oznaczane słowami „rekomendacja” albo „wniosek badaczy”, a w tabelach mają osobną kolumnę „Podstawa”.

Czego nie udało się ustalić: nie dotarliśmy do treści książek Williamsa, Thomasa i Johnstona ani Prestona Blaira; nie ma źródłowej liczby klatek, po której nieruchoma poza zaczyna wyglądać martwo; nie ma pomiarów wydajności SVG w Waszym kontenerze; nie ma żadnego opublikowanego przykładu agenta AI, który zbudował w Remotion postać z gestami i ruchem ust. Źródła różnią się też między sobą co do mrugania (która połowa jest wolniejsza), wyprzedzenia ust względem dźwięku (1–2 klatki albo 1/8 sekundy) i stref bezpiecznych Shorts.

## Czysty SVG w React wygrywa, bo reszta wymaga WebGL albo ukrywa postać przed agentem

Remotion stawia jeden twardy warunek: każda klatka musi być czystą funkcją numeru klatki. Renderuje film w kilku kartach przeglądarki naraz, klatki powstają nie po kolei, a animacje działające „na zegarze” się rozsypują; zabronione są animacje CSS, timery i zwykła losowość (dozwolona jest tylko funkcja `random()` z ziarnem) ([Remotion: Flickering](https://www.remotion.dev/docs/flickering), [Remotion: CSS animations](https://www.remotion.dev/docs/troubleshooting/css-animations)). Rig w SVG, w którym kąty stawów wylicza się z `useCurrentFrame()`, spełnia ten warunek z natury.

Drugi warunek stawia Wasz kontener. Remotion sam wymienia pakiety zależne od WebGL (technika rysowania przez kartę graficzną): `@remotion/effects`, `@remotion/three`, Skia i biblioteki map ([Remotion: WebGL](https://www.remotion.dev/docs/webgl)). Wasz `PLAN.md` (wpis z 2026-12-10) odnotowuje, że `@remotion/effects` daje pusty obraz zarówno z `--gl=angle`, jak i `--gl=swangle`. Wniosek badaczy: każdą bibliotekę, której jedyną drogą rysowania jest WebGL, należy uznać tu za niedziałającą, dopóki pojedyncza klatka testowa nie pokaże inaczej.

| Opcja | Decyzja | Dlaczego | Podstawa |
|---|---|---|---|
| Czysty SVG + React, `interpolate()`, `spring()`, `Easing` | **Wybrane, rdzeń** | Natywnie deterministyczne, bez WebGL, agent widzi i poprawia każdą część po nazwie | Dokumentacja Remotion |
| `@remotion/paths` (`interpolatePath`, `getLength`, `getPointAtLength`) | **Wybrane** | Płynne przejścia kształtów (obrys głowy, powieki), pomiary ścieżek; czyste funkcje, licencja MIT ([Remotion: paths](https://www.remotion.dev/docs/paths)) | Dokumentacja Remotion |
| `@remotion/noise` | **Wybrane** | Nieregularny, ale powtarzalny „dryf” postaci zamiast mechanicznej sinusoidy; MIT ([Remotion: noise](https://www.remotion.dev/docs/noise)) | Dokumentacja Remotion |
| `random(seed)` z Remotion | **Wybrane** | Jedyna dozwolona losowość (plan mrugnięć, ruchów oczu) | Dokumentacja Remotion |
| Rhubarb Lip Sync (program w Pythonowej części potoku) | **Wybrane, gdy pojawi się dźwięk** | Z pliku WAV daje listę kształtów ust z czasami; MIT; wersja na Linuksa ([Rhubarb README](https://github.com/DanielSWolf/rhubarb-lip-sync)) | Przeczytane w całości; nieuruchomione u Was |
| vtracer | **Tylko jako miarka** | Wyciąga paletę i wymiary z PNG; jego ścieżek nie używamy w rigu | README przeczytane |
| `@remotion/rive` | Odrzucone | Nie potrzebuje WebGL, ale odtwarza tylko jedną liniową animację (brak sterowania maszyną stanów), pobiera plik WASM z `unpkg.com` w trakcie renderu, a postać siedzi w binarnym pliku `.riv`, którego agent nie obejrzy ([kod źródłowy komponentu](https://github.com/remotion-dev/remotion/blob/main/packages/rive/src/RemotionRiveCanvas.tsx)) | Kod przeczytany; cennik Rive tylko ze streszczeń |
| `@remotion/lottie` | Odrzucone | Lottie to „upieczona” oś czasu: lip-sync, kierunek wzroku czy poza na dane ujęcie wymagałyby generowania nowego pliku zamiast podania parametru; wyrażenia w Lottie potrafią migotać ([Remotion: Lottie](https://www.remotion.dev/docs/lottie)) | Fakty z dokumentacji; ocena to wniosek |
| `@remotion/skia`, PixiJS, Spine (webgl/player) | Odrzucone | Treść WebGL; u Was najpewniej pusty obraz. Wersja Spine na Canvas nie obsługuje siatek ani przycinania i wymaga płatnego edytora ([spine-ts README](https://raw.githubusercontent.com/EsotericSoftware/spine-runtimes/master/spine-ts/README.md)) | Dokumentacja + wniosek z Waszego PLAN.md |
| `@remotion/gsap` | Odrzucone dla riga | Deterministyczne, ale animuje tylko elementy DOM/SVG, nie liczby podawane do komponentów, i nie obsługuje wtyczek ([Remotion: useGsapTimeline](https://www.remotion.dev/docs/gsap/use-gsap-timeline)) | Dokumentacja Remotion |
| flubber (morfing dowolnych kształtów) | Odrzucone dla twarzy | Zamienia krzywe w gęste wielokąty, nie obsługuje dziur ani otwartych linii ([flubber README](https://github.com/veltman/flubber)); nadaje się najwyżej do żartu „przedmiot A zmienia się w B” | README przeczytane |
| Motion Canvas, Theatre.js | Odrzucone | To osobne narzędzia, nie elementy Remotion; oznaczałyby drugi potok renderowania | Streszczenia + wniosek |
| Filtry SVG na żywo (rozmycie, `feTurbulence`), `filter: blur()`, `drop-shadow()` na postaci | Unikać | Bez karty graficznej liczone programowo w każdej klatce; Remotion radzi zastąpić je gotowym obrazem ([Remotion: Performance](https://www.remotion.dev/docs/performance)) | Dokumentacja Remotion |
| Rozmycie ruchu (`Trail`, `CameraMotionBlur`, `HtmlInCanvasMotionBlur`) | Odłożone | Zwielokrotnia pracę na klatkę; najnowszy wariant zależy od eksperymentalnej funkcji przeglądarki, a Wy renderujecie własnym plikiem Chromium, nie tym od Remotion. Do płaskiej kreskówki lepiej pasuje „rozmaz” rysowany ręcznie | Fakty z dokumentacji; ocena to wniosek |

Badania nad animacją pisaną przez modele językowe wspierają ten wybór pośrednio. W systemie Keyframer (Apple) użytkownicy najskuteczniej pracowali, animując elementy pojedynczo, a mieszanie zmian rysunku i ruchu w jednym kroku było wolne i zawodne ([Keyframer](https://arxiv.org/html/2402.06071v2)). W LogoMotion (Columbia i Adobe) proces dzieli się na zrozumienie warstw, spisanie koncepcji ruchu i dopiero pisanie kodu, a potem automatyczną naprawę; **68% pierwszych prób było bezbłędnych**, a po maksymalnie czterech naprawach z podglądem obrazu rozwiązywano 96% błędów ([LogoMotion](https://arxiv.org/html/2405.07065v2)). Stąd wniosek badaczy: najpierw zamrozić rig z nazwanymi częściami, potem pisać ruch, który odwołuje się wyłącznie do tych nazw. To da się zrobić tylko wtedy, gdy postać jest kodem, a nie plikiem binarnym.

Licencja: Remotion jest darmowy dla osoby fizycznej i firm do 3 pracowników, także komercyjnie ([Remotion LICENSE](https://github.com/remotion-dev/remotion/blob/main/LICENSE.md)). Czy Wasz kanał się mieści, zależy od formy prawnej, której tu nie ustalano. Wszystkie pakiety Remotion muszą mieć tę samą wersję ([Remotion: Version mismatch](https://www.remotion.dev/docs/version-mismatch)), co już jest regułą w Waszym `CLAUDE.md`.

## Rig to drzewo części z osiami w stawach, rysowane ręcznie na wzór PNG

### Wierność wzorcowi: odrysować, nie auto-wektoryzować

Automatyczne narzędzia do zamiany obrazka na wektory dają płaski obraz z plam koloru, nie kukiełkę. Potrace działa tylko na czerni i bieli ([Potrace](https://potrace.sourceforge.net/)); vtracer radzi sobie z kolorem, ale warstwy tworzy według koloru, nie według części ciała ([vtracer README](https://raw.githubusercontent.com/visioncortex/vtracer/master/README.md)); gruby obrys po automatycznym śladzie staje się wypełnionym pierścieniem zamiast prawdziwej linii ([forum Inkscape](https://inkscape.org/forums/questions/difficulty-getting-an-accurate-result-with-trace-bitmap)). Studia robią inaczej: odrysowują model ręcznie, część po części, dorysowują to, co zasłonięte, i używają jak najmniej punktów ([Toon Boom: How to Rig a Cut-out Character](https://docs.toonboom.com/help/harmony-24/premium/getting-started/character-building.html), streszczenie). Istnieje też opisany przykład agenta, który koduje SVG na półprzezroczystym podkładzie z obrazka wzorcowego, trzymając współrzędne w pikselach wzorca ([Claude Draws a Birb](https://ghost---shadow.github.io/claude-draws-a-birb/lessons-learnt.html), streszczenie).

Rekomendacja badaczy dla Waszego chłopca: ustawić obszar roboczy SVG na wymiary wzorcowego PNG, zmierzyć automatycznie paletę, grubość obrysu i proporcje, a potem **ręcznie zakodować każdą część** jako osobną grupę z małą liczbą punktów. Granatowy obrys ma być prawdziwą linią (`stroke`) z zaokrąglonymi końcami i narożnikami, nie wypełnionym kształtem. Jeden ton cienia to drugi kształt przycięty do części ciała maską (`clipPath`), przesunięty od strony światła; kremowe światło kontrowe to cienka jaśniejsza linia po oświetlonej krawędzi. Kierunek światła ma być jedną stałą w pliku stylu. Wierność sprawdza pętla: render pozy neutralnej, nałożenie 50% na PNG, obraz różnicy, poprawka największej rozbieżności. Różnica nigdy nie spadnie do zera (wygładzanie krawędzi, ręczne drżenie oryginału), więc bramką pozostaje Wasze „tak, to ten sam chłopiec”.

### Drzewo części i kolejność rysowania

Wszystkie programy do animacji wycinankowej (cutout, czyli postać z osobnych kawałków) używają tego samego układu: nadrzędny uchwyt całej postaci, pod nim biodra i tułów, a dalej szyja z głową oraz łańcuchy kończyn; każda część obraca się wokół osi umieszczonej w środku stawu ([Toon Boom](https://docs.toonboom.com/help/harmony-24/premium/getting-started/character-building.html), [Toon Boom: Fixing the Articulations](https://docs.toonboom.com/help/harmony-12-2/premium/rigging/fix-articulations.html), streszczenia). Przełożenie na SVG to wniosek badaczy:

```
Korzeń (pozycja, skala, odbicie lustrzane)
└─ Biodra                      ← nogi wiszą tutaj, więc pochylenie tułowia nie ciągnie stóp
   ├─ Noga dalsza:  udo → łydka → stopa
   ├─ Tułów (oś w talii)
   │  ├─ Ręka dalsza:  ramię → przedramię → dłoń (wymienna)
   │  ├─ Szyja → Głowa (oś u podstawy czaszki, nie w środku głowy)
   │  │     ├─ Płaszczyzna twarzy: oczy, brwi, nos, usta (przesuwa się przy obrocie głowy)
   │  │     └─ Gogle, uszy
   │  └─ Ręka bliższa: ramię → przedramię → dłoń (wymienna)
   └─ Noga bliższa: udo → łydka → stopa
```

Kolejność rysowania jest osobną sprawą niż to, co czym porusza. Dalsza ręka musi być namalowana za tułowiem, choć tułów nią porusza; silniki takie jak Godot rozdzielają te dwie rzeczy ([Godot: Cutout animation](https://docs.godotengine.org/en/latest/tutorials/animation/cutout_animation.html), streszczenie). SVG nie ma „warstw z numerem”, więc badacze rekomendują, by kod sam wyliczał pozycje wszystkich części w układzie sceny (to tzw. kinematyka prosta, FK: od korzenia w dół drzewa) i wypuszczał płaską listę posortowaną od tyłu do przodu. Ten sam rachunek daje pozycje stawów potrzebne dalej.

### Stawy, które nigdy nie pękają

Najbardziej uniwersalny staw wycinankowy to dwa nakładające się koła: oś obrotu leży w środku koła, więc staw nie pęka przy żadnym kącie ([Adobe community](https://community.adobe.com/questions-540/types-of-joints-used-in-digital-cutout-animation-106544), streszczenie postu). Toon Boom zakrywa linie na stawie „łatką” w kolorze wypełnienia ([Toon Boom: Patch Articulation](https://docs.toonboom.com/help/harmony-12-2/premium/rigging/patch-articulation.html), streszczenie). Przy Waszym grubym obrysie rekomendacja badaczy brzmi: rysować kończyny w dwóch przejściach. Najpierw wszystkie części z grubą granatową linią, potem na wierzchu te same części samym wypełnieniem. Szwy wewnątrz łokcia i kolana znikają, obrys zostaje tylko na zewnątrz.

Ręce prowadzącego powinny być sterowane **pozycją dłoni**, nie kątami. Do tego służy kinematyka odwrotna (IK): podajesz, gdzie ma być dłoń, a kod wylicza kąt barku i łokcia. Dla dwóch kości to zamknięty wzór z twierdzenia cosinusów, z dwoma lustrzanymi rozwiązaniami (łokieć w górę albo w dół) ([Ryan Juckett: Two-Bone IK](https://www.ryanjuckett.com/analytic-two-bone-ik-in-2d/), [CMU](https://courses.ideate.cmu.edu/16-375/f2024/text/code/lecture-samples/two-link-ik.html), streszczenia). Zwykłe IK „strzela” widocznie, gdy ręka się prostuje, dlatego Spine ma parametr miękkości ([Spine: IK constraints](https://en.esotericsoftware.com/spine-ik-constraints), streszczenie). Gotowy kod w notatkach badaczy jest ich własny i nieprzetestowany; wymaga testów jednostkowych, obcinania zasięgu (żeby nie powstało `NaN`) i wygładzenia przy pełnym wyproście. Rękaw kurtki bomberki i rękawica mogą być jedną grubą linią od barku przez łokieć do nadgarstka (styl „gumowego węża”, znany z wtyczki RubberHose, [Battle Axe](https://battleaxe.co/docs/rubberhose-controls), streszczenie) albo dwoma kapsułami; wybór zależy od tego, jak kanciaste są rękawy na Waszych PNG, i rozstrzygnie go test.

Dłonie w koralowych rękawicach najlepiej zrobić jako **zestaw wymiennych rysunków** (otwarta, wskazująca, pięść, liczenie na palcach, luźna), a nie jako dłoń z ruchomymi palcami. To wniosek badaczy, zgodny z praktyką wycinanki, w której wymienia się gotowe rysunki dłoni, ust i oczu.

### Twarz: oczy, gogle, obrót głowy

Standardowe oko to stos: białko (które jest też maską), źrenica ruszająca się wewnątrz maski, powieka górna i dolna; w Adobe Character Animator każde oko jest osobną grupą z tymi warstwami ([Adobe: Prepare artwork](https://helpx.adobe.com/adobe-character-animator/desktop/creating-and-controlling-puppets/prepare-artwork.html), streszczenie). Powieki w kolorze skóry przycięte do oka dają przy okazji miny: przymknięcie do 40% to znudzenie, obrót powieki do środka to złość. Ważny szczegół techniczny, oznaczony przez badaczy jako niepotwierdzony w źródle, ale znany z praktyki: identyfikatory masek w SVG są wspólne dla całego dokumentu, więc dwie kopie postaci z tym samym `id` będą się nawzajem psuć. Każda kopia riga musi generować własne identyfikatory (np. przez `useId()` z Reacta).

Obrót głowy w wycinance robi się albo przez płynne mieszanie kilku narysowanych skrajnych póz, albo przez podmianę gotowych widoków (Character Animator ma osobne widoki: przód, ćwierć obrotu, profil) ([School of Motion](https://www.schoolofmotion.com/blog/facial-rigging-after-effects), [Adobe](https://helpx.adobe.com/adobe-character-animator/desktop/creating-and-controlling-puppets/prepare-artwork.html), streszczenia). Rekomendacja badaczy dla kodu to „fałszywe 3D” (paralaksa): głowa dostaje dwa parametry, obrót w poziomie i w pionie od −1 do 1, a każdy element twarzy przesuwa się proporcjonalnie do tego, jak bardzo „wystaje” z głowy. Nos najmocniej (waga ok. 1,0), usta ok. 0,85, oczy i brwi ok. 0,8, obrys głowy 0, uszy w przeciwną stronę (ok. −0,3 do −0,5). Dalsze oko zwęża się bardziej niż bliższe. Całość jest przycięta maską głowy, żeby elementy „zachodziły” za krawędź. Te wagi to punkty startowe do strojenia okiem, nie dane ze źródła. Gogle na łysej głowie są tu sprzymierzeńcem: to duży, wyraźny element, który przesuwając się po czole, mocno sprzedaje obrót. Zakres: paralaksa wytrzymuje mniej więcej do widoku 3/4; prawdziwy profil wymagałby osobnego rysunku, a prowadzącemu w Shortsie najpewniej nie jest potrzebny.

### Usta: 9 gotowych kształtów i Rhubarb

Rhubarb Lip Sync definiuje **6 podstawowych kształtów ust (A–F) plus 3 dodatkowe (G, H, X)**: A zamknięte (P, B, M), B lekko otwarte z zębami (większość spółgłosek, „EE”), C otwarte („EH”, „AE”), D szeroko otwarte („AA”), E lekko zaokrąglone („AO”, „ER”), F ściągnięte („UW”, „OW”, „W”), G zęby na wardze (F, V), H język za zębami (L), X spoczynek. Program jest na licencji MIT, ma wersję na Linuksa, przyjmuje WAV lub OGG i zwraca JSON z listą `{start, end, value}` w sekundach. Domyślny rozpoznawacz `pocketSphinx` działa tylko dla angielskiego, co pasuje do Waszego kanału; autor radzi zawsze podawać tekst wypowiedzi przez `--dialogFile` ([Rhubarb README](https://github.com/DanielSWolf/rhubarb-lip-sync), [LICENSE](https://github.com/DanielSWolf/rhubarb-lip-sync/blob/master/LICENSE.md)). Rhubarb nie był uruchamiany w Waszym kontenerze, więc zgodność gotowego pliku wykonywalnego trzeba sprawdzić jednym testem.

Rekomendacja badaczy: usta jako **9 osobnych rysunków podmienianych skokowo** (klasyczna „warstwa przełączana”), każdy z ciemnym wnętrzem, paskiem zębów i językiem przyciętymi do otworu warg. To odporne i daje wygląd, którego widz oczekuje po wycinance. Ponieważ nie macie jeszcze dźwięku, na etapie testu są dwie drogi: krótki testowy plik głosowy albo prostsza metoda zastępcza z czasów słów w napisach (litery mapowane na kształty). Ta druga jest pomysłem badaczy, da gorszą jakość i powinna służyć tylko do prób.

## Mało ruchu, ale ostrego: reguły animacji z liczbami dla 30 fps

### Skąd bierze się „tani” wygląd

Źródła nazywają dwie główne porażki. Pierwsza: nadużyte automatyczne przejścia między pozami dają „pływającą, amatorską” animację ([Foundation Flash Cartoon Animation, rozdz. 7](https://www.oreilly.com/library/view/foundation-flash-cartoon/9781590599129/Chapter07.html), streszczenie). Druga: kukiełka „zastygła w jednej pozie” jest od razu zauważalna ([Toon Boom, wywiad z Floyd County Productions](https://toonboom.com/?p=11015), streszczenie). Lekarstwem na obie jest ten sam rytm: szybka zmiana pozy, potem długie przytrzymanie, w którym postać dalej żyje. Animatorzy nazywają to „ruchomym przytrzymaniem” (moving hold); same oczy potrafią utrzymać przy życiu prawie nieruchome ciało ([Animation Mentor](https://animationmentor.com/blog/why-all-animators-need-to-master-the-moving-hold), streszczenie).

Drugi filar to surowy, mały zestaw reguł domowych. South Park, cyfrowa wycinanka, ma twarde zasady typu „postać mruga, zanim zacznie mówić” ([Game Informer](https://gameinformer.com/b/features/archive/2016/10/21/the-secrets-behind-south-park-s-pain-staking-animation), streszczenie). Kurzgesagt deklaruje, że poza kilkoma wtyczkami każdy ruch na ekranie jest ustawiony ręcznie, a 9-minutowy film to około 1200 godzin pracy ([Kurzgesagt](https://kurzgesagt.org/youtube/), [GIGAZINE](https://www.gigazine.net/gsc_news/en/20200217-science-animation-making/), streszczenia). Wniosek badaczy: jakości nie daje liczba rysunków, tylko celowość każdego ruchu, i to właśnie agent musi odtworzyć regułami.

### Tabela czasów

Twardych liczb w dostępnych źródłach jest niewiele i podane są dla 24 klatek na sekundę. Kolumna „30 fps” to przeliczenie i rekomendacja badaczy.

| Akcja | Co mówi źródło (24 fps) | Wartość robocza przy 30 fps | Podstawa |
|---|---|---|---|
| Mrugnięcie zwykłe | 2 klatki zamykania, 3 otwierania ([Bloop Animation](https://www.bloopanimation.com/blinking-animation/)) | 2 zamykanie / 1–2 zamknięte / 3–4 otwieranie (6–8 klatek) | Źródło + przeliczenie |
| Mrugnięcie wolne (zmęczenie) | 3 / 2 / 4 ([Bloop Animation](https://www.bloopanimation.com/blinking-animation/)) | 4 / 3 / 5 | Źródło + przeliczenie |
| Odstęp między mrugnięciami | brak źródła | losowo co 60–180 klatek (2–6 s), nigdy regularnie; wymuszone przed kwestią, przy obrocie głowy i dużym ruchu oczu | Rekomendacja |
| Skok wzroku | zwykle 2 klatki, rzadko 3; bez klatek pośrednich ([Escape Studios](https://escapestudiosanimation.blogspot.com/2020/02/how-to-animate-eye-darts.html)) | 2 klatki skokowo (80% drogi w pierwszej); pełne lewo–prawo 3–4 klatki | Źródło |
| Postój oczu między skokami | brak źródła | 8–40 klatek, losowo z ziarnem | Rekomendacja |
| Antycypacja (zamach przed ruchem) | 4 klatki w przykładzie „zdziwienia” ([School of Motion](https://schoolofmotion.com/blog/how-to-animate-character-takes)) | 4–6 klatek, 10–25% amplitudy w przeciwną stronę | Źródło dla czasu; amplituda to rekomendacja |
| Główny ruch (gest, zmiana pozy) | pozy co 3 klatki w tym samym przykładzie | 4–8 klatek (ostry), 8–12 (zwykły); powyżej ok. 15 wygląda na pływanie | Rekomendacja |
| Przestrzelenie celu | brak liczby w źródłach | szczyt 2–3 klatki po dojściu, 5–15% poza cel | Rekomendacja |
| Uspokojenie | 12+ klatek dla ciężkich uderzeń (poradnik społecznościowy) | 6–10 klatek lekkie części, 12–18 ciało | Słabe źródło + rekomendacja |
| Obrót głowy | przykłady od 10–15 do 24 klatek | ostry 8–12 klatek z mrugnięciem w środku i lekkim łukiem w dół (2–4% wysokości głowy); zamyślony 24–30 | Rekomendacja |
| Martwy bezruch całej postaci | brak źródła | najwyżej 8–12 klatek | Rekomendacja |
| Usta względem dźwięku | animator Pixara: ok. 2 klatki wcześniej ([80.lv](https://80.lv/articles/7-tips-for-animation-beginners/)) | 2 klatki wcześniej | Źródło; inne podaje 1/8 s |
| Minimalny czas kształtu ust | „B” trzymane 2 klatki, potem otwarcie ([Pluralsight](https://www.pluralsight.com/resources/blog/software-development/proven-tips-animating-believable-lip-sync)) | min. 2 klatki, 3 dla zamkniętych (M/B/P, F/V); najwyżej jedna zmiana co 2–3 klatki | Źródło + rekomendacja |

Kontrola budżetu dla ujęcia 2-sekundowego (60 klatek), według badaczy: 5 klatek zamachu, 7 ruchu, 10 uspokojenia, czyli 22 klatki „akcji” i 38 klatek żywego przytrzymania. Proporcja mniej więcej jedna trzecia ruchu do dwóch trzecich trzymania to wygląd dobrej animacji oszczędnej.

### Nic nie rusza się naraz: opóźnienia części

Zasada ze źródeł: nie wszystko zaczyna i kończy ruch w tym samym momencie; cięższe części wloką się bardziej, lżejsze zatrzymują szybciej ([Tony White's Animator's Notebook](https://www.oreilly.com/library/view/tony-whites-animators/9780240813073/xhtml/18_Chapter10.xhtml), streszczenie). Technika polega na przesunięciu kluczy kolejnych części w czasie, coraz dalej w dół łańcucha ([Animation Mentor](https://www.animationmentor.com/?p=87279), streszczenie). Konkretnych liczb źródła nie podają, więc poniższe to rekomendacja startowa: biodra 0 klatek, tułów 1, ramię 1–2, głowa 2–3, przedramię 3, dłoń 4–5, luźne elementy (pasek gogli, kołnierz kurtki) 4–8 na sprężynie. **Oczy odwrotnie: wyprzedzają głowę o 2–4 klatki**, brwi wyprzedzają ciało o 1–2. Cały rozrzut jednej zmiany pozy powinien wynosić 4–8 klatek; mniej wygląda jak robot, więcej jak guma. W kodzie to proste: wartość części w klatce `f` liczy się jako `tor(f − opóźnienie)`, co pozostaje czystą funkcją klatki.

Symetria jest wrogiem. Animatorzy nazywają „bliźniaczeniem” (twinning) sytuację, gdy obie ręce robią to samo w tym samym czasie; lekarstwem jest złamanie symetrii i przesunięcie czasu ([Animation Mentor: gesty dłoni](https://www.animationmentor.com/blog/tutorial-how-to-animate-hand-gestures/), streszczenie). Rekomendacja: druga ręka 2–3 klatki później, 85–90% amplitudy, inny kąt końcowy o 5–10 stopni; w każdej pozie głowa przechylona przeciwnie do barków i ciężar na jednej nodze.

### Krzywe ruchu i sprężyny

Domyślna sprężyna Remotion ma masę 1, tłumienie 10 i sztywność 100 ([Remotion: spring()](https://www.remotion.dev/docs/spring)). Z obliczeń badaczy wynika, że daje to około 16% przestrzelenia ze szczytem w okolicach 11. klatki, czyli znane z tanich filmów „wszystko się trzęsie”. Poniższa tabela to ich własne wyliczenia ze standardowych wzorów, nie dane ze źródła.

| Sztywność | Tłumienie | Przestrzelenie | Szczyt (klatka) | Do czego |
|---|---|---|---|---|
| 100 | 10 (domyślne) | ok. 16% | ok. 11 | Nie używać na ciele |
| 180 | 16 | ok. 9,5% | ok. 9 | Kreskówkowa ręka, dłoń |
| 300 | 21 | ok. 9,5% | ok. 7 | Ostry gest |
| 300 | 24 | ok. 4,6% | ok. 8 | Głowa, tułów |
| 300 | 28 | ok. 1,5% | ok. 10 | Subtelny ruch |
| dowolna | 2 × √sztywność | 0% | – | Kamera, plansze, napisy |

Przydział krzywych (rekomendacja): zamach wolno, łagodnym wejściem i wyjściem; główny ruch „szybko na początku, wolno na końcu”; dojście z lekkim przestrzeleniem tylko na lekkich częściach (dłonie, głowa), nigdy na kamerze; oczy, usta i powieki skokowo, bez wygładzania. Klasyczna stała przestrzelenia 1,70158 daje około 10% ([Phaser: Back easing](https://docs.phaser.io/api-documentation/namespace/math-easing-back), streszczenie). Ruch dłoni i głowy ma iść po łuku, nie po prostej: obrót wokół stawu albo dodatkowe odchylenie w połowie drogi.

Opcjonalny smak „ręcznej roboty”: tradycyjna animacja trzyma zwykłe akcje „na dwójkach” (jeden rysunek na dwie klatki), a bardzo szybkie „na jedynkach” ([iD Tech](https://www.idtech.com/blog/what-does-animating-on-ones-twos-and-threes-mean), streszczenie). Remotion ma do tego gotową opcję `posterize` w `interpolate()` ([Remotion: interpolate()](https://www.remotion.dev/docs/interpolate)). Badacze proponują to dopiero jako eksperyment po teście prowadzącego: pozy na dwójkach w przytrzymaniach, jedynki w szybkich 3–6 klatkach zmiany, a kamera, napisy i usta zawsze na jedynkach.

### Warstwa życia i aktorstwo prowadzącego

Warstwa „życia” działa cały czas pod gestami. Oddech według animatorów zaczyna się nisko i przechodzi falą w górę, a brzuch, klatka, barki i głowa mają różne rytmy ([Animation Mentor](https://www.animationmentor.com/?p=87282), streszczenie). Rekomendacja liczbowa badaczy: cykl ok. 4 s, wdech 40% i wydech 60% cyklu, klatka piersiowa rośnie w pionie o ok. 2%, barki i głowa z opóźnieniem 3 i 5 klatek; do tego dryf głowy o 1–2 stopnie z szumu o dwóch częstotliwościach zamiast sinusoidy; co 3–6 s przeniesienie ciężaru. Amplituda tej warstwy ma wynosić najwyżej 10–15% amplitudy gestu i przygasać w trakcie gestu.

Gesty muszą wynikać z treści. Badania nad gestami towarzyszącymi mowie pokazują, że szczyt gestu trafia w akcentowaną sylabę ([Frontiers in Psychology 2018](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2018.01514/full), streszczenie; autorzy zaznaczają, że wyniki zależą od typu gestu i języka). Z tego badacze wyprowadzają regułę do kodu: przygotowanie 5–8 klatek przed akcentowanym słowem, uderzenie 3–5 klatek ze szczytem na sylabie akcentowanej albo 1–2 klatki przed nią, przytrzymanie do końca frazy (min. 10–15 klatek), powrót 8–12 klatek albo płynne przejście w następny gest. Postać **nie wraca do pozy spoczynkowej po każdym geście**, bo to daje efekt automatu do gier. Na jedno zdanie przypada jedna główna poza i najwyżej jeden akcent na podkreślone słowo (liczby, zaprzeczenia, puenta). Słownik gestów prowadzącego proponowany przez badaczy to dziesięć pozycji: prezentacja otwartą dłonią, wskazanie (oczy idą tam 3 klatki wcześniej), uderzenie akcentujące, liczenie na palcach, wzruszenie ramion, „małe kontra duże” dwiema rękami, zamyślenie z dłonią przy brodzie, nachylenie do widza, zdziwienie, kiwnięcie lub pokręcenie głową. Każdy gest ma warianty lustrzane i losową (z ziarnem) zmianę amplitudy ±15%, żeby powtórki nie były identyczne.

## Praca etapami z bramkami: tanie poprawki przed drogimi

### Kolejność etapów i dokumenty postaci

Studia pracują w stałej kolejności i każdy zatwierdzony etap coś „zamyka”: scenariusz zamyka słowa, animatik (pokaz slajdów z planszami zsynchronizowany z głosem) zamyka czas, a uwagi do zamkniętej warstwy są już zmianą zakresu ([Art of Styleframe](https://artofstyleframe.com/blog/motion-graphics-production-workflow/), [University of Warwick](https://warwick.ac.uk/wie/studentsengage/wieskillsfestival-ug/practicalskills/animations/part2/), streszczenia). Głos nagrywa się przed planszami, bo to on daje wszystkie czasy. Animatorzy najpierw oddają do akceptacji same pozy kluczowe („blocking”), a dopiero potem wygładzają ruch ([Blender Studio](https://studio.blender.org/tools/artist-guide/shot-production/animation), streszczenie). Dla Was oznacza to, że długości ujęć z prowadzącym powinny wynikać z czasów słów, a nie z szacunków, a pozy powinny być zatwierdzane jako nieruchome klatki, zanim agent zacznie je łączyć ruchem.

Dokumentacja postaci w studiu to arkusz modelowy: widoki z kilku stron, arkusz min, arkusz póz, tablica ust, paleta; odejście od niego nazywa się „off-model” ([Adobe](https://www.adobe.com/uk/products/firefly/discover/character-design-sheet.html), [Wikipedia: Model sheet](https://www.wikipedia.org/wiki/Model_sheet), streszczenia). Odpowiednik w kodzie, zaproponowany przez badaczy: plik ze stałymi stylu (kolory, grubości linii, kierunek światła) oraz kompozycje Remotion, które renderują „stykówki”, czyli jedną planszę ze wszystkimi minami, jedną ze wszystkimi ustami, jedną ze wszystkimi pozami, także jako czarne sylwetki. Raz zatwierdzone przez Was stykówki stają się **obrazami wzorcowymi**: po każdej zmianie w kodzie riga porównuje się je piksel po pikselu (np. biblioteką pixelmatch, [README](https://raw.githubusercontent.com/mapbox/pixelmatch/main/README.md)) i od razu widać, czy postać „odjechała” od wzorca.

### Samokontrola agenta: liczby tam, gdzie się da, oko tam, gdzie trzeba

Najmocniejsze dowody z literatury dotyczą sprawdzeń programowych. W systemie MoVer model generuje animację SVG i od razu program sprawdzający ją; poprawnych animacji było 58,8% bez poprawek i 93,6% po pętli poprawek ([MoVer](https://arxiv.org/abs/2502.13372), streszczenie). W LogoMotion porównywanie położenia warstw z celem i naprawa z podglądem obrazu podniosły skuteczność z 64% do 96% w czterech próbach, choć sama przewaga podglądu obrazu nad wersją bez niego nie była statystycznie istotna (p = 0,08); autorzy przyznają też, że sprawdzanie tylko ostatniej klatki przepuszcza błędy w środku ruchu ([LogoMotion](https://arxiv.org/html/2405.07065v2)). Wniosek badaczy: agent sprawdza geometrię liczbowo (czy części trzymają się w stawach, czy nic nie wychodzi z kadru, czy stopy stoją na linii podłoża), a oglądaniem klatek łapie to, czego geometria nie widzi (kolejność zasłaniania, brzydkie pozy pośrednie, nieczytelną sylwetkę), i ogląda **kilka klatek z każdego ruchu**, nie jedną. Dowodu, że oglądanie klatek mierzalnie poprawia właśnie animację postaci, nie znaleziono.

Recenzja ludzka w studiach odbywa się w kilku trybach: w normalnym tempie, w połowie tempa (widać rozkład ruchu), klatka po klatce (widać styki) i jako sylwetka; to samo ujęcie potrafi wyglądać dobrze w tempie i źle w zwolnieniu ([Cursa](https://cursa.app/en/page/polish-workflow-evaluation-playblasts-and-targeted-fixes), streszczenie). Poza powinna dać się odczytać jako czarna plama ([University of Washington](https://courses.cs.washington.edu/courses/cse459/03wi/HelpEtc/animCheck.html), streszczenie). Na gotowym pliku wideo ffmpeg potrafi wykryć zamrożone i czarne fragmenty oraz cięcia (filtry `freezedetect`, `blackdetect`, `scdet`); dokładne nazwy opcji trzeba potwierdzić lokalnie, bo dokumentacja ffmpeg była zablokowana. Wszystkie progi liczbowe w testach automatycznych są do kalibracji na Waszym materiale.

### Kadr pionowy i zasady YouTube

Liczby stref bezpiecznych dla Shorts pochodzą od firm trzecich i są ze sobą sprzeczne. Najczęściej powtarzany i najostrożniejszy zestaw to 288 px od góry, 672 px od dołu, 48 px z lewej i 192 px z prawej, czyli środkowe pole 840 × 960 px ([Socialync](https://www.socialync.io/tools/safe-zones/youtube-shorts), [AdWave](https://adwave.com/tools/safe-zones), streszczenia); inne serwisy podają pola znacznie większe. Rekomendacja: przyjąć pole ostrożne dla twarzy prowadzącego, dłoni wykonującej gest i napisów, a potem zweryfikować je raz, wgrywając niepubliczny testowy Short z siatką pikseli.

Animacja jako treść „wyraźnie nierealistyczna” nie wymaga oznaczenia treści zmienionej lub syntetycznej ([YouTube Help](https://support.google.com/youtube/answer/14328491?hl=en), streszczenie). Ryzykiem dla zarabiania nie jest użycie AI, lecz „treści nieautentyczne”: masowo produkowane filmy różniące się tylko powierzchownie ([TechCrunch](https://techcrunch.com/2025/07/09/youtube-prepares-crackdown-on-mass-produced-and-repetitive-videos-as-concern-over-ai-slop-grows), [YouTube: zasady zarabiania](https://support.google.com/youtube/answer/1311392?hl=en), streszczenia). Stały prowadzący i spójny styl to zwykła marka serii, ale to już interpretacja badaczy; aktualne brzmienie zasad warto przeczytać bezpośrednio, bo strony pomocy były zablokowane.

## Rekomendowany plan: od testu prowadzącego do pierwszego odcinka

Całość poniżej to rekomendacja badaczy złożona z ustaleń opisanych wyżej. Zgodnie z Waszym `CLAUDE.md` źródłem prawdy jest `PLAN.md`, więc ten plan powinien tam trafić jako kolejne kamienie milowe, a zmiana kontraktu `timeline.json` wymaga wpisu w sekcji 10.

### Stos

Rdzeń: Remotion 4.0.549, React, czysty SVG; `interpolate()`, `spring()`, `Easing`, `random()`; `@remotion/paths` i `@remotion/noise` w tej samej przypiętej wersji. W części Pythonowej: Rhubarb Lip Sync do ust (gdy będzie głos), vtracer wyłącznie do pomiaru wzorca, ffmpeg i porównywanie obrazów do testów. Odrzucone: Rive, Lottie, Skia, Spine, PixiJS, GSAP jako napęd riga, flubber do twarzy, Motion Canvas, żywe filtry SVG i rozmycie ruchu na postaci (uzasadnienia w tabeli w drugiej sekcji).

### Architektura riga

| Warstwa | Co zawiera | Zasada |
|---|---|---|
| 1. Styl | Paleta (granat obrysu, kolory płaskie, jeden ton cienia, krem światła kontrowego), grubości linii, kierunek światła, strefa bezpieczna | Jedno miejsce prawdy; żadnych kolorów wpisanych w części |
| 2. Szkielet | Drzewo stawów z długościami kości i osiami obrotu; funkcja FK liczy pozycje w scenie; IK dla rąk (i nóg, jeśli będą chodzić) | Czysta matematyka z testami jednostkowymi, bez Reacta |
| 3. Części | Ręcznie zakodowane kształty: głowa, gogle, tułów w bomberce, ramiona, rękawice (wymienne dłonie), nogi, buty | Każda część rysowana w układzie własnego stawu; dwa przejścia (obrys, potem wypełnienie); cień i światło przycięte maską; unikalne identyfikatory masek na kopię |
| 4. Twarz | Oczy z maską i powiekami, brwi, 9 ust, paralaksa obrotu głowy, zestaw min jako gotowe ustawienia | Usta i skoki oczu skokowo; miny jako nazwane zestawy liczb |
| 5. Poza | Słownik: nazwa części → kąt/przesunięcie/skala; biblioteka nazwanych póz i gestów | Pozy z góry niesymetryczne |
| 6. Silnik ruchu | Lista „uderzeń” (klatka, poza, czas, krzywa, zamach, przestrzelenie), opóźnienia części, warstwa życia, planista mrugnięć i wzroku, tor ust | `poza(klatka, dane ujęcia)` jako czysta funkcja; zero stanu między klatkami |
| 7. Sterowanie z osi czasu | Ujęcie z prowadzącym podaje: tekst, czasy słów, słowa akcentowane, gest, cel spojrzenia, minę | Agent pisze dane, nie nową animację od zera na każde ujęcie |

### Reguły domowe animacji

Pierwsze cztery mają oparcie w źródłach, reszta to rekomendacje do strojenia.

| # | Reguła | Liczba przy 30 fps |
|---|---|---|
| 1 | Mrugnij przed każdą kwestią; mrugnięcie zamyka się szybciej, niż otwiera | 2 / 1–2 / 3–4 klatki |
| 2 | Oczy prowadzą każdy ruch głowy; skoki wzroku są skokowe | Oczy 2–4 klatki przed głową; skok 2 klatki |
| 3 | Usta wyprzedzają dźwięk; kształty zamknięte zawsze widoczne | 2 klatki wcześniej; min. 2–3 klatki na kształt |
| 4 | Szczyt gestu trafia w akcentowaną sylabę | Szczyt na sylabie lub 1–2 klatki przed |
| 5 | Jedna poza na ujęcie lub zdanie, najwyżej jeden akcent na podkreślone słowo | Maks. 1 akcent na 20–30 klatek |
| 6 | Zmiana pozy krótka, potem żywe przytrzymanie | Zamach 4–6, ruch 4–10, uspokojenie 6–12; ok. 1/3 ruchu, 2/3 trzymania |
| 7 | Części nie ruszają naraz | Tułów 1, głowa 2–3, przedramię 3, dłoń 4–5 klatek opóźnienia |
| 8 | Nic nie rusza się liniowo; przestrzelenie tylko na lekkich częściach | Ciało: sztywność 300, tłumienie 24–28; dłonie: 300 / 21 |
| 9 | Postać nigdy nie jest całkiem nieruchoma | Bezruch maks. 8–12 klatek; oddech co ok. 4 s, mrugnięcia co 2–6 s losowo |
| 10 | Żadnych bliźniaczych rąk | Druga ręka +2–3 klatki, 85–90% amplitudy |
| 11 | Bez powrotu do pozy spoczynkowej między gestami | Gest przechodzi w gest albo trzyma do końca frazy |
| 12 | Prowadzący i kamera nie robią dużego ruchu jednocześnie | Odstęp min. 10 klatek |
| 13 | Losowość tylko z ziarnem; żadnych animacji CSS ani timerów | Wymóg Remotion, bez wyjątków |

### Bramki jakości

| Bramka | Co sprawdza | Jak | Kto zatwierdza |
|---|---|---|---|
| B0 Technika | SVG z maskami renderuje się poprawnie; ta sama klatka renderowana dwa razy i przy różnej liczbie kart jest identyczna | Jedna klatka testowa, porównanie plików | Agent |
| B1 Wierność | Poza neutralna zgadza się z PNG | Nakładka 50%, obraz różnicy, porównanie sylwetek | **Właściciel** („to ten sam chłopiec”) |
| B2 Stawy | Żaden staw nie pęka ani nie pokazuje szwu | Plansza z każdym stawem w skrajnych kątach; testy jednostkowe IK | Agent, rzut oka właściciela |
| B3 Arkusze | Miny, 9 ust, obrót głowy w 5 pozycjach, 8–10 póz, sylwetki | Stykówki; po akceptacji stają się wzorcem do porównań pikselowych | **Właściciel** |
| B4 Pozy kluczowe | Każda poza czytelna jako czarna plama, niesymetryczna, w strefie bezpiecznej | Stykówka póz ujęcia przed dodaniem ruchu; sprawdzenie obrysów liczbowo | Agent |
| B5 Ruch | Zgodność z regułami domowymi | Automatycznie z danych: czasy, opóźnienia, brak bezruchu ponad próg, brak skoków poza cięciami; wzrokowo: 6–8 klatek z każdego ruchu, przegląd w połowie tempa | Agent |
| B6 Usta | Zmiany ust nie spóźniają się względem dźwięku, brak zmian co klatkę | Porównanie czasów z listą Rhubarba; odsłuch 2–3 kwestii | Agent, potem właściciel |
| B7 Film | Pełny render bez zamrożeń, czarnych klatek, migotania | Wasze `studio.watch` i przegląd `review-video`, filtry ffmpeg | Agent, potem **właściciel** |

Limit napraw: w LogoMotion przyjęto cztery próby, ale Wasz `CLAUDE.md` każe zatrzymać się po dwóch próbach tego samego błędu i zapytać. Ta reguła ma pierwszeństwo; po dwóch nieudanych naprawach agent upraszcza ruch albo pyta.

### Kolejność budowy

| Krok | Co powstaje | Warunek przejścia dalej |
|---|---|---|
| 1 | Próba techniczna: jedna klatka z maską SVG, dwiema kopiami prostego kształtu i `@remotion/paths`; sprawdzenie, czy plik Rhubarba uruchamia się w kontenerze | B0 |
| 2 | Pomiar wzorca: z Waszych PNG paleta, grubość obrysu, proporcje (głowa do ciała), położenie stawów; zapis w pliku stylu | Liczby spisane, zgodne z PNG |
| 3 | Statyczny chłopiec w pozie neutralnej, zakodowany ręcznie część po części | B1 (pierwsza akceptacja właściciela) |
| 4 | Szkielet: FK, IK rąk, stawy w dwóch przejściach, wymienne dłonie | B2 |
| 5 | Twarz: oczy, powieki, brwi, 9 ust, paralaksa głowy z goglami, 6–8 min | B3 |
| 6 | Biblioteka: 8–10 póz i 10 gestów jako dane; stykówki jako obrazy wzorcowe | B3, B4 |
| 7 | Silnik ruchu: uderzenia, opóźnienia, krzywe, warstwa życia, planista mrugnięć i wzroku | Testy jednostkowe; B5 na pojedynczym geście |
| 8 | **Test prowadzącego (8–10 s, 1080×1920):** wejście, mrugnięcie, spojrzenie w kamerę, wskazanie obiektu z wyprzedzeniem wzroku, obrót głowy do 3/4, jedno zdanie z ruchem ust, wzruszenie ramion, żywe przytrzymanie do cięcia | B5, B6, B7; **decyzja właściciela: idziemy dalej, stroimy liczby albo zmieniamy podejście** |
| 9 | Strojenie po teście: korekta tabeli czasów i sprężyn okiem; ewentualna próba „na dwójkach” | Poprawiony test zaakceptowany |
| 10 | Lip-sync produkcyjny: gdy pojawi się głos, Rhubarb z tekstem kwestii → lista kształtów → tor ust z wyprzedzeniem i minimalnym czasem | B6 na prawdziwym głosie |
| 11 | Włączenie do potoku: typ ujęcia „wtrącenie prowadzącego” w `timeline.json` (z wpisem w sekcji 10 PLAN.md), jedno wtrącenie w istniejącym odcinku | B7 |
| 12 | Postacie do scen fabularnych na tym samym szkielecie i silniku (inne części, ten sam kod), potem pierwszy pełny odcinek | Pełny przegląd odcinka |

Krok 8 jest celowo mały i celowo wczesny. Zawiera po jednym egzemplarzu każdej trudnej rzeczy (gest, obrót głowy, kierunek wzroku, usta), więc jeśli któraś nie zadziała, wyjdzie to po kilku sekundach animacji, a nie po całym odcinku. Jedyną rzeczą, która wymaga Waszej decyzji przed krokiem 8, jest źródło testowego głosu: bez dźwięku usta można sprawdzić tylko metodą zastępczą z czasów słów, a wygenerowanie głosu w ElevenLabs wymaga Waszej wyraźnej zgody na wydanie kredytów.

## Wnioski

Najważniejsza zmiana w rozumieniu problemu jest taka, że „profesjonalna animacja w kodzie” nie jest kwestią znalezienia sprytniejszej biblioteki. Wszystkie rozważane silniki albo nie działają w tym kontenerze, albo odbierają agentowi wgląd w postać, a jedyne, co odróżnia dobrą wycinankę od taniej, to reguły czasu, które da się zapisać jako dane i sprawdzać automatycznie. To dobra wiadomość dla potoku opartego na agencie: surowy zestaw kilkunastu reguł domowych w duchu South Parku nadaje się do egzekwowania przez kod lepiej niż przez człowieka. Druga konsekwencja jest mniej wygodna: liczby w tym raporcie są w większości punktem startowym, nie normą branżową, więc pierwszy test prowadzącego posłuży głównie do ich strojenia, a Wasze oko pozostaje ostatecznym sędzią w trzech miejscach (wierność wzorcowi, arkusze postaci, gotowy klip).

Trzy rzeczy pozostają otwarte i tylko próba je rozstrzygnie: czy ręcznie kodowany SVG odda charakter Waszych PNG na tyle, by chłopiec był „ten sam”; czy paralaksa twarzy z goglami wytrzyma obrót do 3/4 bez dorysowywania osobnego widoku; oraz ile trwa render klatki z pełnym rigiem na 4 procesorach bez karty graficznej. Jeśli sieć zostanie otwarta dla dokumentacji Toon Boom, Adobe i Animation Mentor, warto zweryfikować u źródła zwłaszcza liczby mrugnięć i wyprzedzenia ust, bo tam źródła wtórne sobie przeczą.
