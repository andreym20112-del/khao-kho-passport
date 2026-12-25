-- Run AFTER schema_v3.sql. Mission photos + sentences go to the server so teachers can see them.
create table entries(
  id uuid primary key default gen_random_uuid(),
  student_id uuid references students on delete cascade,
  item_id text not null,
  image_path text not null,
  sentence text default '' check (char_length(sentence) <= 160),
  created_at timestamptz default now());
create index on entries (student_id, item_id, created_at desc);
alter table entries enable row level security;
create policy "send entry" on entries for insert to anon with check (true);
