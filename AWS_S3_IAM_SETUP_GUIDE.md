# Panduan Setup Akun IAM Baru & Policy AWS S3 untuk Darkosync (Spring Boot)

Panduan lengkap langkah demi langkah melalui **AWS Management Console (Web UI)** menggunakan **Visual Policy Editor** (tanpa perlu menulis JSON manual) agar akun IAM baru dapat menjalankan seluruh fitur **S3 Gallery**, **Public S3 API (`/api/s3/v1/*`)**, dan **Upload S3** di Darkosync Spring Boot secara aman (*least privilege*).

---

## 1. Daftar Izin (IAM Permissions) yang Dibutuhkan Spring Boot

Berdasarkan implementasi aktual di `S3GalleryService.java`, Darkosync Spring Boot **hanya membutuhkan 6 izin (actions)** berikut:

| Kategori di Visual Editor | Nama Action (Permission) | Dipakai oleh Fitur Darkosync | Level Resource |
| :--- | :--- | :--- | :--- |
| **List** | `ListAllMyBuckets` | Test Profile & menampilkan daftar bucket di sidebar kiri S3 Gallery (`listBuckets`) | All (`*`) |
| **List** | `ListBucket` | Menampilkan daftar folder & daftar foto di dalam bucket (`listObjectsV2`) | Bucket (`arn:aws:s3:::nama-bucket`) |
| **Read** | `GetBucketLocation` | Auto-deteksi region bucket agar tidak terkena error `PermanentRedirect` (`getBucketLocation`) | Bucket (`arn:aws:s3:::nama-bucket`) |
| **Read** | `GetObject` | Preview foto (Presigned URL), cek duplikat nama file (`headObject`), download satuan, & download ZIP (`getObjectAsBytes`) | Object (`arn:aws:s3:::nama-bucket/*`) |
| **Write** | `PutObject` | Upload foto dari UI S3 Gallery, Public API `/api/s3/v1/upload`, dan API Builder (`putObject`) | Object (`arn:aws:s3:::nama-bucket/*`) |
| **Write** | `DeleteObject` | Hapus 1 foto, hapus banyak foto sekaligus, dan hapus isi folder (`deleteObjects`) | Object (`arn:aws:s3:::nama-bucket/*`) |

> **Catatan tentang Hapus Folder di S3:**
> Di Amazon S3, folder sebenarnya adalah *prefix* dari object key (misalnya `MASUK/foto1.jpg`). Menghapus semua file di dalam folder cukup menggunakan kombinasi `ListBucket` + `DeleteObject` — **tidak perlu izin tambahan**.
>
> **Opsional:** Jika bucket Anda mengaktifkan **S3 Versioning** dan ingin menghapus permanen versi file, centang juga `DeleteObjectVersion` di kategori **Write**.

---

## 2. Langkah 1 — Membuat IAM Policy dengan Visual Editor

1. Login ke **AWS Management Console**: https://console.aws.amazon.com/
2. Di kotak pencarian atas (**Search**), ketik **`IAM`**, lalu klik layanan **IAM**.
3. Di menu sebelah kiri (**Access management**), klik **Policies**.
4. Klik tombol biru **Create policy** di kanan atas.
5. Pastikan tab **Visual** yang aktif (bawaan AWS sudah di tab **Visual**).

### Pilih Service & Permissions (Visual Editor)

#### A. Opsi 1 — Akses Semua Bucket di Akun AWS (Paling Cepat & Praktis)
Cocok jika akun IAM ini dipakai untuk mengelola beberapa/semua bucket di Darkosync S3 Gallery.

1. Pada bagian **Select a service**, cari dan pilih **S3**.
2. Pada bagian **Actions allowed**, buka dropdown masing-masing kategori dan **centang tepat 6 izin berikut**:
   - Buka **List**:
     - [x] `ListAllMyBuckets`
     - [x] `ListBucket`
   - Buka **Read**:
     - [x] `GetBucketLocation`
     - [x] `GetObject`
   - Buka **Write**:
     - [x] `PutObject`
     - [x] `DeleteObject`
3. Gulir ke bawah ke bagian **Resources**:
   - Pilih radio button **All** *(All resources)*.
4. Klik tombol **Next** di kanan bawah.

---

