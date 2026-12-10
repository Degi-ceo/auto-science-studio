# Styl animowany: przegląd i plan naprawy

Dotyczy gałęzi `claude/animated-experiment`, katalog `remotion/src/toon/`, test `HybridTest` (12 s).
Zasada: nie powstaje cały odcinek, dopóki każdy element z sekcji 3 nie przejdzie swojej bramki.

## 1. Co zostaje

- Kierunek: gospodarz + prawdziwe źródła + animowane sceny tam, gdzie narrator opowiada, co ktoś zrobił.
- Reguła wyboru ujęcia: źródło (kto/co jest prawdziwe), scena (ktoś coś zrobił), gospodarz (pytanie, żart, opinia).
- Tempo cięć: średnio 1,5 s, najdłuższe 2,2 s.
- Gruby kontur, cieniowanie dwoma tonami, ciepłe światło w tle.
- Hełm gospodarza i oliwkowa koszula jako znak rozpoznawczy.

## 2. Co jest złe

### Postacie
1. Gospodarz to koło, pudełko i rurki. Ręce i nogi są rurkami stałej grubości bez łokci i kolan, dłonie to kulki. Nie da się nim zagrać gestu.
2. Mimika jest przełącznikiem pięciu gotowych min. Miny nie przechodzą jedna w drugą, usta nie ruszają się do słów, głowa nie obraca się.
3. Uczony z epoki jest narysowany w innych proporcjach i innym stylem niż gospodarz. Wyglądają jak z dwóch różnych filmów. Ręka z lupą to wygięty makaron, a w kadrze nie idzie, tylko się wsuwa.
4. Aksolotl ma tułów z dwóch elips i kikuty bez palców. Brak płetwy grzbietowej, która jest jego cechą.

### Tła i rekwizyty
5. Pracownia to brązowy gradient, prostokąty na półkach i prostokątne akwarium. Brak perspektywy, faktury i szczegółów epoki.
6. Rozmyte bloki na pierwszym planie wyglądają jak błąd renderu i zasłaniają stopy postaci.
7. Ujęcie z książką: płaska książka w brązowej pustce, szkic kijanki przechodzi przez grzbiet, pieczątka wisi w powietrzu.
8. Ujęcie z lupą: czarna pustka dookoła.

### Kadr i typografia
9. Dolne 35–40% kadru jest puste prawie w każdym ujęciu.
10. Napis‑nagłówek powtarza słowo w słowo podpis lektora („FEATHERY GILLS” i „feathery gills”). Dwa systemy tekstu walczą ze sobą.
11. Podpisy zasłaniają postacie (nogi uczonego, akwarium), a „…RIGHT?” zasłania usta gospodarza.
12. Każde ujęcie ma inną paletę (brąz, czerń, krem, brąz, fiolet). Nie ma wspólnego klucza kolorów.

### Ruch
13. Ruch to przesunięcia liniowe i sinusy. Brak zapowiedzi ruchu, przestrzelenia, dogonienia (włosy, chusta, skrzela), brak cyklu chodu.
14. Wszystko porusza się idealnie gładko w 30 kl./s, przez co wygląda jak prezentacja, nie kreskówka.
15. Jedyne przejście to biały błysk.
16. Źródła (zdjęcie, rycina) są wklejone na pełny ekran i nie należą do świata gospodarza.

### Wygląd ogólny
17. Czysty wektor: idealne krzywe, gładkie gradienty, zero faktury. To wygląda jak szablon, nie rysunek.

### Kod
18. Współrzędne wpisane na sztywno w każdym ujęciu, czasy cięć na sztywno zamiast z `timeline.json`.
19. `Pop` zdefiniowany dwa razy, `Naturalist.tsx` martwy, brak testów.

## 3. Plan (kolejność i bramki)

Każdy etap kończy się arkuszem lub krótką pętlą ruchu obejrzaną w pełnej rozdzielczości.

### Etap A. Biblia stylu (`style.ts`)
- Jedna paleta: atrament, papier, 3 akcenty; klucz kolorów na porę dnia.
- Trzy grubości linii: kontur 9, kształt wewnętrzny 6, detal 4.
- Jedno światło (lewa góra), cień jako kształt, cienka kontra po prawej.
- Faktura: ziarno papieru na całym kadrze i lekko „drżąca” kreska na postaciach.

### Etap B. Gospodarz v2 (szkielet)
- Kończyny z łokciem i kolanem, liczone od celu dłoni/stopy; zwężane, z podwiniętym rękawem.
- Dłonie z kciukiem i palcami: otwarta, wskazująca, pięść, chwyt.
- Twarz jako liczby: wysokość i kąt brwi, powieki, źrenice, kształt ust. Miny przechodzą płynnie.
- Obrót głowy (pozorne 3D), ruch ust do słów, mruganie, oddech.
- Chusta i torba jako elementy, które „doganiają” ruch.
- Pozy jako dane; przejścia sprężyną z zapowiedzią i przestrzeleniem; postać animowana co 2 klatki.
- Bramka: arkusz póz, arkusz min, pętle: stanie, machanie, wskazanie, zaskoczenie, chód.

### Etap C. Postać z epoki na tym samym szkielecie
- Te same proporcje i dłonie co gospodarz, inny kostium (surdut, kamizelka, fular) i głowa.
- Bramka: obie postacie obok siebie wyglądają jak z jednego filmu.

### Etap D. Aksolotl v2
- Płaska szeroka głowa, płetwa grzbietowa do końca ogona, łapy z palcami, skrzela falujące z opóźnieniem.
- Cykl pływania, parametr zaniku skrzeli (przeobrażenie).
- Bramka: arkusz + pętla pływania.

### Etap E. Scenografia
- Pracownia 1865 i gabinet gospodarza z perspektywą, rekwizytami i światłem (snop światła, kurz).
- „Biurko źródeł”: zdjęcia i ryciny jako fizyczne odbitki przypięte w świecie gospodarza, z cieniem i taśmą.
- Bramka: puste tła wyglądają dobrze bez postaci.

### Etap F. Typografia i kadr
- Jeden system: podpisy lektora z głównego pipeline'u; nagłówek tylko wtedy, gdy dodaje informację, której lektor nie mówi.
- Strefy: góra na nagłówek, środek na akcję, dół na podpis; postać wypełnia kadr.

### Etap G. Ruch kamery i przejścia
- Kamera z głębią, lekkim dryfem i szarpnięciem przy uderzeniach.
- Przejścia: szybki najazd, cięcie na ruchu, przejście przez lupę.

### Etap H. Ponowny test 12 s
- Te same zdania co w `HybridTest`, nowy zestaw. Porównanie klatka w klatkę ze starym.
- Dopiero po akceptacji: włączenie do pipeline'u (nowy typ ujęcia, wpis w PLAN.md §10) i cały pilot.

## 4. Ograniczenia, o których trzeba pamiętać

- Wszystko jest rysowane w kodzie (SVG). Poziom docelowy: czysta kreskówka telewizyjna, nie ręcznie malowana animacja kinowa.
- Efekty WebGL nie działają w tym kontenerze; faktura i rozmycia idą przez filtry SVG, co wydłuża render.
