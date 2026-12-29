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
- Tombol kembali ke pesan utama (Level 1): `{"text": "⬅️ Kembali ke Rekap", "key": "__back__"}`

### Perbedaan `buttons` vs `button_details`

| | `buttons` | `button_details` |
| :--- | :--- | :--- |
| **Peran** | **Wujud tombol** yang tampil di pesan pertama (Level 1) | **Isi / respon** yang muncul **saat tombol diklik** |
| **Bentuk JSON** | **Array 2D** (`[ [tombol], [tombol] ]`) | **Object / kamus** (`{ "key": isi }`) |
| **Fungsi SQL** | `jsonb_build_array` / `jsonb_agg` | `jsonb_build_object` / `jsonb_object_agg` |
| **Isi utama** | `text` (label tombol) + `key` (ID penghubung) | `"key": "teks"` (1 level) **atau** `"key": { "text": "...", "buttons": [...] }` (nested) |

> **Analoginya:** `buttons` adalah **daftar tombol di menu**, sedangkan `button_details` adalah **halaman tujuan** masing-masing tombol yang dihubungkan oleh **`key` yang sama**.

### Fungsi SQL Standar yang Dipakai

| Kebutuhan | Fungsi PostgreSQL |
| :--- | :--- |
| **1 tombol penuh (1 baris)** | `jsonb_build_array(jsonb_build_array(jsonb_build_object('text', 'Label', 'key', 'kunci_1')))` |
| **2 tombol sejajar (grid 2 kolom)** | `jsonb_build_array(jsonb_build_object('text', 'Kiri', 'key', 'k1'), jsonb_build_object('text', 'Kanan', 'key', 'k2'))` |
| **Banyak tombol dinamis dari baris tabel** | `jsonb_agg(jsonb_build_array(jsonb_build_object('text', label_kolom, 'key', 'pfx_' \|\| id)))` |
| **Isi detail 1 level (teks)** | `jsonb_build_object('kunci_1', E'📋 <b>Judul</b>\nIsi detail...')` |
| **Isi detail dinamis dari baris tabel** | `jsonb_object_agg('pfx_' \|\| id, format(E'📌 <b>%s</b>\n%s', judul, isi))` |
| **Gabung beberapa tombol / detail** | Pakai operator **`\|\|`** |
| **Final `SELECT`** | Selalu cast ke `::text` (`buttons::text AS buttons`, `button_details::text AS button_details`) |

### Contoh Cepat Siap Pakai (Dasar)

**1. Statis / 1 Level (Paling Simpel):**
```sql
SELECT
    '6282362851796' AS user_hp,
    '📊 <b>Rekap Hari Ini</b>' AS pesan,

    -- [buttons] = tombol yang tampil di pesan pertama (ARRAY 2D: baris -> tombol)
    jsonb_build_array(
        jsonb_build_array(jsonb_build_object('text', '🔍 Lihat Detail', 'key', 'det_1')),
        jsonb_build_array(jsonb_build_object('text', '❓ Panduan', 'key', 'help'))
    )::text AS buttons,

    -- [button_details] = isi saat tombol diklik (OBJECT: "key" -> teks)
    jsonb_build_object(
        'det_1', E'📋 <b>Detail Data</b>\n1. Item A\n2. Item B',
        'help',  E'❓ <b>Panduan</b>\nKlik tombol di atas untuk lihat detail.'
    )::text AS button_details;
```

**2. Nested / 2 Level (Ada Tombol Lagi di Dalamnya):**
```sql
SELECT
    '6282362851796' AS user_hp,
    '📊 <b>Rekap Hari Ini</b>' AS pesan,

    -- [buttons] hanya berisi tombol Level 1
    jsonb_build_array(
        jsonb_build_array(jsonb_build_object('text', '🔍 Daftar Item', 'key', 'menu_list'))
    )::text AS buttons,

    -- [button_details] mendefinisikan layar Level 2 & Level 3
    jsonb_build_object(
        'menu_list', jsonb_build_object(
            'text', E'📋 <b>Pilih Item:</b>',
            'buttons', jsonb_build_array(
                jsonb_build_array(jsonb_build_object('text', '📦 Item A', 'key', 'item_a')),
                jsonb_build_array(jsonb_build_object('text', '⬅️ Kembali', 'key', '__back__'))
            )
        ),
        'item_a', jsonb_build_object(
            'text', E'📦 <b>Detail Item A</b>\nStok: 10 pcs',
            'buttons', jsonb_build_array(
                jsonb_build_array(jsonb_build_object('text', '⬅️ Kembali ke Daftar', 'key', 'menu_list')),
                jsonb_build_array(jsonb_build_object('text', '🏠 Rekap', 'key', '__back__'))
            )
        )
    )::text AS button_details;
```

