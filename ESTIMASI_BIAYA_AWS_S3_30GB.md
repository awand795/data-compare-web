# Estimasi Biaya AWS S3 — Transfer File 30 GB+ (Sync SSH & API)

Dokumen ini merinci estimasi biaya **Amazon S3 Standard** untuk region **Asia Pacific (Singapore) — `ap-southeast-1`** (sesuai bucket `erp-file-213353515801-ap-southeast-1-an`) berdasarkan tarif resmi AWS S3.

> **Kurs Saat Ini (24 Des 2026):** `1 USD = Rp 18.425` *(nilai tengah pasar ~Rp 18.423 – Rp 18.425; tagihan aktual dapat berbeda mengikuti kurs bank/kartu kredit & PPN).*
> **Referensi Resmi:** AWS S3 Pricing — `ap-southeast-1` (Singapore).

---

## 1. Tarif Resmi AWS S3 (`ap-southeast-1` / Singapore)

| Komponen Biaya | Tarif Resmi AWS (`ap-southeast-1`) | Catatan |
| :--- | :--- | :--- |
| **Storage — S3 Standard** (50 TB pertama) | **$0.025 (Rp 461) / GB / bulan** | Dihitung per GB-bulan rata-rata yang tersimpan |
| **Data Transfer IN (Upload / Ingress)** | **$0.00 (Rp 0 — GRATIS)** | Upload dari server lokal/SSH/API ke S3 gratis |
| **Request `PUT`, `COPY`, `POST`, `LIST`** | **$0.005 (Rp 92) / 1.000 request** | Dipakai saat upload file (`PUT`) & listing folder (`LIST`) |
| **Request `GET`, `HEAD`, `SELECT`, dll.** | **$0.0004 (Rp 7) / 1.000 request** | Dipakai saat cek file (`HEAD`), download & preview (`GET`) |
| **Request `DELETE`** | **$0.00 (Rp 0 — GRATIS)** | Menghapus file dari S3 gratis |
| **Data Transfer OUT (Download / Egress)** | **100 GB pertama/bulan: $0.00 (Rp 0 — GRATIS)** | Setelah 100 GB: **$0.12 (Rp 2.211) / GB** (s/d 10 TB/bulan) |
| **Transfer ke sesama `ap-southeast-1` / CloudFront** | **$0.00 (Rp 0 — GRATIS)** | Gratis jika diakses lewat CloudFront atau EC2 di Singapore |

*(Catatan: Tarif `Data Transfer OUT` Free Tier 100 GB/bulan berlaku gabungan untuk seluruh layanan AWS dalam satu akun.)*

---

## 2. Rincian Estimasi Transfer **30 GB** (Upload Awal via Sync / API)

Jumlah request `PUT` sangat bergantung pada **jumlah file** di dalam 30 GB tersebut. Berikut 3 skenario umum:

| Skenario (Total 30 GB) | Estimasi Jumlah File | Biaya Ingress (Upload) | Biaya `PUT` Request | Biaya `HEAD` Cek Duplikat* | **Total Biaya Sekali Transfer** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **A. File Kecil (~300 KB)** *(foto terkompresi)* | ~100.000 file | $0.00 (Rp 0) | `100 × $0.005` = **$0.50 (Rp 9.213)** | `100 × $0.0004` = **$0.04 (Rp 737)** | **$0.54 (Rp 9.950)** |
| **B. File Sedang (~1 MB)** *(PDF / dokumen)* | ~30.000 file | $0.00 (Rp 0) | `30 × $0.005` = **$0.15 (Rp 2.764)** | `30 × $0.0004` = **$0.012 (Rp 221)** | **$0.162 (Rp 2.985)** |
| **C. File Besar (~3 MB)** *(foto resolusi tinggi)* | ~10.000 file | $0.00 (Rp 0) | `10 × $0.005` = **$0.05 (Rp 921)** | `10 × $0.0004` = **$0.004 (Rp 74)** | **$0.054 (Rp 995)** |

*\*Catatan: `HEAD` request hanya dipanggil oleh Darkosync jika file masih berstatus `PENDING` dan `Overwrite = OFF`. Jika file sudah tercatat di checkpoint (`UPLOADED`/`SKIPPED`) dengan ukuran & `mtime` sama, Darkosync tidak memanggil `HEAD` maupun `PUT` lagi (**$0.00 (Rp 0)**).*

---

## 3. Rincian Biaya **Bulanan** (Storage + Transfer + Request)

### A. Penyimpanan **30 GB** (S3 Standard)
- **30 GB Storage**: `30 GB × $0.025` = **$0.75 (Rp 13.819) / bulan**
- **50 GB Storage**: `50 GB × $0.025` = **$1.25 (Rp 23.031) / bulan**
- **100 GB Storage**: `100 GB × $0.025` = **$2.50 (Rp 46.063) / bulan**

