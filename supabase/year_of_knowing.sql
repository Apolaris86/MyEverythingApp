-- Year of Knowing: progress, current month and saved lessons, per user.
-- Run once in Supabase: Dashboard -> SQL Editor -> New query -> paste -> Run. Safe to run again.
-- Keys: yok-progress, yok-month, yok-lesson-<month>-<day> (lessons are ~10-15 KB each, up to 336).

create table if not exists public.yok_kv (
  user_id    uuid        not null default auth.uid() references auth.users (id) on delete cascade,
  key        text        not null check (key ~ '^yok-[a-z0-9-]{1,40}$'),
  value      text        not null check (length(value) <= 200000),
  updated_at timestamptz not null default now(),
  primary key (user_id, key)
);

alter table public.yok_kv enable row level security;

drop policy if exists "own yok: select" on public.yok_kv;
drop policy if exists "own yok: insert" on public.yok_kv;
drop policy if exists "own yok: update" on public.yok_kv;
drop policy if exists "own yok: delete" on public.yok_kv;

create policy "own yok: select" on public.yok_kv for select to authenticated using (user_id = (select auth.uid()));
create policy "own yok: insert" on public.yok_kv for insert to authenticated with check (user_id = (select auth.uid()));
create policy "own yok: update" on public.yok_kv for update to authenticated using (user_id = (select auth.uid())) with check (user_id = (select auth.uid()));
create policy "own yok: delete" on public.yok_kv for delete to authenticated using (user_id = (select auth.uid()));

revoke all on public.yok_kv from anon;
grant select, insert, update, delete on public.yok_kv to authenticated;