**3. Dinamis dari Baris Tabel (`jsonb_agg` & `jsonb_object_agg`):**
```sql
SELECT
    '6282362851796' AS user_hp,
    format('📊 <b>Total Data: %s</b>', COUNT(*)) AS pesan,

    -- 1 tombol otomatis terbuat untuk setiap baris tabel
    jsonb_agg(
        jsonb_build_array(
            jsonb_build_object('text', nama_cabang, 'key', 'cab_' || kode_cabang)
        )
    )::text AS buttons,

    -- 1 detail otomatis terbuat untuk setiap baris tabel
    jsonb_object_agg(
        'cab_' || kode_cabang,
        format(E'🏢 <b>%s</b>\nKota: %s', nama_cabang, kota)
    )::text AS button_details
FROM sch_erp_hr.mhs_cabang;
```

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
1. **Di Trigger PostgreSQL** (`AFTER INSERT OR UPDATE` pada `tabel_transaksi_header`), buat fungsi + trigger lengkap seperti berikut:
   ```sql
   -- 1. Buat fungsi trigger yang mengirim event pg_notify setiap ada perubahan data approval
   CREATE OR REPLACE FUNCTION fn_notify_rekap()
   RETURNS TRIGGER AS $$
   BEGIN
       -- Kirim approver_id ke channel 'notifikasi_rekap' agar Watcher langsung melakukan query lookup terbaru
       PERFORM pg_notify(
           'notifikasi_rekap',
           json_build_object('approver_id', NEW.approver_id)::text
       );
       RETURN NEW;
   END;
   $$ LANGUAGE plpgsql;

   -- 2. Pasang trigger pada tabel header transaksi
   DROP TRIGGER IF EXISTS trg_notify_rekap ON tabel_transaksi_header;
   CREATE TRIGGER trg_notify_rekap
   AFTER INSERT OR UPDATE ON tabel_transaksi_header
   FOR EACH ROW
   EXECUTE FUNCTION fn_notify_rekap();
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

### Contoh Lengkap SQL Dinamis Nested Multi-Level (Ambil Data dari Tabel Lain) + Trigger PostgreSQL

Misalkan Anda memiliki 2 tabel yang saling berelasi:
- **Tabel Utama (`tabel_cabang`)**: berisi cabang baru (`kode_cabang`, `nama_cabang`, `kota`, `input_dt`).
- **Tabel Lain (`tabel_karyawan`)**: berisi daftar karyawan di cabang tersebut (`kode_cabang`, `nama_karyawan`, `jabatan`).

Alur interaktifnya:
- **Level 1 (Rekap Utama)**: Hanya 2 tombol — **`🔍 Lihat Daftar Cabang Baru (+N)`** & **`❓ Panduan`**.
- **Level 2 (Daftar Cabang)**: Diambil dinamis dari `tabel_cabang`, berisi daftar cabang + tombol per cabang (`🏢 C001 — Jakarta`).
- **Level 3 (Detail Cabang)**: Menampilkan info cabang + tombol **`👥 Lihat Karyawan Cabang`** + tombol kembali ke Level 2 / Level 1.
- **Level 4 (Daftar Karyawan — dari Tabel Lain)**: Diambil dinamis via `LEFT JOIN` / `STRING_AGG` ke `tabel_karyawan`!

#### A. Fungsi Trigger PostgreSQL (`AFTER INSERT` pada `tabel_cabang`)

```sql
-- 1. Buat fungsi trigger yang mengirim event pg_notify setiap ada cabang baru masuk
CREATE OR REPLACE FUNCTION fn_notify_cabang_baru()
RETURNS TRIGGER AS $$
BEGIN
    -- Kirim JSON berisi kode_cabang baru ke channel 'notifikasi_cabang_baru'
    PERFORM pg_notify(
        'notifikasi_cabang_baru',
        json_build_object('kode_cabang', NEW.kode_cabang)::text
    );
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- 2. Pasang trigger pada tabel_cabang
DROP TRIGGER IF EXISTS trg_notify_cabang_baru ON tabel_cabang;
CREATE TRIGGER trg_notify_cabang_baru
AFTER INSERT ON tabel_cabang
FOR EACH ROW
EXECUTE FUNCTION fn_notify_cabang_baru();
```

#### B. Query Lookup Watcher (`SELECT` Dinamis Nested ke Tabel Lain)

Masukkan query berikut di kolom **Query Lookup ke View** pada Real-Time Watcher (channel: `notifikasi_cabang_baru`, Template Pesan: `{{pesan}}`):

```sql
WITH cabang_hari_ini AS (
    -- [STEP 1] Ambil semua cabang yang baru masuk hari ini (atau yang baru di-INSERT oleh trigger)
    SELECT
        c.kode_cabang,
        c.nama_cabang,
        COALESCE(c.kota, '-') AS kota,
        TO_CHAR(COALESCE(c.input_dt, CURRENT_TIMESTAMP), 'DD Mon YYYY HH24:MI') AS waktu_input,
        (c.kode_cabang = :kode_cabang) AS is_latest
    FROM tabel_cabang c
    WHERE COALESCE(c.input_dt, CURRENT_TIMESTAMP)::date = CURRENT_DATE
       OR c.kode_cabang = :kode_cabang
    ORDER BY c.input_dt ASC NULLS LAST, c.kode_cabang ASC
),
karyawan_per_cabang AS (
    -- [STEP 2] SELECT ke TABEL LAIN (tabel_karyawan) untuk isi Level 4 (daftar karyawan per cabang)
    SELECT
        k.kode_cabang,
        COUNT(*) AS total_karyawan,
        STRING_AGG(
            format('• <b>%s</b> — %s', k.nama_karyawan, k.jabatan),
            E'\n'
            ORDER BY k.nama_karyawan
        ) AS daftar_karyawan
    FROM tabel_karyawan k
    WHERE k.kode_cabang IN (SELECT kode_cabang FROM cabang_hari_ini)
    GROUP BY k.kode_cabang
),
cabang_lengkap AS (
    -- [STEP 3] Gabungkan data cabang (Level 3) + data karyawan dari tabel lain (Level 4)
    SELECT
        ROW_NUMBER() OVER () AS no_urut,
        c.kode_cabang,
        c.nama_cabang,
        c.kota,
        c.waktu_input,
        c.is_latest,
        COALESCE(kp.total_karyawan, 0) AS total_karyawan,
        COALESCE(kp.daftar_karyawan, '<i>Belum ada data karyawan di cabang ini.</i>') AS daftar_karyawan
    FROM cabang_hari_ini c
    LEFT JOIN karyawan_per_cabang kp ON kp.kode_cabang = c.kode_cabang
),
summary AS (
    SELECT
        COUNT(*) AS total_cabang,
        MAX(CASE WHEN is_latest THEN format('• <code>%s</code> — <b>%s</b> (%s)', kode_cabang, nama_cabang, kota) END) AS cabang_terbaru,

        -- [LEVEL 1] Tombol awal di pesan rekap: hanya 2 tombol utama
        jsonb_build_array(
            jsonb_build_array(
                jsonb_build_object('text', format('🔍 Lihat Daftar Cabang Baru (+%s)', COUNT(*)), 'key', 'daftar_cabang')
            ),
            jsonb_build_array(
                jsonb_build_object('text', '❓ Panduan', 'key', 'help')
            )
        ) AS buttons,

        -- Gabungkan definisi layar Level 2, Level 3, dan Level 4 ke dalam button_details
        (
            -- [LEVEL 2] Layar daftar cabang (berisi tombol dinamis untuk tiap cabang)
            jsonb_build_object(
                'daftar_cabang',
                jsonb_build_object(
                    'text',
                    format(
                        E'📋 <b>DAFTAR CABANG BARU HARI INI (+%s)</b>\n━━━━━━━━━━━━━━━━━━━━\n%s\n\n👇 <i>Pilih cabang untuk melihat detail:</i>',
                        COUNT(*),
                        STRING_AGG(format('%s. <code>%s</code> — <b>%s</b> (%s)', no_urut, kode_cabang, nama_cabang, kota), E'\n')
                    ),
                    'buttons',
                    jsonb_agg(
                        jsonb_build_array(
                            jsonb_build_object('text', format('🏢 %s — %s', kode_cabang, nama_cabang), 'key', 'cab_' || kode_cabang)
                        )
                    ) || jsonb_build_array(
                        jsonb_build_array(jsonb_build_object('text', '⬅️ Kembali ke Rekap', 'key', '__back__'))
                    )
                ),
                'help',
                E'❓ <b>Panduan</b>\nKlik <b>🔍 Lihat Daftar Cabang Baru</b> untuk menelusuri cabang baru beserta daftar karyawannya.'
            )
            -- [LEVEL 3] Layar detail tiap cabang (punya tombol ke Level 4: Daftar Karyawan)
            || jsonb_object_agg(
                'cab_' || kode_cabang,
                jsonb_build_object(
                    'text',
                    format(
                        E'🏢 <b>DETAIL CABANG</b>\n━━━━━━━━━━━━━━━━━━━━\n📌 <b>Kode:</b> <code>%s</code>\n🏷 <b>Nama:</b> <b>%s</b>\n📍 <b>Kota:</b> %s\n🕒 <b>Waktu Input:</b> %s\n👥 <b>Total Karyawan:</b> %s orang',
                        kode_cabang, nama_cabang, kota, waktu_input, total_karyawan
                    ),
                    'buttons',
                    jsonb_build_array(
                        jsonb_build_array(jsonb_build_object('text', format('👥 Lihat Karyawan (%s)', total_karyawan), 'key', 'emp_' || kode_cabang)),
                        jsonb_build_array(jsonb_build_object('text', '⬅️ Kembali ke Daftar Cabang', 'key', 'daftar_cabang')),
                        jsonb_build_array(jsonb_build_object('text', '🏠 Kembali ke Rekap', 'key', '__back__'))
                    )
                )
            )
            -- [LEVEL 4] Layar daftar karyawan cabang (hasil SELECT dari tabel_karyawan)
            || jsonb_object_agg(
                'emp_' || kode_cabang,
                jsonb_build_object(
                    'text',
                    format(
                        E'👥 <b>KARYAWAN CABANG %s — %s</b>\n━━━━━━━━━━━━━━━━━━━━\n%s',
                        kode_cabang, nama_cabang, daftar_karyawan
                    ),
                    'buttons',
                    jsonb_build_array(
                        jsonb_build_array(jsonb_build_object('text', '⬅️ Kembali ke Detail Cabang', 'key', 'cab_' || kode_cabang)),
                        jsonb_build_array(jsonb_build_object('text', '🏠 Kembali ke Rekap', 'key', '__back__'))
                    )
                )
            )
        ) AS button_details
    FROM cabang_lengkap
)
-- [FINAL SELECT] Kirim ke user_hp / user_email / user_chat_id
SELECT
    '6282362851796' AS user_hp,
    format(
        E'🏢 <b>PENAMBAHAN CABANG BARU (+%s Hari Ini)</b>\n━━━━━━━━━━━━━━━━━━━━\n✨ <b>Cabang Baru Masuk:</b>\n%s\n\n👇 <i>Klik tombol di bawah untuk melihat daftar cabang baru:</i>',
        total_cabang,
        COALESCE(cabang_terbaru, '-')
    ) AS pesan,
    buttons::text AS buttons,
    button_details::text AS button_details
