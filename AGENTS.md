# AGENTS.md

Instructions for coding agents working in this repository. The full project guide is in [CLAUDE.md](CLAUDE.md); this file holds the visualizer review workflow.

## Visualizer: scene quality check before review

- Before a scene review (by the user, Opus or a subagent), run `python visualizer/notlar/kalite_kontrol.py visualizer/scenes/<god>.json --still <frame.png>` and fix or explain what it reports. It measures registration against the cover, see-through objects, bottom-strip gaps, edge exposure under drift, layers with no music reaction, unused layer files, looks that must stay in sync, opacity keys, layers lit from the first frame, and brightness / blown-highlight share of a still. It changes nothing.
- Give a reviewing agent its output, a few frames and the diff of what changed, so the agent only judges how the scene looks. Known false alarms are listed in `visualizer/notlar/yunan-cildi.md` (sparse light layers, thin title and ornament lines).
- This script is not a test: write no new tests (see the visualizer rules), but still run the existing suite (`python -m unittest discover -s visualizer/tests -t .`).

## Visualizer: quality system and motion limits (user decision, 2026-12-09)

- Full system: `visualizer/notlar/kalite-sistemi.md` (checklist, method, audit, what is still open). Reference gods that set the bar: Tengri, Erlik, Zeus, Poseidon.
- `kalite_kontrol.py` starts with a **rule lint**; it must report "clean" (or each line must be explained in the god's log) before any review. It flags: opacity below 1, bass pulses on the figure or its lights (Greek volume: anywhere but title and ornament), breathe beyond the limit, copied breathe instead of `follow`, warping effects.
- **Slow breathe is allowed** on figures, titles and ornaments, with one limit: period >= 10 s and amount <= 0.006. Anything faster or larger is a pulse.
- The engine fades every video in from black (`Engine.intro_seconds`, 4 s, set by `render.py`) and out to black (last 8 s, titles included). Do not add scene-level fixes for this.
- Take review stills with the god's **own final WAV**, never another god's track, and pick calm, mid and peak frames by loudness, not fixed seconds.
- Judge continuity within a volume: Turkic scenes react to kick/bass, Greek scenes to loudness.

## Reply style: brief (user decision, 2026-12-10)

- Short, plain replies: what was done, result, one question only if needed. No long explanations, no option surveys, no recaps of decisions made on the way. Not the caveman skill, just brief.
- Take small decisions without explaining them. Give detail only when the user asks ("elaborate", "brainstorm", "explain", "what do you think").
- Trial period: keep it until the user changes it.
