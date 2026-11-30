# Aturan untuk agen (Codex, Claude, dll.)

## Suara (VO) RINOYA Academy

- Semua mp3 di `public/akademi/suara/` WAJIB rekaman suara manusia **Aoede** dari app SuaraKisah
  (Aoede · Jelajah/Edukasi · Normal), dipotong per kalimat. Satu suara untuk semua level.
- **DILARANG** membuat atau menimpa mp3 dengan TTS lokal/robot: macOS `say` (Damayanti), Google TTS,
  `espeak`, atau sintesis peramban. Pada 30 Nov 2026 ada 511 berkas Damayanti hasil sesi QA yang harus
  direkam ulang semuanya.
- Kalau ada kalimat baru yang belum punya rekaman, biarkan tanpa suara dan catat di PR
  (`npx tsx scripts/akademi-suara.ts --dry-run | tail -2` menampilkan yang belum ada). Rekaman Aoede
  dikerjakan terpisah.
- Sebelum commit mp3 apa pun, jalankan `python3 scripts/cek-suara-robot.py` — harus keluar 0.
