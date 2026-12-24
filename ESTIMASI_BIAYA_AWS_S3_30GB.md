# Estimasi Biaya AWS S3 — 30 GB+ (`ap-southeast-1` Singapore)

> **Kurs:** `1 USD = Rp 18.425` *(nilai pasar 24 Des 2026; tagihan aktual mengikuti kurs bank & PPN).*
> **Region:** Asia Pacific (Singapore) — `ap-southeast-1`

---

## 1. Tarif Resmi AWS S3

| Komponen | Tarif Resmi |
| :--- | :--- |
| **Storage (S3 Standard)** | `$0.025 (Rp 461) / GB / bulan` |
| **Upload / Ingress (bandwidth masuk)** | **Gratis (`$0.00` / `Rp 0`)** |
| **Request `PUT`, `COPY`, `POST`, `LIST`** | `$0.005 (Rp 92) / 1.000 request` |
| **Request `GET`, `HEAD`, dll.** | `$0.0004 (Rp 7) / 1.000 request` |
| **Request `DELETE`** | **Gratis (`$0.00` / `Rp 0`)** |
| **Download / Egress ke Internet** | 100 GB pertama/bln **Gratis**, selebihnya `$0.12 (Rp 2.211) / GB` |

---

## 2. Hitungan Biaya per 1x Upload (Total 30 GB)

| Skenario (Total 30 GB) | Estimasi Jumlah File | Bandwidth Upload | Request `PUT` | **Total 1x Upload + Storage 1 Bln** |
| :--- | :---: | :---: | :---: | :---: |
| **File Kecil (~300 KB)** | ~100.000 file | Gratis (Rp 0) | `$0.50 (Rp 9.213)` | **`$1.25 (Rp 23.031)`** |
| **File Sedang (~1 MB)** | ~30.000 file | Gratis (Rp 0) | `$0.15 (Rp 2.764)` | **`$0.90 (Rp 16.583)`** |
| **File Besar (~3 MB)** | ~10.000 file | Gratis (Rp 0) | `$0.05 (Rp 921)` | **`$0.80 (Rp 14.740)`** |

*(Storage 30 GB/bulan = `30 × $0.025` = **`$0.75 (Rp 13.819) / bulan`**.)*

---

## 3. Biaya Storage Jika Bertambah

| Total Kapasitas | Biaya Storage / Bulan |
| :---: | :---: |
| **30 GB** | `$0.75 (Rp 13.819)` |
| **50 GB** | `$1.25 (Rp 23.031)` |
| **100 GB** | `$2.50 (Rp 46.063)` |

---

## 4. Biaya Preview / Download & List Folder

- **Preview / `GET` (10.000x)**: `$0.004 (Rp 74)`
- **Buka folder / `LIST` (1.000x)**: `$0.005 (Rp 92)`
- **Download / Egress ≤ 100 GB/bulan**: **Gratis (`Rp 0`)**
- **Download / Egress > 100 GB/bulan**: `$0.12 (Rp 2.211)` per GB kelebihannya

---

## 5. Kesimpulan Cepat (100.000 File / 30 GB)

- **1x upload 100.000 file (30 GB)**: `$0.50 (Rp 9.213)` *(bandwidth upload gratis)*
- **Storage 30 GB / bulan**: `$0.75 (Rp 13.819)`
- **Total 1x upload + simpan 1 bulan**: **`~$1.25 (Rp 23.031)`**
- **Setiap tambahan upload 100.000 file (30 GB) baru**: `+$0.50 (Rp 9.213)` sekali bayar + `+$0.75 (Rp 13.819) / bulan` storage.
