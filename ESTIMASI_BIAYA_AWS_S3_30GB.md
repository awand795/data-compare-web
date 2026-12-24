# Estimasi Biaya AWS S3 — Transfer File 30 GB+ (Sync SSH & API)

Dokumen ini merinci estimasi biaya **Amazon S3 Standard** untuk region **Asia Pacific (Singapore) — `ap-southeast-1`** (sesuai bucket `erp-file-213353515801-ap-southeast-1-an`) berdasarkan tarif resmi AWS S3.

> **Asumsi Kurs Estimasi:** `1 USD = Rp 16.000` (nominal Rupiah dapat berbeda mengikuti kurs aktual & pajak/PPN tagihan AWS).
> **Referensi Resmi:** AWS S3 Pricing — `ap-southeast-1` (Singapore).

---

## 1. Tarif Resmi AWS S3 (`ap-southeast-1` / Singapore)

| Komponen Biaya | Tarif Resmi AWS (`ap-southeast-1`) | Catatan |
| :--- | :--- | :--- |
| **Storage — S3 Standard** (50 TB pertama) | **$0.025 / GB / bulan** | Dihitung per GB-bulan rata-rata yang tersimpan |
| **Data Transfer IN (Upload / Ingress)** | **$0.00 (GRATIS)** | Upload dari server lokal/SSH/API ke S3 gratis |
| **Request `PUT`, `COPY`, `POST`, `LIST`** | **$0.005 / 1.000 request** | Dipakai saat upload file (`PUT`) & listing folder (`LIST`) |
| **Request `GET`, `HEAD`, `SELECT`, dll.** | **$0.0004 / 1.000 request** | Dipakai saat cek file (`HEAD`), download & preview (`GET`) |
| **Request `DELETE`** | **$0.00 (GRATIS)** | Menghapus file dari S3 gratis |
| **Data Transfer OUT (Download / Egress)** | **100 GB pertama/bulan: GRATIS** | Setelah 100 GB: **$0.12 / GB** (s/d 10 TB/bulan) |
| **Transfer ke sesama `ap-southeast-1` / CloudFront** | **$0.00 (GRATIS)** | Gratis jika diakses lewat CloudFront atau EC2 di Singapore |

*(Catatan: Tarif `Data Transfer OUT` Free Tier 100 GB/bulan berlaku gabungan untuk seluruh layanan AWS dalam satu akun.)*

---

## 2. Rincian Estimasi Transfer **30 GB** (Upload Awal via Sync / API)

Jumlah request `PUT` sangat bergantung pada **jumlah file** di dalam 30 GB tersebut. Berikut 3 skenario umum:

| Skenario (Total 30 GB) | Estimasi Jumlah File | Biaya Ingress (Upload) | Biaya `PUT` Request | Biaya `HEAD` Cek Duplikat* | **Total Biaya Sekali Transfer** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **A. File Kecil (~300 KB)** *(foto terkompresi)* | ~100.000 file | $0.00 | `100 × $0.005` = **$0.50** | `100 × $0.0004` = **$0.04** | **$0.54** *(~Rp 8.640)* |
| **B. File Sedang (~1 MB)** *(PDF / dokumen)* | ~30.000 file | $0.00 | `30 × $0.005` = **$0.15** | `30 × $0.0004` = **$0.012** | **$0.162** *(~Rp 2.592)* |
| **C. File Besar (~3 MB)** *(foto resolusi tinggi)* | ~10.000 file | $0.00 | `10 × $0.005` = **$0.05** | `10 × $0.0004` = **$0.004** | **$0.054** *(~Rp 864)* |

*\*Catatan: `HEAD` request hanya dipanggil oleh Darkosync jika file masih berstatus `PENDING` dan `Overwrite = OFF`. Jika file sudah tercatat di checkpoint (`UPLOADED`/`SKIPPED`) dengan ukuran & `mtime` sama, Darkosync tidak memanggil `HEAD` maupun `PUT` lagi (`$0.00`).*

---

## 3. Rincian Biaya **Bulanan** (Storage + Transfer + Request)

