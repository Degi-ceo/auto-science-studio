# Specyfikacja wyglądu i ruchu (short 1080×1920, 30 fps)

Obowiązuje w M3 i M6. Wartości są punktem startu: po obejrzeniu klatek wolno je korygować,
ale zasady z sekcji 1 i 7 są twarde. Wszystkie stałe trzymaj w `remotion/src/theme.ts`.

## 1. Zasady

1. Jeden bohater kadru. W danej chwili na ekranie jest jedna rzecz do patrzenia plus napisy.
2. Akcent (`#F59E0B`) najwyżej w jednym miejscu kadru naraz: aktywne słowo napisów **albo** liczba **albo** adnotacja.
3. Żaden element nie rusza się w pętli. Ruch ma początek, koniec i powód (wejście, najazd na szczegół, rysowanie).
4. Domyślne przejście między blokami to twarde cięcie. Bez crossfade'ów, bez „whoosh" na każdym cięciu.
5. Nie każde zdjęcie w ramce. Zdjęcia wypełniają kadr; ramkę (kartę) mają tylko dokumenty: ryciny i cytaty.
6. Tekst na ekranie nie powtarza napisów. `on_screen_text` to liczba, nazwa lub data, nie zdanie.

## 2. Siatka i strefy

- Marginesy boczne: 64 px.
- Strefy bez ważnych treści (interfejs aplikacji): góra 220 px, dół 420 px, prawa krawędź 140 px.
- Napisy: środek bloku tekstu na y = 1290 px.
- `on_screen_text`: górna tercja, środek na y = 420 px.
- Podpis źródła obrazu (`CreditLine`): lewy dolny róg strefy treści, x = 64, y = 1470.

## 3. Typografia

Fonty instalowane z npm (`@fontsource/*`), ładowane lokalnie.

| Rola | Font | Waga | Rozmiar | Uwagi |
|---|---|---|---|---|
| Napisy | Inter | 800 | 68 px | wersaliki wyłączone, obrys 8 px `#0B151E`, bez tła |
| `on_screen_text` | Inter Tight | 900 | 96 px (liczby 150 px) | wersaliki, odstęp liter −1% |
| Cytat na karcie | Source Serif 4 | 500 | 46 px | interlinia 1.35 |
| Cytowanie / podpis ryciny | Inter | 500 | 28 px | kolor `#475569` na jasnej karcie |
| Podpis źródła obrazu | Inter | 500 | 22 px | biały, krycie 60%, cień |
| Adnotacja odręczna | Caveat | 700 | 64 px | kolor akcentu |

Tekst dłuższy niż 2 linie w `on_screen_text` to błąd układu: zmniejsz font do min. 72 px, potem zgłoś ostrzeżenie.

## 4. Kolory

`bg #0B151E`, `accent #F59E0B`, `accent2 #38BDF8` (tylko druga seria na wykresie), `text #F8FAFC`,
`paper #F4F1EA` (karty dokumentów), `ink #0F172A` (tekst na karcie), `highlight rgba(255,220,0,0.55)`.

## 5. Komponenty

**Photo.** Zdjęcie zawsze wypełnia cały kadr 1080×1920 (`cover` wokół `focus`), bez rozmytego pasa.
Oznaczenia mają `x`, `y` w ułamkach obrazu i przesuwają się razem z nim. Ziarno filmowe i winieta (`Grain`, CSS/SVG).
Gradient przyciemnia górę i pas napisów (52–86% wysokości). Ruch przez całe ujęcie: `push_in` 1.00→`zoom` (domyślnie 1.15),
`pull_out` odwrotnie, `pan_*` ±40 px przy skali 1.12; krzywa `bezier(0.33, 0, 0.2, 1)`.
Na cięciu punch-in: ujęcie wchodzi o 6% za blisko i dochodzi do skali sprężyną w ok. 10 klatek.

**Cutout.** Obiekt na tle `bg`, bez obrysu, z cieniem; z maski zostaje tylko największy kształt (resztki tła odpadają).
Wejście: skala 0.85→1 sprężyną (`damping 14`, `stiffness 170`), lekki obrót −3°.

