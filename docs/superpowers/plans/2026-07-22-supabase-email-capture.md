# Supabase Email Capture Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the Formspree email-capture integration in the Mythos Trance smoke-test modal with a direct Supabase REST insert, per `docs/superpowers/specs/2026-07-22-supabase-email-capture-design.md`.

**Architecture:** `script.js`'s existing `fetch`-based form submit handler is rewired from Formspree's endpoint to Supabase's PostgREST endpoint (`{SUPABASE_URL}/rest/v1/signups`), using the anon/publishable key already protected by an insert-only RLS policy the user configured in the Supabase dashboard. Three response cases are now distinguished (201 success, 409 duplicate-email, everything else = error) instead of Formspree's single ok/not-ok check.

**Tech Stack:** Plain vanilla JS `fetch` (no Supabase SDK, no new dependency, no build step) — consistent with the existing site.

## Global Constraints

- Only `email` + `created_at` are captured — no other fields (no product/CTA source tracking) per spec.
- The Supabase table (`signups`), its RLS policy (insert-only for `anon`), and the project's automatic-RLS trigger already exist — configured manually in the Supabase dashboard by the user. This plan does not create or modify them; it only documents them in `docs/supabase-schema.sql` for reference.
- No CAPTCHA/Turnstile in this pass — deliberately deferred (YAGNI) per spec.
- No automated test framework exists for this project — verification is manual (local static server + browser + devtools), not an automated suite.
- `SUPABASE_URL` and `SUPABASE_ANON_KEY` are disclosed placeholders (like the existing GA4/Clarity placeholders) — never replace them with invented real-looking values; the user fills in real values before deploy.
- Formspree is removed entirely — no fallback, no dead code left behind.
- The 409 (duplicate email) user-facing message must be exactly: `Bu e-posta zaten listede — merak etmeyin, sıradasınız!` — and must NOT re-fire the `email_signup` GA4 event (that would double-count the same person as two conversions).

---

## Task 1: Replace Formspree with Supabase in script.js, update docs

