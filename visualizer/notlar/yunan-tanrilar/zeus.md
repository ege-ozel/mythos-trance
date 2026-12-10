# Zeus log

- Scene: visualizer/scenes/zeus.json · Layers: art/katmanlar/zeus/ · Cover: 1.Zeus.png · Audio: `D:\Titled Projekts\ab-Youtuber\MYTHOLOGY\Greek Mythology\Zeus' Wrath.mp3` (WAV copy zeus_wrath.wav in visualizer/out)
- Full video `visualizer/out/zeus/zeus_full.mp4` was taken 06 Dec, BEFORE the halo changes (fast spin, swing, red burst): needs a re-render.
- Lightning phases 0–4 (ince, orta, faz1..faz4), default faz3, `*-cakma` peak copies; details in ../yunan-cildi.md. Template for Poseidon item 2.
- Halo size is chosen per god so the ring never cuts the title (Zeus 1.73 cut it).
- Open from the 08 Dec Opus review (not applied): dark start, full fade-out at the end (post.frag outro 0.4 -> 1.0), title/ornament to Hera's layout, lightning turning into a flat white band at the peak.
- Known: opening "lit from the first frame" warning is real here.

## Quality pass (2026-12-09)
- Breathe limit 0.006 / >= 10 s for figure, title, ornament (Zeus figure 5 -> 10 s; titles and top ornaments 0.012 -> 0.006). Engine now fades in from black (4 s) and out to black (8 s). See `../kalite-sistemi.md`.

- Zeus: living bolts `simsek-canli` (bolt above the fist, `05b-f01..f10`) and `simsek-on-canli` (front bolt, `07b-f01..f10`), 10 GPT frames each from one sheet, cycling every half beat via `looks.files`, run alongside the old bolts (user 2026-12-10). Sheets: `05b-simsek-sheet.png`, `07b-simsek-on-sheet.png`.

- Zeus living bolts v2 (2026-12-10): stronger body variation (sheets `05c`/`07c`), old steady bolts (`simsek-faz3`, `simsek-on-faz3`) and old flash layers (`faz4`, `cakma`) removed, hand junction anchored with ~90 px of the original kept fixed (`visualizer/notlar/zeus/simsek_kare.py`). Gray haze came from the removed flash layers.

- Look clock options (opt-in, `looks`): `ease_out_bars` (last N bars of a section the change rate falls up to 6x) and `still_in_breaks` (no change in breaks). Zeus bolts: `every_bars` 0.0625, `glide_bars` 0.0625, `ease_out_bars` 4, `still_in_breaks` true (2026-12-10).

- 2026-12-10 (kullanıcı): tepe anlarda şimşek patlıyordu, kısıldı. `simsek-canli` / `simsek-on-canli` gain [0.55, 0.88] glow 0.15; `simsek-kollar` [0.75, 0.92] / 0.22; `simsek-kollar-cakma` [0.25, 0.65] / 0.26. 196. sn beyaz alan %3.26 -> %2.6.
