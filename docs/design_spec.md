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

**Photo.** Zdjęcie wypełnia kadr (`object-fit: cover`), punkt skupienia z `focus`. Gdy zdjęcie jest poziome
i kadrowanie ucięłoby obiekt: zdjęcie na pełną szerokość w środku, tło to to samo zdjęcie rozmyte 40 px i przyciemnione 45%.
Na dole gradient do `bg` (wysokość 700 px, krycie do 70%), żeby napisy były czytelne.
Ruch przez cały czas bloku: `push_in` skala 1.00→1.12 w stronę `focus`; `pull_out` odwrotnie; `pan_*` przesunięcie 6% szerokości.
Interpolacja liniowa z łagodnym startem (ease-out), bez sprężyny.

**Cutout.** Obiekt na tle `bg` z delikatną winietą, biały obrys 6 px, cień. Wejście: skala 0.85→1 sprężyną
(`damping 14`, `stiffness 170`) w 10 klatek, potem bezruch. Bez kołysania.

**PaperFigure.** Karta `paper`, szerokość 952 px, zaokrąglenie 10 px, obrót stały −1.2° lub +1.2° (naprzemiennie),
cień. Układ: pasek nagłówka (czasopismo, rok), rycina, pod spodem cytowanie i licencja. Wejście: przesunięcie z dołu 60 px + krycie w 8 klatek.

**QuoteCard.** Karta `paper` jak wyżej, bez obrotu. Cytat szeryfowy, pod nim cytowanie. Wyróżniona fraza dostaje
zakreślacz `highlight`, który **przesuwa się od lewej do prawej w 12 klatek** w chwili `cue` (nie od początku bloku).
Maks. 220 znaków cytatu; dłuższy to błąd walidacji.

**Chart.** Tło `bg`, bez siatki, bez legendy: etykiety bezpośrednio przy słupkach/punktach, jednostka w podtytule.
`bar`: słupki rosną kolejno, 12 klatek każdy, wartość liczona od 0. `line`: linia rysuje się przez `stroke-dashoffset`
w czasie między pierwszym a ostatnim cue bloku (albo w 45 klatek), punkty pojawiają się, gdy linia do nich dotrze.
`stat`: jedna liczba 220 px z licznikiem w górę przez 15 klatek, pod nią opis 44 px.
Pod wykresem zawsze źródło (28 px).

**Annotation.** Strzałka, okrąg lub podkreślenie rysowane kreską 8 px w kolorze akcentu przez 10 klatek, lekko nieregularna
ścieżka (SVG z ręcznie dobranymi krzywymi, nie idealna geometria). Etykieta fontem odręcznym pojawia się po dorysowaniu kreski.

**Captions.** 1–4 słowa na stronę, podział według pauz i interpunkcji. Aktywne słowo w kolorze akcentu, pozostałe białe.
Strona pojawia się bez animacji wejścia (twardo); dopuszczalne jedynie skalowanie aktywnego słowa 1.00→1.06 w 3 klatki.
Nigdy więcej niż 2 linie.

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
