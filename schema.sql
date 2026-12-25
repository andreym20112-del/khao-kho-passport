-- Run this whole file in Supabase > SQL Editor
create table students(
  id uuid primary key,
  name text not null check (char_length(name) <= 30),
  team text not null default '' check (char_length(team) <= 30),
  code text not null unique,
  created_at timestamptz default now());
create table stamps(
  student_id uuid references students on delete cascade,
  item_id text not null,
  teacher text,
  created_at timestamptz default now(),
  primary key (student_id, item_id));
create table posts(
  id uuid primary key default gen_random_uuid(),
  student_id uuid references students on delete cascade,
  caption text check (char_length(caption) <= 200),
  image_path text not null,
  approved boolean not null default false,
  created_at timestamptz default now());

alter table students enable row level security;
alter table stamps enable row level security;
alter table posts enable row level security;

-- Students (anon) can: join, read stamps, send posts, read APPROVED posts.
-- Only the teacher panel (service key) can create stamps or approve posts.
create policy "join" on students for insert to anon with check (true);
create policy "read stamps" on stamps for select to anon using (true);
create policy "send post" on posts for insert to anon with check (approved = false);
create policy "read approved" on posts for select to anon using (approved = true);

insert into storage.buckets (id, name, public) values ('wall','wall',true) on conflict do nothing;
create policy "upload wall" on storage.objects for insert to anon with check (bucket_id = 'wall');
