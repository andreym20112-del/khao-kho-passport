-- Run AFTER schema.sql (Supabase > SQL Editor). Adds teams + admin settings.
create table teams(id serial primary key, name text unique not null, sort int default 0);
create table settings(key text primary key, value jsonb not null);
alter table teams enable row level security;
alter table settings enable row level security;
create policy "read teams" on teams for select to anon using (true);
create policy "read settings" on settings for select to anon using (true);
insert into teams (name, sort) select 'Team ' || g, g from generate_series(1,10) g;
insert into settings values
 ('camp_title','"Khao Kho Explorer Passport"'),
 ('banner_text','"Welcome, explorer! Complete your missions and collect stamps from your teachers."'),
 ('banner_image','""'), ('accent','"#2f8f5b"'),
 ('album_title','"My Khao Kho Album"'), ('album_outro','"Thank you for watching!"'),
 ('required_stamps','6'), ('show_leaderboard','true'),
 ('dash_metrics','true'), ('dash_chart','true'), ('dash_table','true');
-- Team totals for the student leaderboard (no personal data exposed)
create function team_scores() returns table(team text, stamps bigint)
language sql security definer set search_path = public as $$
  select s.team, count(st.item_id) from students s
  left join stamps st on st.student_id = s.id
   and st.item_id in ('hills','wind','plants','bugs','weather','spots')
  group by s.team $$;
grant execute on function team_scores() to anon;
