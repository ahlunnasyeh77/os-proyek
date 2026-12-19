# Proyek Sistem Operasi — ~/os-proyek

- Repositori: `https://github.com/ahlunnasyeh77/NAMA-REPO`
- Berkas proyek: `Dockerfile`, `sibuk.py`, `ukur.py`, `disk.py`, `spesifikasi.txt`, `hasil.csv`
- Catatan volume: Container `so-ollama` boleh dihapus setelah selesai, tetapi **volume `so-ollama` jangan dihapus** (dipakai untuk Tugas 14 dan Tugas Akhir).

## Ringkasan hasil.csv
| Label | muat_detik | token_per_detik | pgfault | pgmajfault | context_switch | memori_mb |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| dasar | 0.0042 | 28.85 | 1 | 0 | 1 | 659.6 |
| muat-hangat | 2.6759 | 29.16 | 1 | 0 | 1 | 524.7 |
| muat-dingin | 3.4512 | 30.13 | 286 | 0 | 6 | 170.1 |
