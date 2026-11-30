#!/usr/bin/env python3
"""Cek suara robot di public/akademi/suara.

Semua VO Academy WAJIB suara manusia Aoede (SuaraKisah: Aoede · Jelajah/Edukasi · Normal).
TTS lokal (macOS `say` / Damayanti, Google TTS) DILARANG — 30 Nov 2026 ditemukan 511 berkas
Damayanti yang masuk lewat sesi QA dan harus direkam ulang.

Dua ciri:
1. Variasi nada (simpangan baku f0 dalam semiton). Aoede median ±5,2 st (p10 ±3,9); Damayanti ±2,3 st.
   Berkas di bawah ambang = kandidat (beberapa rekaman Aoede yang datar juga lolos ke sini).
2. Konfirmasi (macOS, bila `say` ada): kandidat dibandingkan dengan Damayanti untuk teks yang sama dari
   manifes. Durasi sama persis (≤0,003 s) = robot pasti. Kandidat lain = "ragu" (dengarkan manual):
   Damayanti yang diperlambat tidak punya rasio tetap, sedangkan kata pendek Aoede ("sapi", "kursi")
   sering bernada datar.

Pemakaian:
  python3 scripts/cek-suara-robot.py                 # berkas mp3 yang berubah vs origin/main
  python3 scripts/cek-suara-robot.py --semua         # semua berkas
  python3 scripts/cek-suara-robot.py a.mp3 b.mp3     # berkas tertentu
Keluar dengan kode 1 bila ada dugaan robot. Butuh ffmpeg.
"""
import concurrent.futures as cf
import glob
import json
import os
import re
import shutil
import tempfile
import math
import statistics
import struct
import subprocess
import sys

AMBANG = 3.3  # semiton
DIR = "public/akademi/suara"


def variasi_nada(path):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "8000", "-f", "s16le", "-"],
        capture_output=True,
    ).stdout
    x = struct.unpack(f"<{len(raw) // 2}h", raw)
    n = 320
    f0 = []
    for s in range(0, len(x) - n, n // 2):
        w = x[s : s + n]
        e0 = sum(v * v for v in w)
        if e0 / n < 4e5:
            continue
        best, lag_terbaik = 0, 0
        for lag in range(20, 90):
            c = sum(w[i] * w[i + lag] for i in range(0, n - lag))
            if c > best:
                best, lag_terbaik = c, lag
        if lag_terbaik and best > 0.35 * e0:
            f0.append(8000 / lag_terbaik)
    if len(f0) < 6:
        return path, None
    med = statistics.median(f0)
    return path, statistics.pstdev([12 * math.log2(v / med) for v in f0])


def durasi(path):
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]))


def teks_manifes():
    m = open("src/lib/akademi/suara-manifest.generated.ts", encoding="utf-8").read()
    peta = {}
    for t, f in re.findall(r'^\s*("(?:[^"\\]|\\.)*"):\s*"/akademi/suara/([0-9a-z-]+\.mp3)"', m, re.M):
        peta.setdefault(f, json.loads(t))
    return peta


def mirip_damayanti(path, teks, tmp):
    aiff = os.path.join(tmp, os.path.basename(path) + ".aiff")
    subprocess.run(["say", "-v", "Damayanti", "-o", aiff, teks], check=True)
    return abs(durasi(path) - durasi(aiff)) <= 0.003


def daftar_berkas(argv):
    if "--semua" in argv:
        return sorted(glob.glob(f"{DIR}/*.mp3"))
    pilihan = [a for a in argv if a.endswith(".mp3")]
    if pilihan:
        return pilihan
    keluaran = subprocess.run(
        ["git", "diff", "--name-only", "--diff-filter=AM", "origin/main", "--", f"{DIR}/*.mp3"],
        capture_output=True, text=True,
    ).stdout
    return [l for l in keluaran.splitlines() if l.strip()]


if __name__ == "__main__":
    berkas = daftar_berkas(sys.argv[1:])
    kandidat = []
    with cf.ProcessPoolExecutor() as ex:
        for path, st in ex.map(variasi_nada, berkas, chunksize=8):
            if st is not None and st < AMBANG:
                kandidat.append((path, st))
    robot, ragu = [], []
    ada_say = bool(shutil.which("say"))
    teks = teks_manifes() if ada_say and kandidat else {}
    with tempfile.TemporaryDirectory() as tmp:
        for path, st in kandidat:
            t = teks.get(os.path.basename(path))
            if t and mirip_damayanti(path, t, tmp):
                robot.append((path, st))
            else:
                ragu.append((path, st))
    for path, st in sorted(robot):
        print(f"✗ robot {path}  variasi nada {st:.2f} st")
    for path, st in sorted(ragu):
        print(f"? ragu  {path}  variasi nada {st:.2f} st — dengarkan manual")
    print(f"{len(berkas)} berkas diperiksa: {len(robot)} robot, {len(ragu)} ragu"
          + ("" if ada_say else " (tanpa `say`: konfirmasi durasi Damayanti dilewati)") + ".")
    sys.exit(1 if robot or ragu else 0)