**Scene (rysunek).** Styl tablicy przyrodniczej z XIX wieku, wspólny dla wszystkich scen (`scenes/parts/plate.tsx`):
papier `#F3EDE0` z podwójną ramką, tytuł tablicy kapitalikami szeryfowymi, kontur atramentem z lekkim drżeniem
(filtr `ink`), wypełnienia jak akwarela z nierównym brzegiem (filtr `wash`), podpisy odręczne w sepii z linią odnośnika
do części, którą nazywają; jeden podpis naraz. Na dole „Schematic, not to scale · źródło”. Zwierzęta i obiekty rysowane
anatomicznie (np. `parts/Axolotl.tsx`: skrzela z nitkami, bruzdy żebrowe, palce), nigdy jako emotka z buzią.
Kontur rysuje się na wejściu (ok. 18 klatek), potem tylko drobny ruch (falowanie ogona, pęcherzyki, mruganie).

**PaperFigure.** Karta `paper`, szerokość 952 px, zaokrąglenie 10 px, obrót stały −1.2° lub +1.2° (naprzemiennie),
cień. Układ: pasek nagłówka (czasopismo, rok), rycina, pod spodem cytowanie i licencja. Wejście: przesunięcie z dołu 60 px + krycie w 8 klatek.

**QuoteCard.** Pełna strona papieru `paper` na cały kadr, z delikatną winietą. Duży cudzysłów 220 px w kolorze akcentu,
cytat szeryfowy 80 px, pod nim cytowanie 32 px. Wejście sprężyną, potem powolne przybliżenie 1.00→1.06.
Wyróżniona fraza dostaje zakreślacz `highlight`, który **przesuwa się od lewej do prawej w 12 klatek** w chwili `cue`.
Maks. 220 znaków cytatu; dłuższy to błąd walidacji.

**Chart.** Tło `bg`, bez siatki, bez legendy: etykiety bezpośrednio przy słupkach/punktach, jednostka w podtytule.
`bar`: słupki rosną kolejno, 12 klatek każdy, wartość liczona od 0. `line`: linia rysuje się przez `stroke-dashoffset`
w czasie między pierwszym a ostatnim cue bloku (albo w 45 klatek), punkty pojawiają się, gdy linia do nich dotrze.
`stat`: jedna liczba 220 px z licznikiem w górę przez 15 klatek, pod nią opis 44 px.
Pod wykresem zawsze źródło (28 px).

**Annotation.** Strzałka, okrąg lub podkreślenie rysowane kreską 8 px w kolorze akcentu przez 10 klatek, lekko nieregularna
ścieżka (SVG z ręcznie dobranymi krzywymi, nie idealna geometria). Etykieta fontem odręcznym pojawia się po dorysowaniu kreski.

**Captions.** 1–3 słowa i maks. 18 znaków na stronę, 88 px, obrys 12 px w kolorze `bg`. Strona wchodzi sprężyną
(skala 0.82→1 w ok. 8 klatek). Aktywne słowo w kolorze akcentu i skali 1.08. Nigdy więcej niż 2 linie.

**TitleCard.** Tło `bg`, tekst 96 px, cienka linia akcentu 6 px nad tekstem. Maks. 1,5 s. Nigdy jako pierwszy blok.

**CreditLine.** Zawsze widoczny, gdy obraz ma autora. Format: `Autor / CC BY-SA 3.0`. Maks. 60 znaków, potem skrót z wielokropkiem.

## 6. Dźwięk

Głos −14 LUFS. Efekty maks. 3 na short, −18 dB względem głosu, tylko na cue. Muzyka opcjonalna, −20 dB pod głosem.
Przed puentą dopuszczalna cisza 300–500 ms bez żadnego ruchu w kadrze.

## 7. Lista kontrolna przy oglądaniu klatek

Dla każdej klatki odpowiedz tak/nie:

1. Czy widać od razu, na co patrzeć?
2. Czy cały tekst mieści się w strefie treści i nic go nie ucina?
3. Czy napisy nie nachodzą na `on_screen_text`, adnotację ani podpis źródła?
4. Czy akcent występuje tylko w jednym miejscu?
5. Czy obraz przedstawia dokładnie to, o czym mówi narracja w tej sekundzie?
6. Czy podpis źródła jest czytelny i prawdziwy?
7. Czy dwa kolejne bloki różnią się układem lub ruchem?

Każde „nie" to poprawka przed uznaniem kamienia za zaliczony.
