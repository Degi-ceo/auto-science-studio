> Notes on a visual format observed on one channel. Kept only as a reference for layout and pacing ideas.
> Topics, structure and wording of episodes are our own; this file is not a specification.

# Channel Blueprint: Deconstructing `@doktor_z_tiktoka` for US/UK Automation

## 1. Core Positioning & Format Split
- **Channel Niche:** Evidence-based popular science ("hard science told by a chill PhD friend over coffee").
- **Two Synchronized Formats:**
  1. **Long-Form Essays (20–31 min):** Deep dives backed by 8–15 peer-reviewed sources (PubMed, Nature, Science, CDC, NASA) listed in the description.
  2. **Vertical Shorts (60–70 sec):** Fast-paced single-mechanism hooks designed to funnel viewers into long-form episodes.

## 2. The 5 Content Pillars (Universal Router)
1. **Weird Biology & Evolution (~35%):** Ticks, mosquitoes, axolotl 1968 head transplant, Ebola, rabies, homing pigeons.
2. **Medicine & Myth-Busting (~20%):** Osteopathy analysis, chronic Lyme myths, bug zapper efficacy (0.22% mosquitoes), oral garlic/vitamin B myths.
3. **Chemistry, Tech & Engineering (~15%):** Lithium-ion thermal runaway (`100°C -> 200°C`), battery black mass recycling, nuclear waste myths.
4. **Mathematics & AI (~10%):** Riemann Hypothesis proof + Lean formal verification, RSA encryption & quantum timelines.
5. **Space & Astrophysics (~20%):** Nancy Grace Roman Space Telescope (NRO spy optics), Dyson Swarms & Kardashev scale (0.73), Tabby's Star, Phobos rings.

## 3. Visual Architecture (7 Repeatable 2D Building Blocks)
Visuals change every **3–6 seconds** (~35–45% talking head, ~55–65% automated 2D overlays):
1. **Cold Open (0:00–0:45):** Dramatic macro B-roll or 3D/animation sequence + bold kinetic keywords before the host appears.
2. **Studio Talking Head:** Medium close-up with dual-tone lighting (warm amber key `#F59E0B` + cool cyan/purple rim `#38BDF8`), subtle 5–8% digital punch-in cuts every 1–2 sentences.
3. **Framed Media Cards (`FramedCard.tsx`):** Historical photos, Wikimedia species shots, or scientific diagrams inside a slightly distressed white border with drop shadow, slowly zooming (`1.0 -> 1.06`) over a blurred, panning background.
4. **Scientific Paper Highlighter (`1_fetch_assets.py`):** Screenshots from PubMed, Nature, Science, or NASA with a semi-transparent yellow highlighter box (`rgba(255, 230, 0, 0.45)`) over the key sentence.
5. **PNG Sticker Cutouts (`StickerCutout.tsx`):** Objects/animals isolated via `rembg` with a 4px white outer stroke, popping in with spring physics and a `pop` SFX.
6. **Dark Slate 2D Diagrams & Charts (`DataChart.tsx`):** Consistent `#0B151E` background with `#F59E0B` amber and `#38BDF8` cyan bars, lines, and giant stat callouts.
7. **Chapter Title Cards (`ChapterTitle.tsx`):** Dark Slate `#0B151E` screen with floating amber bokeh particles and bold sans-serif title.

## 4. Shorts Layout Specifics (1080x1920)
- Full-bleed vertical B-roll or Dark Slate card background.
- Circular Talking Head PiP (`TalkingHeadPiP.tsx`) in the upper-center/top-left during the hook and key reactions.
- Centered, bold 2–3 word dynamic captions (`ShortCaptions.tsx`) with zero dead air between sentences.

## 5. Five-Act Script Structure (Long-Form)
1. **Act 1 — Scale or Contrast Hook (0:00–0:45):** Shocking stat or perspective flip.
2. **Act 2 — Debunking Popular Myths (15–20%):** Dismantling common misconceptions early.
3. **Act 3 — Core Mechanism + Vivid Analogies (40–50%):** Translating hard biochemistry/physics into everyday metaphors (e.g., Li-ion battery = pumped-storage hydropower plant; mosquito proboscis = 6 surgical needles).
4. **Act 4 — Concrete Experiments & Numbers (15–20%):** Citing specific universities, sample sizes, and unexpected experimental setups.
5. **Act 5 — Actionable Takeaway / Nuanced Conclusion (10%):** Evidence-backed summary without sensationalist panic.
