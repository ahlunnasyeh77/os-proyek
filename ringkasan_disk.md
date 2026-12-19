# Tugas 2 — Disk Scheduling (disk.py)

## Perbandingan Total Head Movement (0..199, arah naik, C-SCAN 199 -> 0 dihitung)
| Algoritma | Workload 1 (awal 50) | Workload 2 (awal 100) |
| :--- | :---: | :---: |
| FCFS | 642 | 64 |
| SSTF | 208 | 30 |
| SCAN | 332 | 208 |
| C-SCAN | 391 | 393 |

## Ringkasan Teks Pengumpulan
- **SSTF:** Jarak perpindahan paling kecil karena memilih permintaan terdekat sesaat, tetapi berisiko *starvation* pada silinder jauh jika permintaan baru terus muncul di sekitar kepala.
- **SCAN & C-SCAN:** Lebih adil karena menyapu jalur disk secara teratur; C-SCAN menyeragamkan waktu tunggu satu arah dengan kembali ke awal disk tanpa melayani saat perjalanan balik.
- **SSD:** Algoritma *disk scheduling* klasik hampir tidak berpengaruh karena SSD tidak memiliki *seek time* mekanis berbasis silinder dan menggunakan *flash translation layer* (FTL) untuk memetakan alamat logis ke sel memori secara dinamis.
