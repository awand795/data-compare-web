# Panduan Umum Notifikasi Telegram Interaktif, Email OTP & Slash Commands (Darkosync)

Panduan ini bersifat **general & dinamis** sehingga bisa diterapkan untuk tabel, view, **Scheduler**, maupun **Real-Time Watcher** apa saja di database Anda.

---

## 1. Alur Registrasi Bot Telegram (Email OTP 6 Digit)

1. User membuka bot Telegram dan mengetik **`/start`**.
2. Bot meminta user mengetik **alamat email**.
3. Sistem mengirim **kode OTP 6 digit** ke email tersebut (berlaku **1 jam**).
4. User mengetikkan 6 digit OTP di Telegram -> status menjadi **Verified**.
5. Setelah verified, bot menawarkan tombol opsional **`Yes, Bagikan Nomor HP`** / **`No`** (jika diabaikan, akun tetap aktif via email).
6. **Kirim Ulang OTP (`/resend` atau tombol `🔄 Kirim Ulang OTP`)**: user harus mengetik ulang email, dengan rate limit **cooldown 60 detik** & maksimal **5x per jam**.

---

## 2. Daftar Perintah Slash (`/`) & Menu Bot Otomatis

Darkosync otomatis mendaftarkan menu perintah (`setMyCommands`) ke Telegram untuk setiap bot aktif sehingga muncul tombol **`Menu (/)`** di sisi kiri kolom chat:

| Perintah | Deskripsi di Menu | Fungsi |
| :--- | :--- | :--- |
| `/start` | Daftar / verifikasi email OTP atau cek info akun | Memulai registrasi Email OTP atau menampilkan info akun terverifikasi |
| `/setting` | Pengaturan notifikasi, email, nomor HP & bahasa | Menu inline untuk **Mute/Aktifkan Notifikasi**, **Ganti Email**, **Perbarui No. HP**, **Bahasa**, dan **Unregister** |
| `/language` | Pilih bahasa bot (Indonesia / English) | Mengganti bahasa respon bot (`🇮🇩 Indonesia` / `🇺🇸 English`), tersimpan per user (`/languange` juga didukung) |
| `/unregister` | Nonaktifkan / hapus registrasi notifikasi | Konfirmasi untuk menonaktifkan akun dan berhenti menerima notifikasi |
| `/help` | Panduan penggunaan & daftar perintah bot | Menampilkan panduan perintah dan Chat ID user |

---

## 3. Prioritas Kolom Penerima (`DYNAMIC_COLUMN`)

Pada **Real-Time Watcher** dan **Telegram Scheduler**, saat Mode Penerima = **`Dari Kolom Tabel / JSON (Dynamic)`**, sistem otomatis mencari kolom berikut secara berurutan (fallback ke kolom berikutnya jika kosong atau belum terdaftar di kontak):

1. **`user_email`** *(Prioritas 1)* — Cocokkan email terverifikasi OTP di Master Kontak.
2. **`user_chat_id`** *(Prioritas 2)* — Cocokkan `chat_id` Telegram (atau langsung kirim jika `@username` / ID grup `-100...`).
3. **`user_hp`** *(Prioritas 3, fallback `nomor_hp`)* — Cocokkan nomor HP (`08...` / `628...`) di Master Kontak.

---

## 4. Struktur Data Umum untuk Tombol Custom & Detail dari Tabel Lain

Baik dari **Scheduler** maupun **Real-Time Watcher (`PG_LISTEN_NOTIFY` / `POLLING_WATERMARK`)**, sistem akan otomatis membaca 2 kolom/field JSON berikut jika tersedia di hasil query / payload:

| Nama Kolom | Tipe | Fungsi |
| :--- | :--- | :--- |
| `buttons` *(atau `reply_markup`)* | JSON Array 2D / JSON String | Susunan tombol inline di bawah pesan rekap (`[[tombol_baris_1], [tombol_kiri, tombol_kanan]]`) |
| `button_details` *(atau `details`)* | JSON Object / JSON String | Peta `"key": "teks_detail"` untuk isi pesan saat masing-masing tombol diklik |

### Format Item Tombol di `buttons`
- Tombol detail interaktif: `{"text": "Label Tombol", "key": "kunci_unik"}`
- Tombol link eksternal: `{"text": "Buka Web", "url": "https://..."}`

Saat user menekan tombol dengan `"key": "kunci_unik"`, bot otomatis mengedit pesan (`editMessageText`) menampilkan `button_details["kunci_unik"]` + tombol **`⬅️ Kembali ke Rekap`**.

---

## 5. Pola SQL Dinamis Mengambil Detail dari Tabel Lain

Agar tombol & detail **100% dinamis mengikuti data di database** (tanpa hardcode nama cabang/kategori di query), gunakan kombinasi:
- **`STRING_AGG(...)`** pada tabel detail untuk menyusun daftar baris detail per grup.
- **`jsonb_agg(...)`** untuk membentuk array `buttons` secara otomatis sejumlah grup yang ada.
- **`jsonb_object_agg(...)`** untuk membentuk object `button_details` secara otomatis dari tabel detail lain.

### Contoh Template Query Dinamis (Ambil Rekap + Detail dari Tabel Lain)

