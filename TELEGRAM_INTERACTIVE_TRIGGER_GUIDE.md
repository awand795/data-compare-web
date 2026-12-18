# Panduan Umum Notifikasi Telegram Interaktif, Email OTP & Slash Commands (Darkosync)

Panduan ini bersifat **general & dinamis** sehingga bisa diterapkan untuk tabel, view, **Scheduler**, maupun **Real-Time Watcher** apa saja di database Anda.

---

## 1. Alur Registrasi Bot Telegram (Email OTP 6 Digit)

1. User membuka bot Telegram dan mengetik **`/start`**.
2. Bot meminta user mengetik **alamat email**.
3. Sistem mengirim **kode OTP 6 digit** ke email tersebut (berlaku **1 jam**).
4. User mengetikkan 6 digit OTP di Telegram -> status menjadi **Verified**.
5. Setelah verified, bot menawarkan tombol opsional **`✅ Yes, Bagikan Nomor HP`** / **`❌ No`** (jika diabaikan, akun tetap aktif via email).
6. **Kirim Ulang OTP (`/resend` atau tombol `🔄 Kirim Ulang OTP`)**: user mengetik ulang email, dengan rate limit **cooldown 60 detik** & maksimal **5x per jam**.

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

Baik dari **Scheduler** maupun **Real-Time Watcher (`PG_LISTEN_NOTIFY` / `POLLING_WATERMARK`)**, sistem otomatis membaca 2 kolom/field JSON berikut jika tersedia di hasil query / payload:

| Nama Kolom | Tipe | Fungsi |
| :--- | :--- | :--- |
| `buttons` *(atau `reply_markup`)* | JSON Array 2D / JSON String | Susunan tombol inline di bawah pesan rekap (`[[tombol_baris_1], [tombol_kiri, tombol_kanan]]`) |
| `button_details` *(atau `details`)* | JSON Object / JSON String | Peta `"key": "teks_detail"` berisi teks lengkap yang dikirim saat tombol dengan `"key"` tersebut diklik |

### Format Item Tombol di `buttons`
- Tombol detail interaktif: `{"text": "Label Tombol", "key": "kunci_unik"}`
- Tombol link eksternal: `{"text": "Buka Web", "url": "https://..."}`

### Mekanisme Saat Tombol Diklik (Mendukung Data Panjang / Banyak Baris)
- Saat pesan dikirim, Darkosync menyimpan seluruh isi `button_details` ke tabel `telegram_interactive_messages` dan hanya mengirim token pendek `d:<token>:<index>` ke `callback_data` Telegram (sehingga **aman dari batas 64 byte Telegram** meski isi detailnya sangat panjang).
- Ketika user menekan tombol:
  - Jika panjang teks detail **≤ 3.900 karakter**: bot mengedit pesan rekap (`editMessageText`) menampilkan detail + tombol **`⬅️ Kembali ke Rekap`**.
  - Jika panjang teks detail **> 3.900 karakter** (misal hasil detail dari 8+ header beserta seluruh itemnya sangat panjang): bot otomatis memecah pesan menjadi beberapa bagian berurutan (`chunk_telegram_message`) dan **mengirimkan seluruh datanya secara utuh** tanpa terpotong, dengan tombol **`⬅️ Kembali ke Rekap`** di bagian terakhir.

---

## 5. Pola SQL Lengkap: `COUNT` dari Tabel Header + Ambil Detail Lengkap dari Tabel Lain

Misalkan skenario Anda:
- Ada **Tabel Header**: `tabel_pengajuan_header` (`id_header`, `approver_id`, `grup`, `no_dokumen`, `pemohon`, `tanggal`, `status`) — misalnya di sini ada **8 pengajuan belum di-approve** (`status = 'PENDING'`).
- Ada **Tabel Detail / Tabel Lain**: `tabel_pengajuan_detail` (`id_header`, `nama_barang`, `qty`, `satuan`, `nominal`) — berisi rincian item di dalam masing-masing header.
- Ada **Tabel/View Penerima**: `tabel_user_rekap` (`user_id`, `user_email`, `user_chat_id`, `user_hp`).

Berikut pola SQL lengkap dengan komentar jelas di setiap langkahnya:

