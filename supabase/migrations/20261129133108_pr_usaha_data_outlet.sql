-- Formulir data outlet pemenang (owner 29 Nov 2026): logo (storage pr-paspor-foto/outlet/<id>-logo.png|jpg) + arahan desain (nama papan, warna, catatan).
alter table pr_usaha add column if not exists logo_outlet_at timestamptz;
alter table pr_usaha add column if not exists outlet_brief jsonb;
