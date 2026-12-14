# Follow-up session: custom motion animations (written 2026-12-14)

Paste everything under the line into a new session in `D:\CodeSpace\MythosTrance`.

---

Work on **custom motion animations** for the Mythos Trance visualizer: movement made for each god and its painted art, beyond the current glow, drift and spin. Start with **Tengri**.

**Read first**
1. `CLAUDE.md` (visualizer rules) and `visualizer/notlar/handoff.md`, then the latest entries of `visualizer/notlar/durum.md`.
2. The research report `D:\CodeSpace\js-sound-visualizer\reports\Audio visualizer technology options.md` (from the session "Visualizer technology research"; raw notes in `research_notes\` there). Treat its advice as input, not as decisions.
3. `visualizer/notlar/kalite-sistemi.md` and `guc-egrisi.md` for how motion follows the music.

**From the report, what matters here**
- Motion should know where the track is: groove, break, build, drop; change one thing every 8-16 bars; use the one-bar silence as a stop.
- Kick drives snapping things, bass and pads slow things, hats fine texture. Keep breaks quiet.
- Motion by light, flow and glow, not by bending painted shapes.
- The Python renderer stays the tool for YouTube videos; a browser version is a separate, later project.

**Rules that still hold**
- No warping of painted art; no kick, bass or breathe pulses on the god's figure; opacity stays 1 (dim with brightness); slow breathe only with period >= 10 s and amount <= 0.006; nothing that flashes in less than a few seconds; no new tests (run the existing suite).
- Ask before breaking one of these for an experiment.

**How to work**
- First show me 2-3 motion ideas for Tengri (eye, nebulae, symbols, figure's staff, mountain water), each with what moves, what drives it and what it costs. I pick.
- Then a short preview (10-20 s, both wide and vertical) before any full render. Keep the current full videos; write new ones beside them.

**Where things stand**
- Full videos of Tengri and Erlik were re-rendered on 2026-12-14 (dotted İ, bolder Tengri title, fixed sword and ornament); old ones are `*_full_eski_2026-12-12.mp4`. Tulpar's is from 12-12.
- Vertical Short for Tengri: `visualizer/notlar/tengri_dikey.py` (`--video` renders about 20 s to `visualizer/out/tengri/tengri_short.mp4`). I liked it on mobile. Erlik and Tulpar have no vertical version yet. The `*_mobile_preview.mp4` files are old crops.
- The 12-14 work is committed on `feat/tengri-visualizer` (not pushed). Commit only when I ask.
- Music work is separate: `visualizer/notlar/psytrance-study.md`.
- Reply briefly and plainly.
