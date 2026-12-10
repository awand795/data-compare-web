# Panduan Sync Folder Server Linux (SSH/SFTP → S3) di DarkoSync

Fitur **Sync Folder Server (SSH)** memungkinkan DarkoSync menarik ratusan ribu file beserta struktur subfoldernya dari server Linux Ubuntu lain langsung ke AWS S3 **secara read-only tanpa perlu menginstall atau mengubah konfigurasi apa pun di server sumber**.

Seluruh proses berjalan penuh di **background server DarkoSync** (tetap berjalan meskipun browser ditutup) dan mendukung **checkpoint** agar tidak mengulang dari awal jika terhenti di tengah jalan.

---

## 1. Cara Membuka Menu
1. Buka tab **S3 Gallery** (`S3 Explorer`) di DarkoSync Studio.
2. Pada panel sidebar kiri bagian bawah, klik tombol **`Sync Folder Server (SSH)`**.

---

## 2. Penjelasan Setiap Kolom Form

### A. Tujuan S3
| Kolom | Wajib | Keterangan & Contoh |
| :--- | :---: | :--- |
| **Nama Job** | Ya | Nama bebas untuk identifikasi job, misal: `Migrasi Dokumen AppServ` |
| **S3 Profile Tujuan** | Ya | Pilih profile S3 yang sudah terdaftar, misal: `ERP` |
| **Bucket Tujuan** | Ya | Nama bucket S3 tujuan, misal: `erp-file-213353515801-ap-southeast-1-an` |
| **Base Prefix S3 (Opsional)** | Tidak | Folder root tujuan di dalam bucket, misal: `appserv/uploads/`. Kosongkan jika ingin masuk langsung ke root bucket. |

> **Catatan Mapping Path:**
> Jika folder sumber adalah `/var/www/html/uploads` dan di dalamnya ada `2026/nota/a.pdf`, lalu `Base Prefix S3` diisi `appserv/`, maka file tersebut akan tersimpan di S3 dengan key: `appserv/2026/nota/a.pdf`.

---

### B. Koneksi Server Ubuntu Sumber (Read-Only)
| Kolom | Wajib | Keterangan & Contoh |
| :--- | :---: | :--- |
| **SSH Host / IP Ubuntu** | Ya | IP publik / VPN / hostname server Ubuntu sumber, misal: `103.xxx.xxx.xxx` |
| **SSH Port** | Ya | Port SSH server Ubuntu (default `22`, atau port custom seperti `8822`) |
| **SSH Username** | Ya | Username SSH yang memiliki izin baca (`read`) ke folder sumber, misal: `ubuntu` atau `awanda` |
| **SSH Password** | Opsional | Isi jika login menggunakan password. Kosongkan jika memakai Private Key `.pem`. |
| **Private Key PEM** | Opsional | Buka file `.pem` dengan text editor, copy seluruh isi (`-----BEGIN ...` sampai `-----END ...`), lalu paste di sini. |
| **Path Folder Sumber di Server Ubuntu** | Ya | Path absolut folder di server Ubuntu, misal: `/var/www/html/uploads` |

---

### C. Pengaturan Sync & Jadwal (Cron)
| Kolom | Default | Keterangan |
| :--- | :---: | :--- |
| **Filter Ekstensi** | *(kosong)* | - **Kosong**: sync semua file yang didukung S3 Explorer (**Gambar + PDF + Excel `.xls/.xlsx/.csv` + Word `.doc/.docx`**).<br>- **`*`**: sync **semua jenis file** apa pun.<br>- **Custom**: pisahkan dengan koma tanpa titik, misal `jpg,png,pdf,xlsx`. |
| **Worker Paralel (1–20)** | `6` | Jumlah file yang ditarik via SSH dan diupload ke S3 **secara bersamaan**.<br>- **Jam kerja** (agar server Ubuntu tetap ringan): `4–6`<br>- **Malam hari / migrasi ratusan ribu file**: `10–15` |
| **Cron Schedule WIB (Opsional)** | *(kosong)* | Format cron 6 kolom (`detik menit jam tgl bulan hari`) dalam zona waktu **WIB**:<br>- Tiap 15 menit: `0 */15 * * * *`<br>- Tiap 1 jam: `0 0 * * * *`<br>- Tiap malam jam 23.00 WIB: `0 0 23 * * *` |
| **Aktifkan Schedule** | `false` | Centang jika ingin job otomatis dijalankan sesuai `Cron Schedule WIB`. Jika job sebelumnya masih berjalan saat jadwal tiba, eksekusi baru otomatis di-skip (anti-bentrok). |
| **Overwrite** | `false` | - **Tidak dicentang (Disarankan)**: file yang sudah ada di S3 otomatis **di-skip** sehingga aman & hemat bandwidth saat resume atau sync berkala.<br>- **Dicentang**: menimpa ulang file di S3 meski key-nya sudah ada. |

---

## 3. Urutan Menjalankan Sync

1. Isi seluruh form di atas.
2. Klik **`Test Koneksi SSH & Hitung File`** untuk memverifikasi koneksi ke server Ubuntu serta melihat estimasi jumlah file di folder sumber.
3. Klik **`Simpan Sync Job`**.
4. Pada daftar **Daftar Folder Sync Jobs** di bagian bawah:
   - Klik **`Run Now`** untuk langsung menjalankan sync di background. Anda bebas menutup browser kapan saja.
   - Klik **`Pause`** jika ingin menjeda proses sementara, lalu klik **`Lanjutkan`** nanti untuk meneruskan dari sisa file yang belum terupload.
   - Jika ada file gagal (misal karena timeout jaringan sesaat), klik **`Retry Gagal (N)`** untuk mengulang khusus file yang gagal saja.
   - Klik **`Logs`** untuk melihat daftar file yang gagal / baru saja diproses beserta pesan error-nya.

---

## 4. Cara Kerja & Keamanan (Untuk Ratusan Ribu File)

- **Read-Only di Server Ubuntu**: DarkoSync hanya menjalankan perintah `find ... -type f` (scan daftar file dalam beberapa detik) dan `cat` via koneksi SSH multiplexed (`ControlMaster`), tanpa menulis atau mengubah apa pun di server sumber.
- **Checkpoint di PostgreSQL**: Daftar file dicatat di tabel `s3_sync_checkpoints` (`PENDING`, `UPLOADED`, `SKIPPED`, `FAILED`). Jika proses berhenti atau server DarkoSync restart, run berikutnya otomatis melanjutkan hanya file yang masih `PENDING`.
- **Anti-Duplikasi di S3**: Saat `Overwrite` tidak dicentang, worker juga mengecek `HEAD` ke S3 sebelum upload sehingga tidak pernah mengupload ulang file yang sudah ada di bucket tujuan.