```sql
WITH
-- ============================================================================
-- [STEP 1] COUNT & REKAP DARI TABEL HEADER
-- Mengambil jumlah dokumen yang belum di-approve dari TABEL HEADER per grup
-- (Contoh: hasilnya misal ada 8 dokumen PENDING di grup tertentu)
-- ============================================================================
header_count_per_grup AS (
    SELECT
        h.approver_id,
        h.grup AS group_key,
        COUNT(DISTINCT h.id_header) AS total_header_pending
    FROM tabel_pengajuan_header h
    WHERE h.status = 'PENDING'
    GROUP BY h.approver_id, h.grup
),

-- ============================================================================
-- [STEP 2] SELECT & JOIN KE TABEL DETAIL / TABEL LAIN
-- Mengambil seluruh rincian lengkap dari TABEL HEADER + TABEL DETAIL (tabel lain)
-- agar saat tombol diklik, SEMUA detail item dari ke-8 header tersebut terkirim.
-- ============================================================================
detail_per_header AS (
    SELECT
        h.approver_id,
        h.grup AS group_key,
        h.id_header,
        h.no_dokumen,
        h.pemohon,
        h.tanggal,
        -- Gabungkan semua baris dari TABEL DETAIL milik header ini menjadi list teks
        COALESCE(
            STRING_AGG(
                format('   ◦ %s (%s %s) — Rp %s', d.nama_barang, d.qty, d.satuan, d.nominal),
                E'\n'
                ORDER BY d.nama_barang
            ),
            '   ◦ (Tidak ada baris detail)'
        ) AS item_detail_text
    FROM tabel_pengajuan_header h
    -- >>> JOIN KE TABEL LAIN (tabel_pengajuan_detail) <<<
    LEFT JOIN tabel_pengajuan_detail d
        ON d.id_header = h.id_header
    WHERE h.status = 'PENDING'
    GROUP BY h.approver_id, h.grup, h.id_header, h.no_dokumen, h.pemohon, h.tanggal
),

-- Gabungkan seluruh header + detailnya per grup untuk isi teks ketika tombol diklik
detail_per_grup AS (
    SELECT
        dh.approver_id,
        dh.group_key,
        STRING_AGG(
            format(
                E'📄 <b>%s</b> | %s (%s)\n%s',
                dh.no_dokumen,
                dh.pemohon,
                dh.tanggal,
                dh.item_detail_text
            ),
            E'\n\n'
            ORDER BY dh.tanggal DESC, dh.no_dokumen
        ) AS full_detail_lines
    FROM detail_per_header dh
    GROUP BY dh.approver_id, dh.group_key
),

-- ============================================================================
-- [STEP 3] GABUNGKAN COUNT HEADER + DETAIL LENGKAP MENJADI:
--   - summary_lines  : teks ringkasan di pesan utama (menampilkan COUNT header)
--   - buttons        : daftar tombol inline otomatis sejumlah grup yang ada
--   - button_details : isi lengkap dari TABEL LAIN untuk masing-masing tombol
-- ============================================================================
rekap_per_user AS (
    SELECT
        hc.approver_id,
        SUM(hc.total_header_pending) AS grand_total_pending,

        -- Teks ringkasan di pesan utama, misal: "📌 Pembelian: 8 belum approve"
        STRING_AGG(
            format('📌 %s: <b>%s</b> belum di-approve', hc.group_key, hc.total_header_pending),
            E'\n'
            ORDER BY hc.group_key
        ) AS summary_lines,

        -- Tombol otomatis terbentuk sesuai jumlah grup (1 tombol per baris)
        -- Nilai 'key' harus sama persis dengan key di button_details di bawah
        jsonb_agg(
            jsonb_build_array(
                jsonb_build_object(
                    'text', format('🔍 %s (%s)', hc.group_key, hc.total_header_pending),
                    'key', hc.group_key
                )
            )
            ORDER BY hc.group_key
        ) || jsonb_build_array(
            jsonb_build_array(jsonb_build_object('text', '❓ Help', 'key', 'help'))
        ) AS buttons,

        -- Isi detail lengkap yang diambil dari TABEL HEADER + TABEL DETAIL (Step 2)
        jsonb_object_agg(
            hc.group_key,
            format(
                E'📋 <b>Detail %s (%s dokumen belum approve)</b>\n\n%s',
                hc.group_key,
                hc.total_header_pending,
                dg.full_detail_lines
            )
        ) || jsonb_build_object(
            'help', E'❓ <b>Panduan</b>\nKlik salah satu tombol di atas untuk melihat seluruh rincian dokumen & item detail.'
        ) AS button_details
    FROM header_count_per_grup hc
    JOIN detail_per_grup dg
        ON dg.approver_id = hc.approver_id
       AND dg.group_key   = hc.group_key
    GROUP BY hc.approver_id
)

-- ============================================================================
-- [STEP 4] SELECT FINAL UNTUK DARKOSYNC (Scheduler / Watcher)
-- Kolom penerima (user_email, user_chat_id, user_hp) + pesan + buttons + button_details
-- ============================================================================
SELECT
    u.user_email,
    u.user_chat_id,
    u.user_hp,
    format(
        E'📊 <b>Rekap Approval Pending: %s Dokumen</b>\n\n%s\n\n<i>Klik tombol di bawah untuk melihat detail lengkap:</i>',
        r.grand_total_pending,
        r.summary_lines
    ) AS pesan,
    r.buttons,
    r.button_details
FROM rekap_per_user r
JOIN tabel_user_rekap u
    ON u.user_id = r.approver_id;
```

### Tips Tambahan
1. **Satu Tombol Gabungan untuk Semua 8 Header (Tanpa Pecah per Grup):**
   Jika rekap Anda hanya 1 angka total (misal `"Total: 8 dokumen belum di-approve"`) dan hanya butuh **1 tombol** `"📋 Lihat Semua Detail (8)"`:
   - `buttons`: `jsonb_build_array(jsonb_build_array(jsonb_build_object('text', format('📋 Lihat Semua Detail (%s)', total_header_pending), 'key', 'all_detail')))`
   - `button_details`: `jsonb_build_object('all_detail', full_detail_lines)`
