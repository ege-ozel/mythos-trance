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

Before publishing to GitHub Pages, replace these placeholders (never guess real values for these):
- `index.html` head: GA4 Measurement ID (currently `G-XXXXXXXXXX`, appears twice)
- `index.html` head: Microsoft Clarity Project ID (currently `YOUR_CLARITY_PROJECT_ID`)
- `script.js`: Supabase Project (API) URL (currently `https://YOUR_PROJECT_REF.supabase.co`)
- `script.js`: Supabase Publishable (anon) key (currently `YOUR_SUPABASE_ANON_KEY`)
- Supabase `signups` table: do not add SELECT/UPDATE/DELETE policies for the `anon` role — the anon key is safely embedded in client JS only because RLS restricts it to INSERT-only (see `docs/supabase-schema.sql`); adding a read policy would make every captured email publicly readable via that key.
- GitHub repo settings → Pages: set source to the `main` branch, root folder
- Footer has no YouTube channel link by design (no real URL was available) — add yours in `index.html`'s `<footer>` before publishing if you want one.
