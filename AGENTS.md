# AGENTS.md

Instructions for coding agents working in this repository. The full project guide is in [CLAUDE.md](CLAUDE.md); this file holds the visualizer review workflow.

## Visualizer: scene quality check before review

- Before a scene review (by the user, Opus or a subagent), run `python visualizer/notlar/kalite_kontrol.py visualizer/scenes/<god>.json --still <frame.png>` and fix or explain what it reports. It measures registration against the cover, see-through objects, bottom-strip gaps, edge exposure under drift, layers with no music reaction, unused layer files, looks that must stay in sync, opacity keys, layers lit from the first frame, and brightness / blown-highlight share of a still. It changes nothing.
- Give a reviewing agent its output, a few frames and the diff of what changed, so the agent only judges how the scene looks. Known false alarms are listed in `visualizer/notlar/yunan-cildi.md` (sparse light layers, thin title and ornament lines).
- This script is not a test: write no new tests (see the visualizer rules), but still run the existing suite (`python -m unittest discover -s visualizer/tests -t .`).
