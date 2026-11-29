-- Tambang Rinoya dibuka untuk semua Warga Tetap (owner 30 Nov 2026, "gas migrasi, buka untuk semua warga").
-- Sistem giliran: petak (100) dipakai 4 jam lalu kosong lagi; sif per warga per hari; antrean; profil izin; Saldo Emas di pr_warga.gram.
alter table public.pr_warga
  add column if not exists gram numeric(12,2) not null default 0,
  add column if not exists nambang_beruntun int not null default 0,
  add column if not exists nambang_terakhir date;

create table if not exists public.pr_tambang_petak (
  no int primary key check (no between 1 and 1000),
  warga_id uuid references public.pr_warga(id) on delete set null,
  username text,
  mulai timestamptz,
  selesai timestamptz
);
insert into public.pr_tambang_petak (no) select g from generate_series(1,100) g on conflict do nothing;

create table if not exists public.pr_tambang_sif (
  id uuid primary key default gen_random_uuid(),
  warga_id uuid not null references public.pr_warga(id) on delete cascade,
  username text not null,
  tanggal date not null,
  petak int not null,
  kaya numeric(4,2) not null default 1,
  mulai timestamptz not null default now(),
  selesai timestamptz not null,
  diambil timestamptz,
  gram numeric(8,2),
  tingkat text check (tingkat is null or tingkat in ('biasa','bagus','kaya','besar')),
  beruntun int,
  dari_antre timestamptz
);
create unique index if not exists pr_tambang_sif_harian on public.pr_tambang_sif (warga_id, tanggal);
create index if not exists pr_tambang_sif_belum on public.pr_tambang_sif (warga_id) where diambil is null;
create index if not exists pr_tambang_sif_tanggal on public.pr_tambang_sif (tanggal);

create table if not exists public.pr_tambang_antre (
  warga_id uuid primary key references public.pr_warga(id) on delete cascade,
  username text not null,
  at timestamptz not null default now()
);

create table if not exists public.pr_profil (
  warga_id uuid primary key references public.pr_warga(id) on delete cascade,
  tahun_lahir int check (tahun_lahir is null or tahun_lahir between 1930 and 2013),
  kota text check (kota is null or char_length(kota) <= 60),
  minat text[] not null default '{}',
  jenis_kelamin text check (jenis_kelamin is null or jenis_kelamin in ('l','p')),
  ig text check (ig is null or char_length(ig) <= 30),
  lengkap_at timestamptz,
  diubah_at timestamptz not null default now()
);

-- semua akses lewat server (service role); RLS tanpa policy = tertutup untuk anon/authenticated
alter table public.pr_tambang_petak enable row level security;
alter table public.pr_tambang_sif enable row level security;
alter table public.pr_tambang_antre enable row level security;
alter table public.pr_profil enable row level security;
