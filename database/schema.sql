-- EMBER Database Schema (Supabase / PostgreSQL)
-- Run via: Supabase SQL editor or supabase db push

-- Enable UUID extension
create extension if not exists "pgcrypto";

-- ── scans ─────────────────────────────────────────────────────
-- One row per analysis request
create table if not exists public.scans (
  scan_id          uuid         primary key default gen_random_uuid(),
  content_type     text         not null check (content_type in ('email','chat','news','image')),
  content_preview  text,                            -- first 200 chars for history display
  risk_score       smallint     not null check (risk_score between 0 and 100),
  risk_level       text         not null check (risk_level in ('safe','low','medium','high','critical')),
  threat_label     text,                            -- top threat category label
  processing_ms    int,
  user_id          uuid         references auth.users(id) on delete set null,
  created_at       timestamptz  not null default now()
);

create index scans_user_created on public.scans (user_id, created_at desc);
create index scans_risk_level   on public.scans (risk_level);

-- ── scan_details ──────────────────────────────────────────────
-- Full JSON payload per scan (avoids wide column problem)
create table if not exists public.scan_details (
  scan_id             uuid    primary key references public.scans(scan_id) on delete cascade,
  threat_categories   jsonb,  -- [{label, confidence}, ...]
  emotions            jsonb,  -- [{emotion, score}, ...]
  manipulation_tactics jsonb, -- [{tactic, detected, evidence}, ...]
  signal_weights      jsonb,  -- {phishing_probability, ...}
  explanations        jsonb,  -- [{severity, description}, ...]
  recommendations     jsonb   -- [string, ...]
);

-- ── deepfake_results ──────────────────────────────────────────
create table if not exists public.deepfake_results (
  scan_id            uuid     primary key references public.scans(scan_id) on delete cascade,
  verdict            text     not null check (verdict in ('real','ai_generated')),
  confidence         numeric(4,2),
  artifacts_detected jsonb,
  image_hash         text     -- SHA-256 of uploaded image for dedup
);

create index deepfake_verdict on public.deepfake_results (verdict);

-- ── RLS policies ──────────────────────────────────────────────
alter table public.scans         enable row level security;
alter table public.scan_details  enable row level security;
alter table public.deepfake_results enable row level security;

-- Users can only read/write their own scans
create policy "own scans" on public.scans
  for all using (user_id = auth.uid());

create policy "own scan details" on public.scan_details
  for all using (
    scan_id in (select scan_id from public.scans where user_id = auth.uid())
  );

create policy "own deepfake results" on public.deepfake_results
  for all using (
    scan_id in (select scan_id from public.scans where user_id = auth.uid())
  );

-- ── helper view ───────────────────────────────────────────────
create or replace view public.scan_history as
select
  s.scan_id,
  s.content_type,
  s.content_preview,
  s.risk_score,
  s.risk_level,
  s.threat_label,
  s.processing_ms,
  s.created_at,
  d.verdict        as deepfake_verdict,
  d.confidence     as deepfake_confidence
from public.scans s
left join public.deepfake_results d using (scan_id)
order by s.created_at desc;
