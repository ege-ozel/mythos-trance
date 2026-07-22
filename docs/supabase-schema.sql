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
