# Zasoby kanału (stałe między odcinkami)

- `host/` — pozy prowadzącego, przezroczyste PNG. Rysunki: paczka Gemini od właściciela kanału
  (grudzień 2026), wycięte z tła `#FF00FF` przez `python -m studio.chroma`. Poza `smug` ma
  dodatkowo przebarwioną kreskę z brązu na granat, żeby pasowała do reszty.
- `props/` — rekwizyty z tej samej paczki.
- `bg/` — tła 1080×1920 z tej samej paczki.

Render Remotion czyta je z `episodes/<slug>/assets/{host,bg}/` (kopia; katalog `assets/` jest poza gitem).
