-- Meetings table
create table if not exists public.meetings (
  id bigserial primary key,
  token text not null unique,
  meeting_name text not null,
  created_at timestamptz not null default now()
);

-- Check-ins table
create table if not exists public.checkins (
  id bigserial primary key,
  meeting_id bigint not null references public.meetings(id) on delete cascade,
  attendee_name text not null,
  checkin_time timestamptz not null default now(),
  unique (meeting_id, attendee_name)
);

create index if not exists idx_checkins_meeting_id on public.checkins(meeting_id);