FROM summary
WHERE total_cabang > 0;
```

---

## 8. Detail Panjang Multi-Pesan (`messages`: 1 Item = 1 Bubble) + Nested Button

Jika hasil detail dari sebuah tombol sangat panjang (banyak dokumen / baris data), Anda bisa mengaturnya agar dikirim **1 item = 1 bubble pesan Telegram** menggunakan field **`messages`** (array JSON string) di dalam `button_details`.

### Aturan Perilaku
- Jika `messages` berisi **1 item** (≤ 3.900 karakter): bot mengedit pesan in-place (`editMessageText`).
- Jika `messages` berisi **> 1 item**: bot mengirim tiap elemen `messages` secara berurutan (1 elemen = 1 bubble terpisah, melewati rate limiter Telegram). Jika salah satu elemen sendiri > 3.900 karakter, otomatis di-chunk tanpa terpotong.
- **Tombol nested (`buttons`)** hanya dipasang pada **bubble terakhir**.
- Saat user menekan **`⬅️ Kembali`**, bubble-bubble detail sebelumnya tetap tersimpan di riwayat chat, dan bubble terakhir diedit menjadi menu tujuan.

### Contoh SQL Dinamis dengan `jsonb_agg` untuk `messages` + Nested Button

```sql
WITH detail_items AS (
    -- Setiap baris di sini akan menjadi 1 bubble pesan tersendiri di Telegram
    SELECT
        h.kode_doc,
        format(
            E'📄 <b>Dokumen: %s</b>\n━━━━━━━━━━━━━━━━━━━━\n👤 Pemohon: %s\n📅 Tanggal: %s\n📝 Keterangan: %s',
            h.kode_doc, h.pemohon, TO_CHAR(h.tanggal, 'DD Mon YYYY'), h.keterangan
        ) AS bubble_text
    FROM tabel_pengajuan_header h
    WHERE h.status = 'PENDING'
    ORDER BY h.tanggal ASC, h.kode_doc ASC
)
SELECT
    '6282362851796' AS user_hp,
    format('📊 <b>Rekap Pending: %s dokumen</b>', COUNT(*)) AS pesan,

    -- Tombol Level 1
    jsonb_build_array(
        jsonb_build_array(
            jsonb_build_object('text', format('🔍 Lihat Semua Detail (%s)', COUNT(*)), 'key', 'all_details')
        )
    )::text AS buttons,

    -- button_details memakai "messages" (1 baris = 1 pesan) + "buttons" nested di pesan terakhir
    jsonb_build_object(
        'all_details', jsonb_build_object(
            'messages', jsonb_agg(bubble_text),
            'buttons', jsonb_build_array(
                jsonb_build_array(jsonb_build_object('text', '❓ Panduan', 'key', 'help')),
                jsonb_build_array(jsonb_build_object('text', '⬅️ Kembali ke Rekap', 'key', '__back__'))
            )
        ),
        'help', E'❓ <b>Panduan</b>\nSetiap dokumen dikirim dalam 1 bubble agar rapi. Gunakan tombol pada pesan terakhir untuk navigasi.'
    )::text AS button_details
