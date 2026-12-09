# Auto-Science Studio — instrukcje dla modelu

Źródłem prawdy jest `PLAN.md`. Przeczytaj go przed jakąkolwiek zmianą.

- Rób jeden kamień milowy naraz, w kolejności z `PLAN.md` sekcja 6. Stan jest w sekcji 9.
- Po kamieniu: test akceptacji → odhacz w sekcji 9 → wpis w sekcji 10, jeśli coś odbiega od planu → commit.
- `AGENTS.md`, `PROJECT_MAP.md`, `README.md`, `CHANNEL_BLUEPRINT_DOKTOR.md` są nieaktualne do czasu M7.
- Kontrakty `script.json` i `timeline.json` (sekcja 4) zmieniaj tylko z wpisem w sekcji 10.
- Żadnych cichych fallbacków: brak assetu, licencji lub cytatu to błąd z kodem wyjścia ≠ 0.
- Przed kodem Remotion sprawdź API w Context7. Wszystkie pakiety Remotion w tej samej, przypiętej wersji.
- Po każdej zmianie wizualnej wyrenderuj klatki i obejrzyj je narzędziem Read.
- Przeglądarka do renderu: `/opt/pw-browsers/chromium`. Nie uruchamiaj `playwright install`.
- Sieć jest ograniczona do listy hostów (PLAN.md sekcja 5). Zablokowany host: nie szukaj obejścia, zapytaj użytkownika.
- Nie wydawaj kredytów użytkownika (ElevenLabs, Higgsfield, Replicate) bez jego wyraźnej zgody na konkretne wywołanie.
- Pole `meta.reviewed` w skrypcie ustawia tylko użytkownik.
- Ten sam błąd po 2 próbach: zatrzymaj się, opisz w sekcji 10, zapytaj.
- Odpowiadaj użytkownikowi po polsku.