#### B. Opsi 2 — Batasi Hanya ke Bucket Tertentu (Direkomendasikan untuk Production)
Cocok jika Anda ingin akun IAM ini **hanya boleh mengakses 1 atau beberapa bucket tertentu saja** (misalnya `erp-file-213353515801-ap-southeast-1-an`).

1. **Statement 1 (List semua bucket agar menu sidebar bisa mendeteksi bucket):**
   - Pada **Select a service**, pilih **S3**.
   - Pada **Actions allowed** -> buka **List** -> centang:
     - [x] `ListAllMyBuckets`
   - Pada bagian **Resources**: otomatis terpilih **All** (karena `ListAllMyBuckets` bersifat account-level).
2. Klik tombol **+ Add more permissions** di bagian bawah.
3. **Statement 2 (Akses baca/tulis/hapus khusus bucket pilihan):**
   - Pada **Select a service**, pilih **S3**.
   - Pada **Actions allowed**, centang 5 izin berikut:
     - Buka **List**:
       - [x] `ListBucket`
     - Buka **Read**:
       - [x] `GetBucketLocation`
       - [x] `GetObject`
     - Buka **Write**:
       - [x] `PutObject`
       - [x] `DeleteObject`
   - Gulir ke bawah ke bagian **Resources**, pilih **Specific**:
     - Pada baris **bucket** -> klik **Add ARNs**:
       - **Resource bucket name**: masukkan nama bucket Anda, contoh: `erp-file-213353515801-ap-southeast-1-an`
       - Klik **Add ARNs**. *(Ulangi jika ingin menambahkan lebih dari 1 bucket)*.
     - Pada baris **object** -> klik **Add ARNs**:
       - **Resource bucket name**: masukkan nama bucket yang sama, contoh: `erp-file-213353515801-ap-southeast-1-an`
       - **Resource object name**: centang **Any object name** (otomatis mengisi `*`).
       - Klik **Add ARNs**. *(Ulangi jika ingin menambahkan lebih dari 1 bucket)*.
4. Klik tombol **Next** di kanan bawah.

---

### Simpan Policy
1. Pada halaman **Review and create**:
   - **Policy name**: isi nama yang jelas, misalnya: `DarkosyncS3GalleryPolicy`
   - **Description** *(opsional)*: `Izin S3 Gallery (list, read, upload, delete) untuk Darkosync Spring Boot`
2. Periksa ringkasan permissions (pastikan S3 memiliki 6 izin di atas).
3. Klik tombol biru **Create policy**.

> **Referensi Cross-Check (Opsional):** Jika Anda mengklik tab **JSON** setelah menyusun di Visual Editor (Opsi 2), hasil otomatisnya akan terlihat seperti ini:
> ```json
> {
>   "Version": "2012-10-17",
>   "Statement": [
>     {
>       "Sid": "ListBuckets",
>       "Effect": "Allow",
>       "Action": "s3:ListAllMyBuckets",
>       "Resource": "*"
>     },
>     {
>       "Sid": "BucketAccess",
>       "Effect": "Allow",
>       "Action": [
>         "s3:ListBucket",
>         "s3:GetBucketLocation"
>       ],
>       "Resource": "arn:aws:s3:::NAMA-BUCKET-ANDA"
>     },
>     {
>       "Sid": "ObjectAccess",
>       "Effect": "Allow",
>       "Action": [
>         "s3:GetObject",
>         "s3:PutObject",
>         "s3:DeleteObject"
>       ],
>       "Resource": "arn:aws:s3:::NAMA-BUCKET-ANDA/*"
>     }
>   ]
> }
> ```

---

## 3. Langkah 2 — Membuat Akun IAM User Baru

1. Masih di layanan **IAM**, pada menu sebelah kiri klik **Users**.
2. Klik tombol biru **Create user** di kanan atas.
3. **Step 1 — Specify user details:**
   - **User name**: masukkan nama user, misalnya: `darkosync-s3-user`
   - **Provide user access to the AWS Management Console**: **biarkan TIDAK dicentang** *(user ini khusus untuk API/aplikasi Darkosync, bukan login web console)*.
   - Klik **Next**.
