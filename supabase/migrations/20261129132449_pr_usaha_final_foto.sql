-- Final vote Batch 1 (owner 29 Nov 2026): status 'gugur' untuk 5 finalis yang kalah + foto outlet pemenang (storage pr-paspor-foto/outlet/<id>.jpg).
alter table pr_usaha drop constraint pr_usaha_status_check;
alter table pr_usaha add constraint pr_usaha_status_check check (status = any (array['antre','terverifikasi','kandidat','merapat','ditolak','ditarik','gugur']));
alter table pr_usaha add column if not exists foto_outlet_at timestamptz;