### B. Jika Ada **Download / Preview di S3 Gallery / API** (Egress)
Misalkan dalam 1 bulan user membuka/mengunduh file total **20 GB** (~20.000 request `GET`):
- **Data Transfer OUT**: **$0.00 (Rp 0)** *(selama total egress akun AWS < 100 GB/bulan)*
- **Request `GET`**: `20 × $0.0004` = **$0.008 (Rp 147)**

Jika total download/preview **melebihi 100 GB/bulan** (misal **150 GB/bulan**, kelebihan **50 GB**):
- **Data Transfer OUT**: `50 GB × $0.12` = **$6.00 (Rp 110.550)**
- **Request `GET`** (asumsi 150.000 file): `150 × $0.0004` = **$0.06 (Rp 1.106)**

### C. Estimasi Total **Bulan Pertama** (Upload 30 GB + Simpan 30 GB + Preview wajar < 100 GB)

| Skenario (30 GB) | Upload Awal (`PUT`+`HEAD`) | Storage (1 bulan) | Preview / `GET` (~10.000 req) | **Total Bulan Pertama** |
| :--- | :---: | :---: | :---: | :---: |
| **File Kecil (~100.000 file)** | $0.54 (Rp 9.950) | $0.75 (Rp 13.819) | $0.004 (Rp 74) | **~$1.294 (Rp 23.842)** |
| **File Sedang (~30.000 file)** | $0.162 (Rp 2.985) | $0.75 (Rp 13.819) | $0.004 (Rp 74) | **~$0.916 (Rp 16.877)** |
| **File Besar (~10.000 file)** | $0.054 (Rp 995) | $0.75 (Rp 13.819) | $0.004 (Rp 74) | **~$0.808 (Rp 14.887)** |

Bulan ke-2 dan seterusnya (jika tidak ada file baru dan download masih di bawah 100 GB/bulan): cukup biaya **Storage ~$0.75 (Rp 13.819) / bulan** + sedikit biaya `LIST` saat membuka folder di S3 Gallery (**$0.005 (Rp 92) / 1.000 LIST**).

---

## 4. Perbandingan Biaya Sync Rutin: `Overwrite = OFF` vs `Overwrite = ON`

Untuk total **30 GB** yang di-sync ulang **setiap hari (30x/bulan)**, dibagi berdasarkan ukuran file (**sudah termasuk Storage 30 GB/bulan**):

| Skenario (Total 30 GB) | Mode Sync | Upload Ulang (`PUT` / bulan) | Biaya Request `PUT` / bln | Storage 30 GB / bln | **Total / Bulan** |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **A. File Kecil (~300 KB)** *(~100.000 file)* | `Overwrite = OFF` | Hanya file baru/berubah | ~$0.00 (Rp 0) | $0.75 (Rp 13.819) | **~$0.75 (Rp 13.819)** |
| **A. File Kecil (~300 KB)** *(~100.000 file)* | `Overwrite = ON` | `30 × 100.000 = 3.000.000 PUT` | $15.00 (Rp 276.375) | $0.75 (Rp 13.819) | **$15.75 (Rp 290.194)** |
| **B. File Sedang (~1 MB)** *(~30.000 file)* | `Overwrite = OFF` | Hanya file baru/berubah | ~$0.00 (Rp 0) | $0.75 (Rp 13.819) | **~$0.75 (Rp 13.819)** |
| **B. File Sedang (~1 MB)** *(~30.000 file)* | `Overwrite = ON` | `30 × 30.000 = 900.000 PUT` | $4.50 (Rp 82.913) | $0.75 (Rp 13.819) | **$5.25 (Rp 96.731)** |
| **C. File Besar (~3 MB)** *(~10.000 file)* | `Overwrite = OFF` | Hanya file baru/berubah | ~$0.00 (Rp 0) | $0.75 (Rp 13.819) | **~$0.75 (Rp 13.819)** |
| **C. File Besar (~3 MB)** *(~10.000 file)* | `Overwrite = ON` | `30 × 10.000 = 300.000 PUT` | $1.50 (Rp 27.638) | $0.75 (Rp 13.819) | **$2.25 (Rp 41.456)** |

*(Bandwidth upload/ingress tetap **$0.00 (Rp 0)** pada kedua mode, namun biaya request `PUT` akan menumpuk jika `Overwrite = ON` dipakai untuk sync rutin — terutama untuk file kecil yang jumlahnya banyak.)*

---

## 5. Tips Menghemat Biaya S3

1. **Selalu matikan `Overwrite`** pada job sync terjadwal agar file yang sudah ter-upload tidak memicu `PUT` ulang.
2. **Aktifkan S3 Lifecycle Rule** untuk file arsip lama (> 90 hari) ke **S3 Standard-IA** atau **S3 Glacier Instant Retrieval** agar biaya storage turun signifikan.
3. **Jika akses download/preview melebihi 100 GB/bulan**, taruh **CloudFront** di depan bucket (transfer S3 &rarr; CloudFront gratis, dan CloudFront punya free tier egress sendiri).
4. **Kompres / batasi ukuran file** sebelum upload jika memungkinkan untuk menekan biaya storage jangka panjang.