4. **Step 2 — Set permissions:**
   - Pada **Permissions options**, pilih **Attach policies directly**.
   - Di kotak pencarian **Permissions policies**, ketik nama policy yang baru dibuat: `DarkosyncS3GalleryPolicy`.
   - **Centang** policy `DarkosyncS3GalleryPolicy`.
   - Klik **Next**.
5. **Step 3 — Review and create:**
   - Pastikan nama user dan policy sudah sesuai.
   - Klik tombol biru **Create user**.

---

## 4. Langkah 3 — Membuat Access Key (Kredensial untuk Darkosync)

1. Di halaman **Users**, klik nama user yang baru dibuat (`darkosync-s3-user`).
2. Klik tab **Security credentials**.
3. Gulir ke bagian **Access keys**, lalu klik tombol **Create access key**.
4. **Step 1 — Access key best practices & alternatives:**
   - Pilih **Application running outside AWS** *(atau **Third-party service** jika server di luar AWS)*.
   - Centang kotak konfirmasi di bawah (*I understand the above recommendation and want to proceed to create an access key*).
   - Klik **Next**.
5. **Step 2 — Set description tag (opsional):**
   - Isi deskripsi, misalnya: `Darkosync S3 Gallery Prod`.
   - Klik **Create access key**.
6. **Step 3 — Retrieve access keys:**
   - **PENTING:** Salin dan simpan kedua nilai ini sekarang juga (karena `Secret access key` **hanya ditampilkan sekali**):
     - **Access key**: contoh `AKIA...`
     - **Secret access key**: klik **Show** lalu salin, atau klik **Download .csv file**.
   - Klik **Done**.

---

## 5. Langkah 4 — Memasang Kredensial di Darkosync Studio

1. Buka **Darkosync Studio** -> klik menu **S3 Gallery** di navbar atas.
2. Pada panel kiri **PROFILE AKUN**, klik tombol **`+`** untuk menambah profile baru (atau ikon pensil untuk mengganti kredensial profile lama).
3. Isi form profile:
   - **Nama Profile**: contoh `ERP Prod`
   - **Region**: pilih region bucket Anda, misalnya `ap-southeast-1` (Singapore)
   - **Access Key ID**: tempel *Access key* dari Langkah 3
   - **Secret Access Key**: tempel *Secret access key* dari Langkah 3
   - **Endpoint URL** *(kosongkan jika pakai AWS S3 resmi)*
4. Klik tombol **Test Koneksi / Test Profile**:
   - Jika berhasil, akan muncul jumlah bucket yang ditemukan.
5. Klik **Simpan**.
6. Verifikasi semua aksi di UI S3 Gallery:
   - Pilih bucket di sidebar kiri -> pastikan daftar folder & foto muncul.
   - Coba **Upload** 1 foto uji -> pastikan sukses & preview gambar tampil.
   - Coba **Download** foto tersebut -> pastikan file terunduh.
   - Coba **Hapus** foto uji tersebut -> pastikan terhapus bersih tanpa error `AccessDenied`.

---

## 6. Troubleshooting Error Umum

| Pesan Error | Penyebab | Solusi |
| :--- | :--- | :--- |
| `Access Denied (Status Code: 403)` saat membuka daftar bucket | Policy belum memiliki `s3:ListAllMyBuckets` dengan Resource `*` | Edit policy -> tambahkan `ListAllMyBuckets` pada Resource `All` |
| `Access Denied (Status Code: 403)` saat klik Hapus foto / folder | Policy belum memiliki `s3:DeleteObject` pada `arn:aws:s3:::nama-bucket/*` | Edit policy -> centang `DeleteObject` di kategori **Write** pada Resource `object` (`bucket/*`) |
| `Access Denied (Status Code: 403)` saat Upload foto | Policy belum memiliki `s3:PutObject` pada `arn:aws:s3:::nama-bucket/*` | Edit policy -> centang `PutObject` di kategori **Write** |
| `PermanentRedirect` / bucket berada di region lain | Region default di profile berbeda dan policy tidak punya `s3:GetBucketLocation` | Centang `GetBucketLocation` di kategori **Read** dan sesuaikan Region di Profile |
| `InvalidAccessKeyId` / `SignatureDoesNotMatch` | Ada spasi berlebih saat copy-paste Access Key atau Secret Key | Pastikan tidak ada spasi di awal/akhir saat menempel key, atau buat Access Key baru |