### A. Penyimpanan **30 GB** (S3 Standard)
- **Storage**: `30 GB × $0.025` = **$0.75 / bulan** *(~Rp 12.000)*
- **Jika 50 GB**: `50 GB × $0.025` = **$1.25 / bulan** *(~Rp 20.000)*
- **Jika 100 GB**: `100 GB × $0.025` = **$2.50 / bulan** *(~Rp 40.000)*

### B. Jika Ada **Download / Preview di S3 Gallery / API** (Egress)
Misalkan dalam 1 bulan user membuka/mengunduh file total **20 GB** (~20.000 request `GET`):
- **Data Transfer OUT**: **$0.00** *(selama total egress akun AWS < 100 GB/bulan)*
- **Request `GET`**: `20 × $0.0004` = **$0.008** *(~Rp 128)*

Jika total download/preview **melebihi 100 GB/bulan** (misal **150 GB/bulan**, kelebihan **50 GB**):
- **Data Transfer OUT**: `50 GB × $0.12` = **$6.00** *(~Rp 96.000)*
- **Request `GET`** (asumsi 150.000 file): `150 × $0.0004` = **$0.06** *(~Rp 960)*

### C. Estimasi Total **Bulan Pertama** (Upload 30 GB + Simpan 30 GB + Preview wajar < 100 GB)

| Skenario (30 GB) | Upload Awal (`PUT`+`HEAD`) | Storage (1 bulan) | Preview / `GET` (~10.000 req) | **Total Bulan Pertama** |
| :--- | :---: | :---: | :---: | :---: |
| **File Kecil (~100.000 file)** | $0.54 | $0.75 | $0.004 | **~$1.29** *(~Rp 20.700)* |
| **File Sedang (~30.000 file)** | $0.162 | $0.75 | $0.004 | **~$0.92** *(~Rp 14.700)* |
| **File Besar (~10.000 file)** | $0.054 | $0.75 | $0.004 | **~$0.81** *(~Rp 12.900)* |

Bulan ke-2 dan seterusnya (jika tidak ada file baru dan download masih di bawah 100 GB/bulan): cukup biaya **Storage ~$0.75 / bulan (~Rp 12.000)** + sedikit biaya `LIST` saat membuka folder di S3 Gallery (`$0.005 / 1.000 LIST` — 1.000 kali buka folder = `$0.005`).

---

## 4. Perbandingan Biaya Sync Rutin: `Overwrite = OFF` vs `Overwrite = ON`

Untuk **30 GB (~30.000 file)** yang di-sync ulang **setiap hari (30x/bulan)**:

| Mode Sync | Upload Ulang (`PUT`) | Biaya Request / Bulan |
| :--- | :--- | :---: |
| **`Overwrite = OFF`** *(pakai checkpoint Darkosync)* | Hanya file baru/berubah | **~$0.00** *(hanya file baru)* |
| **`Overwrite = ON`** *(upload ulang semua 30.000 file/hari)* | `30 × 30.000 = 900.000 PUT` | **`900 × $0.005 = $4.50 / bulan`** *(~Rp 72.000)* |

*(Bandwidth upload/ingress tetap **$0.00** pada kedua mode, namun biaya request `PUT` akan menumpuk jika `Overwrite = ON` dipakai untuk sync rutin.)*

---

## 5. Tips Menghemat Biaya S3

1. **Selalu matikan `Overwrite`** pada job sync terjadwal agar file yang sudah ter-upload tidak memicu `PUT` ulang.
2. **Aktifkan S3 Lifecycle Rule** untuk file arsip lama (> 90 hari) ke **S3 Standard-IA** atau **S3 Glacier Instant Retrieval** agar biaya storage turun signifikan.
3. **Jika akses download/preview melebihi 100 GB/bulan**, taruh **CloudFront** di depan bucket (transfer S3 &rarr; CloudFront gratis, dan CloudFront punya free tier egress sendiri).
4. **Kompres / batasi ukuran file** sebelum upload jika memungkinkan untuk menekan biaya storage jangka panjang.