2. **Grid 2 Kolom Otomatis:**
   Jika tombol grupnya banyak dan ingin tampil **2 tombol per baris**, beri nomor urut `ROW_NUMBER() OVER (PARTITION BY approver_id ORDER BY group_key) AS rn`, kelompokkan dengan `(rn - 1) / 2` menggunakan `jsonb_agg` di CTE dalam, lalu `jsonb_agg` lagi di CTE luar.
3. **Batas Panjang Pesan Detail:**
   Jika semua baris dari 8 header + detailnya digabung melebihi 3.900 karakter, bot **tidak membuang data** — Darkosync otomatis memecah teks menjadi `[Bagian 1/N]` ... `[Bagian N/N]` sehingga seluruh data tetap terkirim.

---

## 6. Penerapan di Scheduler vs Real-Time Watcher

### A. Pakai **Telegram Scheduler** (Cocok untuk Rekap Berkala / Hasil Trigger ke Tabel Antrean)
Gunakan cara ini jika Anda ingin kirim rekap terjadwal (misal tiap jam / setiap pagi) atau trigger mengisi tabel rekap lalu Scheduler mengirimkannya:
1. Buka menu **Telegram -> Jadwal & Kirim**.
2. Pilih **Mode Penerima**: `Dari Kolom Tabel / JSON (Dynamic)`.
3. Masukkan **SQL Query** menggunakan pola Step 1–4 di atas (menghasilkan kolom `user_email`, `user_chat_id`, `user_hp`, `pesan`, `buttons`, `button_details`).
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
   - **Query Lookup ke View**: masukkan query Step 1–4 di atas dengan filter `WHERE u.user_id = :approver_id` (di CTE `header_count_per_grup` & `detail_per_header` bisa langsung filter `AND h.approver_id = :approver_id` agar lebih cepat).
   - **Template Pesan**: `{{pesan}}`
   - **Mode Penerima**: `Dari Kolom Tabel / JSON (Dynamic)`
   - Simpan & aktifkan Watcher.

Dengan kedua cara di atas, **Scheduler** maupun **Watcher** sama-sama bisa menghitung `COUNT` dari tabel header, menampilkan tombol interaktif, dan mengirim seluruh detail lengkap dari tabel lain saat tombol diklik.

---

## 7. Tombol Bersarang Multi-Level (Nested Inline Buttons — Unlimited Depth)

Darkosync mendukung **menu tombol bertingkat (nested inline buttons)** hingga beberapa level (Level 1 &rarr; Level 2 &rarr; Level 3 &rarr; dst.).

Caranya, pada `button_details`, isi value dari sebuah `key` bukan hanya string teks, melainkan **JSON object** berisi `"text"` dan `"buttons"`:

- `"text"`: Teks pesan HTML yang tampil saat tombol tersebut diklik.
- `"buttons"`: Array 2D tombol lanjutan yang muncul di dalam layar tersebut.
- **Navigasi Kembali**:
  - Gunakan `"key": "__back__"` untuk kembali ke **Pesan Utama / Rekap (Level 1)**.
  - Gunakan `"key": "nama_key_parent"` untuk kembali ke layar **Level sebelumnya** (misalnya kembali dari Detail Cabang ke Daftar Cabang).

### Contoh Struktur Nested Multi-Level (Level 1 &rarr; Level 2 &rarr; Level 3)

```json
// Kolom `buttons` (Pesan Utama / Level 1)
[
  [{"text": "🔍 Lihat Daftar Cabang Baru (+2)", "key": "daftar_cabang"}],
  [{"text": "❓ Panduan", "key": "help"}]
]
```

```json
// Kolom `button_details` (Level 2 & Level 3)
{
  "daftar_cabang": {
    "text": "📋 <b>DAFTAR CABANG BARU HARI INI (+2)</b>\nPilih cabang untuk lihat detail:",
    "buttons": [
      [{"text": "🏢 C001 — Jakarta", "key": "cab_C001"}],
      [{"text": "🏢 C002 — Bandung", "key": "cab_C002"}],
      [{"text": "⬅️ Kembali ke Rekap", "key": "__back__"}]
    ]
  },
  "cab_C001": {
    "text": "🏢 <b>DETAIL CABANG C001</b>\nNama: Jakarta\nKota: Jakarta Pusat",
    "buttons": [
      [{"text": "👥 Lihat Karyawan Cabang", "key": "emp_C001"}],
      [{"text": "⬅️ Kembali ke Daftar Cabang", "key": "daftar_cabang"}],
      [{"text": "🏠 Kembali ke Rekap", "key": "__back__"}]
    ]
  },
  "emp_C001": {
    "text": "👥 <b>Karyawan C001</b>\n1. Budi\n2. Siti",
    "buttons": [
      [{"text": "⬅️ Kembali ke Detail Cabang", "key": "cab_C001"}],
      [{"text": "🏠 Kembali ke Rekap", "key": "__back__"}]
    ]
  },
  "help": "❓ <b>Panduan</b>\nKlik tombol untuk menelusuri daftar dan detail data."
}
```
