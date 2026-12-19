# Proposal Tugas Akhir (Tahap Awal): Analisis Dampak Variasi Memori dan Jumlah Thread pada Beban Kerja LLM di Container

## 1. Baseline Pengukuran
Data awal `hasil.csv` pada `so-ollama` (`qwen2.5:0.5b`) menunjukkan `token_per_detik` di kisaran `28.85–30.13`, sedangkan `muat_detik` berubah dari `0.0042` (`dasar`) menjadi `2.6759` (`muat-hangat`) dan `3.4512` (`muat-dingin`) dengan `pgfault` naik dari `1` menjadi `286`.

## 2. Bagian A — Prediksi Saat Memori Dikurangi
Pengurangan batas memori bertahap akan menahan pemakaian di ambang cgroup, berpotensi menaikkan tekanan *paging*/reklamasi serta latensi, dan jika turun di bawah kebutuhan minimum akan memicu OOM killer (`exit=137`, `OOM=true`). Alasannya, memori yang dibatasi cgroup tidak dapat menampung bobot model, konteks, dan buffer kerja secara aman tanpa ruang reklamasi yang cukup.

## 3. Bagian B — Prediksi Saat Jumlah Thread Ditambah
Penambahan jumlah thread berpeluang meningkatkan *throughput* awal selama inti CPU (`nproc`) masih tersedia dan beban dapat diparalelkan. Namun, melampaui `nproc` atau memicu kontensi *lock*/sumber daya akan menaikkan `context_switch` dan membuat kenaikan performa melandai atau menurun karena *overhead* penjadwalan.

## 4. Rencana Pengendalian
Setiap uji mengubah satu variabel utama (batas memori atau jumlah thread), mempertahankan spesifikasi (`spesifikasi.txt`) serta kondisi cache/ulang yang konsisten, dan mencatat hasilnya ke `hasil.csv`.
