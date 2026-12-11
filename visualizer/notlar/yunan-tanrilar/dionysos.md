# Dionysos log

- Scene: visualizer/scenes/dionysos.json · Layers: art/katmanlar/dionysos/ · Cover: 12.Dionysos-1672.png
- First god with extra GPT layers aligned to the cover (notlar/katman_hizala.py): 03-gok-parilti, 03b-ay (moon), 07-asa-kadeh, 07b-altin-suslemeler, 07c-eller-on (hands over the staff and cup, polygons drawn by hand).
- Order: figure, staff-cup, hands-front.
- Opening not yet built from darkness (real "lit from the first frame" warning).
- 2026-12-11: loud parts no longer burn out (gain/glow lowered on staff-cup, gold ornaments, column capitals, hands, moon, halo); title shadow 1.0, gain 1.1; breathe 0.006, staff-cup/ornaments/hands use `follow: dionysos`. Rule lint clean. Preview with Hera.mp3 (no Dionysos track yet).
- 2026-12-11: moving parts added: waterfall streaks (`selale`), light climbing the staff (`asa-isik`), swirl in the wine (`sarap`), drops leaping from the cup (`damlalar`). New engine effects `stream` and `spray`; layer cuts made by notlar/dionysos_hareket.py (08-*.png).
- 2026-12-11: halo split (notlar/dionysos_hale.py): closed vine ring `09-hale-halka.png` turns (80 s a turn, solid paint); 10 grape bunches and 10 leaves are their own static layers that bloom one by one from 3 s, then re-bloom every 48 s (new motion `bloom`). The user calls the grapes "roses".