**Files:**
- Modify: `script.js` (full replacement of the Formspree constant and the submit handler's fetch block)
- Modify: `CLAUDE.md` (deploy checklist: swap the Formspree bullet for two Supabase bullets)
- Create: `docs/supabase-schema.sql` (reference-only SQL documenting the dashboard-configured schema)

**Interfaces:**
- Consumes: `window.gtag` (already defined in `index.html`'s head, unchanged); DOM elements `smoke-test-modal`, `smoke-test-form`, `smoke-test-email`, `smoke-test-message` (already defined in `index.html`, unchanged); `isValidEmail()`, `window.openModal`, `window.closeModal` (already defined in `script.js`, unchanged by this task).
- Produces: nothing new is consumed by other files — this task is self-contained within `script.js`'s existing submit handler.

- [ ] **Step 1: Replace the Formspree constant with Supabase placeholders**

In `script.js`, replace:
```js
  var FORMSPREE_ENDPOINT = 'https://formspree.io/f/XXXXXXXX'; // TODO: replace with your real Formspree form ID
```
with:
```js
  var SUPABASE_URL = 'https://YOUR_PROJECT_REF.supabase.co'; // TODO: replace with your real Supabase Project (API) URL
  var SUPABASE_ANON_KEY = 'YOUR_SUPABASE_ANON_KEY'; // TODO: replace with your real Supabase Publishable (anon) key
```

- [ ] **Step 2: Replace the fetch block in the submit handler**

In `script.js`, replace:
```js
    fetch(FORMSPREE_ENDPOINT, {
      method: 'POST',
      headers: { 'Accept': 'application/json' },
      body: new FormData(form)
    })
      .then(function (response) {
        if (response.ok) {
          formMessage.textContent = 'Teşekkürler! Kadim dünyaya katıldınız — indirim kodunuz koleksiyon çıktığında e-postanıza gelecek.';
          formMessage.className = 'smoke-test-message smoke-test-message--success';
          form.reset();
          if (typeof gtag === 'function') {
            gtag('event', 'email_signup', {
              event_category: 'SmokeTest',
              event_label: 'Mythos_Sığınağı_Email'
            });
          }
        } else {
          throw new Error('Formspree responded with ' + response.status);
        }
      })
      .catch(function () {
        formMessage.textContent = 'Bir şeyler ters gitti, lütfen tekrar deneyin.';
        formMessage.className = 'smoke-test-message smoke-test-message--error';
      });
```
with:
```js
    fetch(SUPABASE_URL + '/rest/v1/signups', {
      method: 'POST',
      headers: {
        'apikey': SUPABASE_ANON_KEY,
        'Authorization': 'Bearer ' + SUPABASE_ANON_KEY,
        'Content-Type': 'application/json',
        'Prefer': 'return=minimal'
      },
      body: JSON.stringify({ email: email })
    })
      .then(function (response) {
        if (response.status === 201) {
          formMessage.textContent = 'Teşekkürler! Kadim dünyaya katıldınız — indirim kodunuz koleksiyon çıktığında e-postanıza gelecek.';
          formMessage.className = 'smoke-test-message smoke-test-message--success';
          form.reset();
          if (typeof gtag === 'function') {
            gtag('event', 'email_signup', {
              event_category: 'SmokeTest',
              event_label: 'Mythos_Sığınağı_Email'
            });
          }
        } else if (response.status === 409) {
          formMessage.textContent = 'Bu e-posta zaten listede — merak etmeyin, sıradasınız!';
          formMessage.className = 'smoke-test-message smoke-test-message--success';
          form.reset();
        } else {
          throw new Error('Supabase responded with ' + response.status);
        }
      })
      .catch(function () {
        formMessage.textContent = 'Bir şeyler ters gitti, lütfen tekrar deneyin.';
        formMessage.className = 'smoke-test-message smoke-test-message--error';
      });
```

The full resulting `script.js` submit handler (for reference, so the whole function's shape is unambiguous):
```js
  form.addEventListener('submit', function (event) {
    event.preventDefault();
    var email = emailInput.value.trim();

    if (!isValidEmail(email)) {
      formMessage.textContent = 'Lütfen geçerli bir e-posta adresi girin.';
      formMessage.className = 'smoke-test-message smoke-test-message--error';
      return;
    }

    formMessage.textContent = 'Gönderiliyor...';
    formMessage.className = 'smoke-test-message';

    fetch(SUPABASE_URL + '/rest/v1/signups', {
      method: 'POST',
      headers: {
        'apikey': SUPABASE_ANON_KEY,
        'Authorization': 'Bearer ' + SUPABASE_ANON_KEY,
        'Content-Type': 'application/json',
        'Prefer': 'return=minimal'
      },
      body: JSON.stringify({ email: email })
    })
      .then(function (response) {
        if (response.status === 201) {
          formMessage.textContent = 'Teşekkürler! Kadim dünyaya katıldınız — indirim kodunuz koleksiyon çıktığında e-postanıza gelecek.';
          formMessage.className = 'smoke-test-message smoke-test-message--success';
          form.reset();
          if (typeof gtag === 'function') {
            gtag('event', 'email_signup', {
              event_category: 'SmokeTest',
              event_label: 'Mythos_Sığınağı_Email'
            });
          }
        } else if (response.status === 409) {
          formMessage.textContent = 'Bu e-posta zaten listede — merak etmeyin, sıradasınız!';
          formMessage.className = 'smoke-test-message smoke-test-message--success';
          form.reset();
        } else {
          throw new Error('Supabase responded with ' + response.status);
        }
      })
      .catch(function () {
        formMessage.textContent = 'Bir şeyler ters gitti, lütfen tekrar deneyin.';
        formMessage.className = 'smoke-test-message smoke-test-message--error';
      });
  });
```

- [ ] **Step 3: Update CLAUDE.md's deploy checklist**

In `CLAUDE.md`, replace:
```markdown
- `script.js`: Formspree endpoint (currently `https://formspree.io/f/XXXXXXXX`)
```
with:
```markdown
- `script.js`: Supabase Project (API) URL (currently `https://YOUR_PROJECT_REF.supabase.co`)
- `script.js`: Supabase Publishable (anon) key (currently `YOUR_SUPABASE_ANON_KEY`)
```

- [ ] **Step 4: Create the schema reference doc**

Create `docs/supabase-schema.sql`:
```sql
-- Mythos Trance — Supabase schema reference
-- This file documents the schema created via the Supabase dashboard UI.
-- It is NOT executed by any build step or script in this repo — it exists
-- so the schema can be reproduced or audited without re-deriving it from
-- memory if it's ever lost or needs to be recreated in another project.

create table if not exists public.signups (
  id uuid primary key default gen_random_uuid(),
  email text not null unique,
  created_at timestamptz not null default now()
);

alter table public.signups enable row level security;

create policy "Allow public insert"
  on public.signups
  for insert
  to anon
  with check (true);

-- Project-level setting (not table-specific, set once in Supabase's project
-- settings, not by this file): "Enable automatic RLS" is turned on so any
-- future table created in the public schema gets RLS enabled automatically,
-- even if this file isn't updated to cover it.
```

- [ ] **Step 5: Manual verification — invalid email still rejected client-side**

Run `python -m http.server 8000` from the project root, open `http://localhost:8000/` in a browser, open devtools Network tab, click any "Koleksiyonu İncele" button to open the modal.

Type `not-an-email` (or any string the browser's native `type="email"` validation or the custom regex will reject) and submit.

Expected: no request appears in the Network tab (client-side validation still blocks it, unchanged from before this task).

- [ ] **Step 6: Manual verification — Supabase request shape**

In the same modal, type a valid-looking email (e.g. `test@example.com`) and submit.

Expected in the Network tab: a POST request to `https://YOUR_PROJECT_REF.supabase.co/rest/v1/signups` (the placeholder URL — it will fail to resolve/connect, which is expected since no real project is configured in this checkout) with:
- Request headers include `apikey: YOUR_SUPABASE_ANON_KEY`, `authorization: Bearer YOUR_SUPABASE_ANON_KEY`, `content-type: application/json`, `prefer: return=minimal`
- Request payload: `{"email":"test@example.com"}`

Expected in the UI: since the placeholder domain doesn't resolve, the `fetch` promise rejects, the `.catch()` fires, and the message "Bir şeyler ters gitti, lütfen tekrar deneyin." appears in red. This confirms the request is built correctly and the error path still works — it will succeed once the user swaps in their real Supabase URL/key per the deploy checklist.

- [ ] **Step 7: Commit**

```bash
git add script.js CLAUDE.md docs/supabase-schema.sql
git commit -m "feat: replace Formspree with direct Supabase insert for email capture"
```

---

## Self-Review Notes

- **Spec coverage:** placeholders (Step 1), 201/409/error response handling (Step 2), CLAUDE.md deploy checklist (Step 3), schema reference doc (Step 4) — all spec requirements have a task step. Turnstile/CAPTCHA and CTA-source tracking are explicitly out of scope per spec and correctly have no task.
- **Placeholder scan:** `SUPABASE_URL`/`SUPABASE_ANON_KEY` are intentional, disclosed placeholders (matching the existing GA4/Clarity/Formspree pattern already in the codebase) — not vague plan-writing placeholders.
- **Type/interface consistency:** `isValidEmail`, `window.openModal`, `window.closeModal`, and all four DOM element IDs are unchanged from the current `script.js` — this task only touches the constant declaration and the fetch block inside the existing submit handler, verified against the file's actual current content.
- **Scope:** single, small, cohesive task — no decomposition needed.
