-- Nexus Ascension portal: tables np_*, private bucket nexus-media.
-- Row level security is on everywhere and there is no policy: anon and authenticated reach nothing.
-- Only the edge function nexus-gateway works with these tables (service role).

create table if not exists public.np_items (
  id           text primary key check (id ~ '^[a-z0-9][a-z0-9._-]{0,119}$'),
  section      text not null,
  kind         text not null,
  title        text not null,
  summary      text,
  body         text,
  tags         jsonb,
  origin       text,
  stage        text,
  maturity     text,
  version      text,
  parent       text,
  sort         double precision,
  data         jsonb,
  rev          integer not null default 1 check (rev >= 1),
  captured_at  timestamptz,
  created_at   timestamptz not null default now(),
  updated_at   timestamptz not null default now(),
  removed_at   timestamptz
);
create index if not exists np_items_section on public.np_items (section, kind);
create index if not exists np_items_parent on public.np_items (parent) where parent is not null;
create index if not exists np_items_updated on public.np_items (updated_at desc);

create table if not exists public.np_revs (
  item         text not null,
  rev          integer not null check (rev >= 1),
  sha          text not null,
  version      text,
  files        jsonb,
  content      jsonb,
  note         text,
  created_at   timestamptz not null default now(),
  primary key (item, rev)
);
create index if not exists np_revs_created on public.np_revs (created_at desc);

create table if not exists public.np_reviews (
  id           text primary key,
  item         text not null,
  rev          integer not null check (rev >= 1),
  status       text check (status is null or status in
                 ('neu', 'offen', 'in_pruefung', 'freigegeben', 'abgelehnt', 'ueberarbeitung', 'ueberarbeitet')),
  text         text,
  spot         jsonb,
  by           text not null check (by in ('owner', 'claude')),
  created_at   timestamptz not null default now(),
  -- Only the owner approves and rejects, the database holds to that as well.
  constraint np_reviews_owner check (by = 'owner' or status is null or status in ('in_pruefung', 'ueberarbeitet'))
);
create index if not exists np_reviews_item on public.np_reviews (item, rev, created_at);
create index if not exists np_reviews_created on public.np_reviews (created_at);

create table if not exists public.np_marks (
  item         text not null,
  kind         text not null check (kind in ('favorit', 'spaeter')),
  created_at   timestamptz not null default now(),
  primary key (item, kind)
);

create table if not exists public.np_packs (
  token        text primary key check (token ~ '^[A-Za-z0-9_-]{22}$'),
  title        text not null,
  text         text,
  items        jsonb not null,
  created_at   timestamptz not null default now(),
  expires_at   timestamptz,
  revoked_at   timestamptz,
  opened       integer not null default 0,
  last_opened  timestamptz
);

create table if not exists public.np_devices (
  id           text primary key,
  name         text,
  token_sha    text not null unique,
  via          text,
  created_at   timestamptz not null default now(),
  last_seen    timestamptz,
  revoked_at   timestamptz
);

create table if not exists public.np_pairs (
  code_sha     text primary key,
  created_at   timestamptz not null default now(),
  expires_at   timestamptz not null,
  used_at      timestamptz,
  device       text
);

create table if not exists public.np_settings (
  key          text primary key,
  value        jsonb,
  updated_at   timestamptz not null default now()
);

create table if not exists public.np_runs (
  id           text primary key,
  started_at   timestamptz,
  finished_at  timestamptz,
  created      integer,
  revised      integer,
  updated      integer,
  unchanged    integer,
  uploads      integer,
  bytes        bigint,
  errors       jsonb
);
create index if not exists np_runs_finished on public.np_runs (finished_at desc);

create table if not exists public.np_tries (
  id           text primary key,
  who          text not null,
  at           timestamptz not null default now(),
  ok           boolean
);
create index if not exists np_tries_at on public.np_tries (at);

create table if not exists public.np_links (
  path         text primary key,
  url          text not null,
  expires_at   timestamptz not null
);

-- What the review links delivered, one row for each month and running copy of the portal.
create table if not exists public.np_traffic (
  id           text primary key,
  month        text not null,
  bytes        bigint not null default 0,
  updated_at   timestamptz not null default now()
);

-- Holds the SHA-256 (hex) of the gateway key. Not on the list of tables the gateway serves.
create table if not exists public.np_gateway (
  id           boolean primary key default true check (id),
  key_sha256   text not null check (key_sha256 ~ '^[0-9a-f]{64}$'),
  updated_at   timestamptz not null default now()
);

do $$
declare
  t text;
begin
  foreach t in array array['np_items', 'np_revs', 'np_reviews', 'np_marks', 'np_packs', 'np_devices', 'np_pairs',
                           'np_settings', 'np_runs', 'np_tries', 'np_links', 'np_traffic', 'np_gateway']
  loop
    execute format('alter table public.%I enable row level security', t);
    execute format('revoke all on table public.%I from anon, authenticated', t);
    execute format('grant select, insert, update, delete on table public.%I to service_role', t);
  end loop;
end
$$;

-- The bucket: private, 50 MB per file, only the types the portal knows.
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('nexus-media', 'nexus-media', false, 52428800,
        array['image/webp', 'image/jpeg', 'image/png', 'video/mp4', 'text/csv', 'application/json', 'text/plain'])
on conflict (id) do update
  set public = false, file_size_limit = excluded.file_size_limit, allowed_mime_types = excluded.allowed_mime_types;

-- Sizes of stored files. The storage API has no way to ask for many files in one call.
create or replace function public.np_stat(paths text[])
returns table (path text, bytes bigint)
language sql stable security definer set search_path = ''
as $$
  select o.name, coalesce((o.metadata ->> 'size')::bigint, 0)
  from storage.objects o
  where o.bucket_id = 'nexus-media' and o.name = any (paths)
$$;

create or replace function public.np_usage()
returns table (files bigint, bytes bigint, database bigint)
language sql stable security definer set search_path = ''
as $$
  select count(*)::bigint, coalesce(sum((o.metadata ->> 'size')::bigint), 0)::bigint,
         pg_catalog.pg_database_size(pg_catalog.current_database())
  from storage.objects o
  where o.bucket_id = 'nexus-media'
$$;

revoke all on function public.np_stat(text[]) from public, anon, authenticated;
revoke all on function public.np_usage() from public, anon, authenticated;
grant execute on function public.np_stat(text[]) to service_role;
grant execute on function public.np_usage() to service_role;

-- The data API learns about the new tables at once.
notify pgrst, 'reload schema';
