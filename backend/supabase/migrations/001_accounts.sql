begin;
create table public.profiles (
 id uuid primary key default gen_random_uuid(),
 owner_id uuid not null references auth.users(id) on delete cascade default auth.uid(),
 name text not null check (char_length(name) between 1 and 40),
 created_at timestamptz not null default now()
);
create table public.watchlist (
 profile_id uuid references public.profiles(id) on delete cascade,
 media_type text not null check (media_type in ('movie','tv')),
 media_id bigint not null check (media_id > 0),
 created_at timestamptz not null default now(),
 primary key(profile_id,media_type,media_id)
);
create table public.progress (
 profile_id uuid references public.profiles(id) on delete cascade,
 media_type text not null check (media_type in ('movie','tv')),
 media_id bigint not null check (media_id > 0),
 season integer not null default 0 check(season >= 0),
 episode integer not null default 0 check(episode >= 0),
 position_seconds integer not null check(position_seconds >= 0),
 duration_seconds integer not null check(duration_seconds > 0 and position_seconds <= duration_seconds),
 updated_at timestamptz not null default now(),
 primary key(profile_id,media_type,media_id,season,episode)
);
alter table public.profiles enable row level security;
alter table public.watchlist enable row level security;
alter table public.progress enable row level security;
create policy own_profiles on public.profiles for all to authenticated
 using (owner_id = (select auth.uid()) and (select auth.jwt()->>'is_anonymous') = 'false')
 with check (owner_id = (select auth.uid()) and (select auth.jwt()->>'is_anonymous') = 'false');
create policy own_watchlist on public.watchlist for all to authenticated
 using (exists(select 1 from public.profiles p where p.id = profile_id))
 with check (exists(select 1 from public.profiles p where p.id = profile_id));
create policy own_progress on public.progress for all to authenticated
 using (exists(select 1 from public.profiles p where p.id = profile_id))
 with check (exists(select 1 from public.profiles p where p.id = profile_id));
create table public.guest_daily_playback (
 user_id uuid not null references auth.users(id) on delete cascade,
 day date not null,
 media_key text not null,
 primary key(user_id,day)
);
alter table public.guest_daily_playback enable row level security;
revoke all on public.guest_daily_playback from anon, authenticated;
commit;
