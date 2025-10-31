-- Supabase PostgreSQL schema for AI Voter Intelligence Engine

create table if not exists public.voters (
  id serial primary key,
  external_id varchar(128),
  name varchar(256),
  phone varchar(64),
  email varchar(256),
  state varchar(128),
  lga varchar(128),
  ward varchar(128),
  language varchar(64),
  topics_json jsonb,
  created_at timestamptz default now()
);

create index if not exists voters_phone_idx on public.voters (phone);

create table if not exists public.voter_signals (
  id serial primary key,
  voter_id int references public.voters(id) on delete cascade,
  message_text text,
  topics jsonb,
  sentiment float,
  persuasion_score int,
  interest_label varchar(64),
  segment_label varchar(128),
  cluster_id int,
  updated_at timestamptz default now()
);

create index if not exists voter_signals_voter_id_idx on public.voter_signals (voter_id);

create table if not exists public.message_logs (
  id serial primary key,
  voter_id int references public.voters(id) on delete set null,
  direction varchar(16), -- inbound/outbound
  channel varchar(32),   -- whatsapp/sms/email
  to_phone varchar(64),
  from_phone varchar(64),
  content text,
  status varchar(64),
  provider_msg_id varchar(128),
  created_at timestamptz default now()
);

create index if not exists message_logs_created_at_idx on public.message_logs (created_at);

create table if not exists public.segments (
  id serial primary key,
  label varchar(128) unique,
  description text,
  centroid_json jsonb,
  size int default 0,
  created_at timestamptz default now()
);