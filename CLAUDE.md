# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project status

The landing page is implemented (index.html + style.css + script.js + assets/img/); docs/site-rehberi.md remains the copy source of truth for any future content edits.

## What this is

A static landing page for the **Mythos Trance** YouTube channel (Turkic mythology-themed AI music via Suno), deployed on **GitHub Pages**, used as a zero-cost "smoke test" to gauge audience interest in a merch/wallpaper collection before building real e-commerce.

No backend. No build step is implied by the guide — plain static HTML/CSS/JS is the expected stack unless the user decides otherwise.

## Architecture (from the guide)

The whole site is one conversion funnel:

```
YouTube video → landing page → [story section | art gallery | "Buy/Download" CTA]
                                                        │
                                                        ▼
                                        fake-door modal (no payment, email capture only)
```

Key implementation points:
- **CTA buttons** fire GA4 events inline via `onclick` (e.g. `gtag('event', 'click_merch_test', {...})`) rather than a separate JS event-binding layer — keep this pattern for any new tracked buttons.
- **Microsoft Clarity** snippet goes in `<head>` for scroll/heatmap tracking; the guide's snippet uses a placeholder `YOUR_CLARITY_PROJECT_ID` that must be replaced with a real project ID before deploy.
- Clicking a purchase CTA must **never** ask for payment/card info — it opens an honest "still in production, leave your email" modal (this is the smoke-test/fake-door mechanic; don't build real checkout).
- Content is themed in waves: Turkic gods first (Tengri, Kayra Han, Umay Ana), with Greek and Egyptian mythology "volumes" planned as later sub-pages reusing the same HTML structure — design markup/CSS to be theme-swappable (text + images only) rather than hardcoding Turkic-specific assumptions into layout code.

## Conventions

- All user-facing copy is in Turkish and must match [docs/site-rehberi.md](docs/site-rehberi.md) exactly (hero headline/subhead, mythology story blocks, modal text) — this is marketing copy under test, not placeholder text to improve on.
- Analytics IDs (GA4, Clarity) are placeholders in the guide — treat any hardcoded placeholder ID found in code as a signal to check with the user before deploy, not a bug to silently "fix."

## Deploy checklist

Live at https://psymore.github.io/mythos-trance/ (repo: github.com/psymore/mythos-trance, GitHub Pages deploying from the `master` branch, root folder). Remaining placeholders (never guess real values for these):
- ~~`index.html` head: GA4 Measurement ID~~ — done (`G-6JFXYJS6KR`).
- ~~`index.html` head: Microsoft Clarity Project ID~~ — done (`xqinombeoo`).
- ~~`script.js`: Supabase Project (API) URL~~ — done.
- ~~`script.js`: Supabase Publishable (anon) key~~ — done.
- Supabase `signups` table: do not add SELECT/UPDATE/DELETE policies for the `anon` role — the anon key is safely embedded in client JS only because RLS restricts it to INSERT-only (see `docs/supabase-schema.sql`); adding a read policy would make every captured email publicly readable via that key.
- Footer has no YouTube channel link by design (no real URL was available) — add yours in `index.html`'s `<footer>` before publishing if you want one.

## Visualizer: opacity is not brightness

- Never lower a layer's opacity (alpha, `opacity`, a see-through blend, fading it into the background) to make it darker or calmer. Brightness and opacity are separate: to dim something, change its brightness (`power.gain`, `glow`, the picture itself) and keep it opaque.
- Opacity is lowered only on the surfaces the user names, and only when they say so. Fades in and out during transitions (a layer appearing, a look changing) are the one exception; once a layer has arrived it stays opaque.
- Before finishing visualizer scene work, check the scene JSON for any `opacity` below 1.0 that the user did not ask for.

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

## Left and right: always the viewer's side (user's agreement)

- Every "left" and "right" is from the watcher's point of view, for objects and for the character's body alike.
- "The left seahorse" is the one on the left of the screen (anatomically the character's right-hand side).
- "The character's right hand" means the hand on the **right of the screen**, which is anatomically the character's left hand (the character faces the viewer). "The character's left hand" is the hand on the left of the screen.

## Greek gods: one log per god

- Every Greek god has a log in `visualizer/notlar/yunan-tanrilar/<god>.md` (index in `README.md`, empty template `_sablon.md`). Read the god's log before touching its scene, and update it before ending the session: live files, layers, decisions with dates, open questions, backups, measurements, next steps. This stops work being lost or repeated between sessions.

## Reply style: brief (user decision, 2026-12-10)

- Short, plain replies: what was done, result, one question only if needed. No long explanations, no option surveys, no recaps of decisions made on the way. Not the caveman skill, just brief.
- Take small decisions without explaining them. Give detail only when the user asks ("elaborate", "brainstorm", "explain", "what do you think").
- Trial period: keep it until the user changes it.