Misalkan Anda punya:
- Tabel/View penerima rekap: `tabel_user_rekap` (berisi `user_id`, `user_email`, `user_chat_id`, `user_hp`)
- **Tabel lain** berisi item detail: `tabel_transaksi_detail` (berisi `approver_id`, `kategori`, `grup`, `kode_dokumen`, `pemohon`, `nominal`, `tanggal`, `status`)

```sql
WITH detail_per_grup AS (
    -- Ambil & format baris detail dari TABEL LAIN, dikelompokkan per user & grup/kategori
    SELECT
        d.approver_id,
        d.grup AS group_key,
        COUNT(*) AS total_item,
        STRING_AGG(
            format('• <b>%s</b> — %s (%s)', d.kode_dokumen, d.pemohon, d.tanggal),
            E'\n'
            ORDER BY d.tanggal DESC
        ) AS detail_lines
    FROM tabel_transaksi_detail d
    WHERE d.status = 'PENDING'
    GROUP BY d.approver_id, d.grup
),
rekap_per_user AS (
    -- Gabungkan seluruh grup menjadi: teks rekap + array buttons + object button_details
    SELECT
        g.approver_id,
        SUM(g.total_item) AS grand_total,
        STRING_AGG(
            format('📌 %s: <b>%s</b> pending', g.group_key, g.total_item),
            E'\n'
            ORDER BY g.group_key
        ) AS summary_lines,
        -- Tombol otomatis terbentuk sesuai jumlah grup yang punya data (1 tombol per baris)
        jsonb_agg(
            jsonb_build_array(
                jsonb_build_object(
                    'text', format('🔍 %s (%s)', g.group_key, g.total_item),
                    'key', g.group_key
                )
            )
            ORDER BY g.group_key
        ) || jsonb_build_array(
            jsonb_build_array(jsonb_build_object('text', '❓ Help', 'key', 'help'))
        ) AS buttons,
        -- Detail otomatis terbentuk sesuai key tombol masing-masing
        jsonb_object_agg(
            g.group_key,
            format(E'📋 <b>Detail %s (%s item)</b>\n\n%s', g.group_key, g.total_item, g.detail_lines)
        ) || jsonb_build_object(
            'help', E'❓ <b>Panduan</b>\nKlik salah satu tombol di atas untuk melihat rincian data dari tabel detail.'
        ) AS button_details
    FROM detail_per_grup g
    GROUP BY g.approver_id
)
SELECT
    u.user_email,
    u.user_chat_id,
    u.user_hp,
    format(E'📊 <b>Rekap Pending: %s</b>\n\n%s', r.grand_total, r.summary_lines) AS pesan,
    r.buttons,
    r.button_details
FROM rekap_per_user r
JOIN tabel_user_rekap u ON u.user_id = r.approver_id;
```

> **Tips Grid 2 Kolom Otomatis:** Jika ingin tombol tampil **2 kolom per baris** secara dinamis (seperti grid kategori), cukup kelompokkan index baris dengan `(ROW_NUMBER() OVER (...) - 1) / 2` lalu `jsonb_agg` dua kali!

---

## 6. Penerapan di Scheduler vs Real-Time Watcher

### A. Pakai **Telegram Scheduler** (Cocok untuk Rekap Berkala / Hasil Trigger ke Tabel Antrean)
Gunakan cara ini jika Anda ingin kirim rekap terjadwal (misal tiap jam / setiap pagi) atau trigger mengisi tabel rekap lalu Scheduler mengirimkannya:
1. Buka menu **Telegram -> Jadwal & Kirim**.
2. Pilih **Mode Penerima**: `Dari Kolom Tabel / JSON (Dynamic)`.
3. Masukkan **SQL Query** menggunakan pola `WITH detail_per_grup ...` di atas (yang menghasilkan kolom `user_email`, `user_chat_id`, `user_hp`, `pesan`, `buttons`, `button_details`).
4. Isi **Template Pesan**: `{{pesan}}`.
5. Atur **Cron Schedule** (atau jalankan manual dengan tombol **Kirim Sekarang**).

### B. Pakai **Real-Time Watcher (`PG_LISTEN_NOTIFY`)** (Cocok untuk Trigger Instan saat Data Berubah)
Gunakan cara ini jika setiap ada `INSERT`/`UPDATE` dari database trigger harus langsung mengirim rekap + tombol detail terbaru dari tabel lain:
1. **Di Trigger PostgreSQL**, cukup kirim ID user/dokumen yang berubah:
   ```sql
   PERFORM pg_notify('notifikasi_rekap', json_build_object('approver_id', NEW.approver_id)::text);
   ```
2. **Di Darkosync -> Telegram -> Real-Time Watcher**:
   - **Tipe Watcher**: `PostgreSQL LISTEN/NOTIFY`
   - **Nama Channel**: `notifikasi_rekap`
   - **Query Lookup ke View**: masukkan query `SELECT ... WHERE u.user_id = :approver_id` (menggunakan pola `WITH detail_per_grup ...` di atas untuk mengambil detail terbaru dari tabel lain).
   - **Template Pesan**: `{{pesan}}`
   - **Mode Penerima**: `Dari Kolom Tabel / JSON (Dynamic)`
   - Simpan & aktifkan Watcher.

Dengan kedua cara di atas, **Scheduler** maupun **Watcher** sama-sama bisa mengirim pesan rekap dengan tombol dinamis dan menampilkan detail langsung dari tabel lain saat tombol diklik.