FROM detail_items;
```

---

## 9. Tombol Aksi SQL Dinamis (`action_sql`: `UPDATE` / `SELECT` Live saat Diklik)

Selain menampilkan detail statis/snapshot, tombol di `button_details` juga bisa **menjalankan query SQL dinamis saat diklik** (misal: **Approve**, **Reject**, atau **Refresh Data Terbaru**).

Query SQL disimpan aman di database internal Darkosync (`telegram_interactive_messages`) dan **tidak pernah dikirim ke Telegram/user**.

### Field Opsional pada Object `button_details`
| Field | Fungsi |
| :--- | :--- |
| `action_sql` | Query SQL yang dieksekusi (`UPDATE`/`INSERT`/`DELETE` atau `SELECT`/`WITH`/`RETURNING`) |
| `params` | Object parameter tambahan (misal `{"id": "123"}`) |
| `confirm_text` | Jika diisi, bot meminta konfirmasi (**✅ Ya, Lanjutkan** / **❌ Batal**) sebelum eksekusi |
| `success_text` | Pesan sukses (bisa pakai `{{rows_affected}}`) |
| `empty_text` | Pesan jika 0 baris berubah / 0 baris ditemukan |
| `allowed_chat_ids` | Daftar Chat ID yang diizinkan menekan tombol (dipisah koma) |
| `connection_id` | Opsional override koneksi DB (default otomatis memakai koneksi Watcher/Schedule/Command pengirim) |

**Parameter otomatis yang selalu tersedia:** `:chat_id`, `:user_email`, dan `:user_hp` dari user Telegram yang mengklik tombol.

### Contoh 1: Tombol `UPDATE` (dengan Konfirmasi) & Tombol `SELECT` Live

```json
{
  "approve_123": {
    "action_sql": "UPDATE sch_erp.pengajuan SET status = 'APPROVED', approved_by = :user_email, approved_at = NOW() WHERE id = :id AND status = 'PENDING'",
    "params": { "id": "123" },
    "confirm_text": "Yakin ingin menyetujui pengajuan #123?",
    "success_text": "✅ <b>Pengajuan #123 berhasil di-approve!</b> ({{rows_affected}} baris)",
    "empty_text": "ℹ️ Pengajuan #123 sudah diproses sebelumnya."
  },
  "refresh_data": {
    "action_sql": "SELECT format('📊 Total Pending: %s', COUNT(*)) AS pesan FROM sch_erp.pengajuan WHERE status = 'PENDING'"
  }
}
```

### Contoh 2: Ambil Detail dari **Tabel Lain** Secara Live Saat Tombol Diklik (Chained `buttons`)

Cocok jika data detailnya ada di **tabel lain** dan Anda ingin datanya selalu **real-time terbaru** saat tombol diklik (bukan snapshot lama):

```json
{
  "detail_karyawan_C001": {
    "action_sql": "SELECT format(E'👥 <b>Karyawan Cabang %s</b>\\n━━━━━━━━━━━━━━━━━━━━\\n%s', :kode_cabang, COALESCE(STRING_AGG(format('• <b>%s</b> — %s', nama_karyawan, jabatan), E'\\n' ORDER BY nama_karyawan), '<i>Belum ada data.</i>')) AS pesan FROM sch_erp_hr.mhs_karyawan WHERE kode_cabang = :kode_cabang",
    "params": { "kode_cabang": "C001" }
  }
}
```

*(Jika query `SELECT` di dalam `action_sql` ikut mengembalikan kolom `buttons` dan `button_details`, Darkosync otomatis mengaktifkan tombol lanjutan tersebut secara berantai.)*

### Contoh 3 (Live di Server `tgw-4938f2cc`): 3-Level Drill-Down `action_sql` (`DEMO-ERP` Cabang)

Contoh nyata yang sudah terpasang dan lolos test di watcher **`DEMO-ERP - Cabang Baru (Interaktif)`**:
1. **Pesan utama** menampilkan **total cabang saat ini** + cabang baru yang masuk (`:kode_cabang`).
2. Klik **`📋 Lihat Semua Daftar Cabang`** → menjalankan `action_sql` live untuk menampilkan daftar seluruh cabang + **tombol per satu-satu cabang**.
3. Klik **salah satu tombol cabang** → menjalankan `action_sql` live (`WHERE kode_cabang = :kd_cab`) untuk menampilkan detail lengkap cabang tersebut.

```sql
WITH semua_cabang AS (
    SELECT
        c.kode_cabang,
        c.nama_cabang,
        c.kode_perusahaan,
        COALESCE(NULLIF(TRIM(c.kota), ''), '-') AS kota,
        COALESCE(NULLIF(TRIM(c.propinsi), ''), '-') AS propinsi,
        COALESCE(NULLIF(TRIM(c.alamat), ''), '-') AS alamat,
        COALESCE(NULLIF(TRIM(c.telepon), ''), '-') AS telepon,
        COALESCE(NULLIF(TRIM(c.email1), ''), '-') AS email1,
        COALESCE(NULLIF(TRIM(c.input_by), ''), 'SYSTEM') AS input_by,
        COALESCE(TO_CHAR(c.input_dt, 'DD Mon YYYY HH24:MI'), '-') AS waktu_input,
        (c.kode_cabang = :kode_cabang) AS is_latest
    FROM sch_erp_hr.mhs_cabang c
    ORDER BY c.kode_cabang ASC
),
summary AS (
    SELECT
        COUNT(*) AS total_cabang,
        MAX(CASE WHEN is_latest THEN format('• <code>%s</code> — <b>%s</b> (%s)', kode_cabang, nama_cabang, kota) END) AS cabang_terbaru,
        jsonb_build_array(
            jsonb_build_array(
                jsonb_build_object(
                    'text', format('📋 Lihat Semua Daftar Cabang (%s)', COUNT(*)),
                    'key', 'semua_cabang'
                )
            ),
            jsonb_build_array(
                jsonb_build_object('text', '❓ Panduan', 'key', 'help')
            )
        ) AS buttons,
        jsonb_build_object(
            'semua_cabang',
            jsonb_build_object(
                'empty_text', 'ℹ️ Belum ada data cabang di database.',
                'action_sql', $SQL_LIST$
                    WITH list_cab AS (
                        SELECT
                            c.kode_cabang,
                            c.nama_cabang,
                            COALESCE(NULLIF(TRIM(c.kota), ''), '-') AS kota,
                            ROW_NUMBER() OVER (ORDER BY c.kode_cabang ASC) AS rn
                        FROM sch_erp_hr.mhs_cabang c
                    )
                    SELECT
                        format(
                            E'📋 <b>DAFTAR SEMUA CABANG (%s Total)</b>\n━━━━━━━━━━━━━━━━━━━━\n%s\n\n👇 <i>Pilih cabang di bawah untuk melihat detail live:</i>',
                            COUNT(*),
                            STRING_AGG(
                                format('%s. <code>%s</code> — <b>%s</b> (%s)', rn, kode_cabang, nama_cabang, kota),
                                E'\n' ORDER BY rn
                            )
                        ) AS pesan,
                        (
                            jsonb_agg(
                                jsonb_build_array(
                                    jsonb_build_object(
                                        'text', format('🏢 %s — %s', kode_cabang, nama_cabang),
                                        'key', 'cab_' || kode_cabang
                                    )
                                ) ORDER BY rn
                            )
                            || jsonb_build_array(
                                jsonb_build_array(jsonb_build_object('text', '⬅️ Kembali ke Rekap', 'key', '__back__'))
                            )
                        )::text AS buttons,
                        jsonb_object_agg(
                            'cab_' || kode_cabang,
                            jsonb_build_object(
                                'params', jsonb_build_object('kd_cab', kode_cabang),
                                'empty_text', 'ℹ️ Detail cabang tidak ditemukan.',
                                'action_sql', $SQL_DET$
                                    SELECT
                                        format(
                                            E'🏢 <b>DETAIL CABANG (LIVE)</b>\n━━━━━━━━━━━━━━━━━━━━\n📌 <b>Kode Cabang:</b> <code>%s</code>\n🏷 <b>Nama Cabang:</b> <b>%s</b>\n🏭 <b>Perusahaan:</b> <code>%s</code>\n📍 <b>Kota / Prov:</b> %s / %s\n🗺 <b>Alamat:</b> %s\n☎️ <b>Telepon:</b> %s\n📧 <b>Email:</b> %s\n👤 <b>Didaftarkan oleh:</b> %s\n🕒 <b>Waktu Input:</b> %s',
                                            c.kode_cabang,
                                            c.nama_cabang,
                                            COALESCE(c.kode_perusahaan, '-'),
                                            COALESCE(NULLIF(TRIM(c.kota), ''), '-'),
                                            COALESCE(NULLIF(TRIM(c.propinsi), ''), '-'),
                                            COALESCE(NULLIF(TRIM(c.alamat), ''), '-'),
                                            COALESCE(NULLIF(TRIM(c.telepon), ''), '-'),
                                            COALESCE(NULLIF(TRIM(c.email1), ''), '-'),
                                            COALESCE(NULLIF(TRIM(c.input_by), ''), 'SYSTEM'),
                                            COALESCE(TO_CHAR(c.input_dt, 'DD Mon YYYY HH24:MI'), '-')
                                        ) AS pesan
                                    FROM sch_erp_hr.mhs_cabang c
                                    WHERE c.kode_cabang = :kd_cab
                                $SQL_DET$
                            )
                        )::text AS button_details
                    FROM list_cab
                $SQL_LIST$
            ),
            'help',
            E'❓ <b>Panduan Notifikasi Cabang Baru</b>\nKlik <b>📋 Lihat Semua Daftar Cabang</b> untuk menarik daftar terbaru secara live, lalu klik tombol cabang untuk melihat detail lengkapnya.'
        ) AS button_details
    FROM semua_cabang
)
SELECT
    '6282362851796,62895603791267,6283847159919' AS user_hp,
    format(
        E'🏢 <b>PENAMBAHAN CABANG BARU</b>\n━━━━━━━━━━━━━━━━━━━━\n📊 <b>Total Cabang Saat Ini:</b> <b>%s Cabang</b>\n✨ <b>Cabang Baru Masuk:</b>\n%s\n\n👇 <i>Klik tombol di bawah untuk melihat seluruh daftar cabang:</i>',
        total_cabang,
        COALESCE(cabang_terbaru, '-')
    ) AS pesan,
    buttons::text AS buttons,
    button_details::text AS button_details
FROM summary
WHERE total_cabang > 0;
```
