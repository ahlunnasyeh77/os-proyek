# Laporan Praktikum Sistem Operasi

## Spesifikasi
=== CPU (lscpu) ===
Architecture:                            x86_64
CPU(s):                                  8
Model name:                              AMD Ryzen 3 5300U with Radeon Graphics
Thread(s) per core:                      2
NUMA node0 CPU(s):                       0-7
=== nproc ===
8
=== RAM (free -h) ===
               total        used        free      shared  buff/cache   available
Mem:           4.7Gi       575Mi       2.8Gi       3.5Mi       1.5Gi       4.2Gi
Swap:          2.0Gi          0B       2.0Gi
=== Docker Version ===
Docker version 29.10.2, build 57d3ebd
29.10.2

# Perbandingan Container dan Mesin Virtual Berdasarkan Pengamatan Sistem Operasi

Dalam praktikum ini, pengamatan di lingkungan WSL2 Ubuntu menunjukkan bahwa perbedaan utama container dan mesin virtual (VM) terletak pada cara mengisolasi sistem operasi dan membagi sumber daya. Container berbagi kernel Linux host yang sama, memisahkan ruang pandang proses melalui **namespaces**, dan membatasi sumber daya melalui **cgroups**. Sebaliknya, VM menjalankan kernel sistem operasi tamu sendiri di atas hypervisor dengan perangkat keras virtual yang dipisahkan.

Pada uji isolasi proses (`ps aux`), container menampilkan ruang proses yang ringkas dengan proses awal ber-**PID 1** akibat pemetaan PID namespace, sementara host memiliki daftar proses yang jauh lebih luas. Pada pembatasan cgroups, `--cpus=0.5` menurunkan laju eksekusi tanpa menggagalkan proses, sedangkan `--memory=128m --memory-swap=128m` memicu penghentian paksa (`exit=137`, `SIGKILL` `128 + 9`, `OOM=true`) ketika batas memori keras terlampaui.

Pengukuran `qwen2.5:0.5b` di container `so-ollama` lewat `ukur.py` memperlihatkan dampak dinamika memori dan cache: `dasar` (`muat_detik=0.0042`, `token_per_detik=28.85`, `pgfault=1`, `memori_mb=659.6`), `muat-hangat` (`muat_detik=2.6759`, `token_per_detik=29.16`, `pgfault=1`, `memori_mb=524.7`), dan `muat-dingin` (`muat_detik=3.4512`, `token_per_detik=30.13`, `pgfault=286`, `memori_mb=170.1`). Lonjakan `pgfault` dan waktu muat saat kondisi dingin menggambarkan peran **demand paging** ketika *page cache* dibersihkan, sementara *throughput* generasi tetap konsisten setelah model siap. Secara keseluruhan, container unggul pada efisiensi *overhead* dan waktu mulai, sedangkan VM menawarkan batas isolasi kernel tamu yang lebih terpisah.

# Proposal Tugas Akhir (Tahap Awal): Analisis Dampak Variasi Memori dan Jumlah Thread pada Beban Kerja LLM di Container

## 1. Baseline Pengukuran
Data awal `hasil.csv` pada `so-ollama` (`qwen2.5:0.5b`) menunjukkan `token_per_detik` di kisaran `28.85–30.13`, sedangkan `muat_detik` berubah dari `0.0042` (`dasar`) menjadi `2.6759` (`muat-hangat`) dan `3.4512` (`muat-dingin`) dengan `pgfault` naik dari `1` menjadi `286`.

## 2. Bagian A — Prediksi Saat Memori Dikurangi
Pengurangan batas memori bertahap akan menahan pemakaian di ambang cgroup, berpotensi menaikkan tekanan *paging*/reklamasi serta latensi, dan jika turun di bawah kebutuhan minimum akan memicu OOM killer (`exit=137`, `OOM=true`). Alasannya, memori yang dibatasi cgroup tidak dapat menampung bobot model, konteks, dan buffer kerja secara aman tanpa ruang reklamasi yang cukup.

## 3. Bagian B — Prediksi Saat Jumlah Thread Ditambah
Penambahan jumlah thread berpeluang meningkatkan *throughput* awal selama inti CPU (`nproc`) masih tersedia dan beban dapat diparalelkan. Namun, melampaui `nproc` atau memicu kontensi *lock*/sumber daya akan menaikkan `context_switch` dan membuat kenaikan performa melandai atau menurun karena *overhead* penjadwalan.

## 4. Rencana Pengendalian
Setiap uji mengubah satu variabel utama (batas memori atau jumlah thread), mempertahankan spesifikasi (`spesifikasi.txt`) serta kondisi cache/ulang yang konsisten, dan mencatat hasilnya ke `hasil.csv`.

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
