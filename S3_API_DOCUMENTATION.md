# Dokumentasi S3 Gallery & Public Storage API (Spring Boot)

Dokumentasi ini mengacu langsung pada implementasi backend Spring Boot:
- Public API: `com.dbdiff.s3.controller.S3PublicApiController` (`/api/s3/v1`)
- Admin / Gallery API: `com.dbdiff.s3.controller.S3GalleryController` (`/api/s3`)
- Model: `S3Profile`, `S3ApiToken`

---

## 1. Autentikasi & Token (`S3PublicApiController`)

Seluruh endpoint di bawah `/api/s3/v1` memerlukan token aktif (`S3ApiToken`) yang dibuat melalui menu/endpoint `/api/s3/tokens`.

### Cara Mengirim Token
| Metode | Contoh | Berlaku di |
|---|---|---|
| Header `Authorization` | `Authorization: Bearer <TOKEN>` | Semua endpoint `/api/s3/v1/*` |
| Header `X-API-Key` | `X-API-Key: <TOKEN>` | Semua endpoint `/api/s3/v1/*` |
| Query `?token=` / `?api_key=` | `/api/s3/v1/photo?key=...&token=<TOKEN>` | Khusus `GET /api/s3/v1/photo` (cocok untuk `<img src>` / `Image.network`) |

### Hak Akses Token (`S3ApiToken`)
Setiap token terikat ke `profileId`, `bucket`, dan opsional `basePrefix` (folder root), serta 3 flag izin:
- `allowUpload` (`POST /upload`)
- `allowGet` (`GET /photo`, `POST /get`, `GET /list`)
- `allowDelete` (`POST /delete`, `DELETE /photo`)
- `isActive` (`true` = aktif, `false` = ditolak `401`)

> **Catatan `basePrefix`:** Jika token memiliki `basePrefix` (mis. `erp/prod/`), maka semua `folder` atau `key` yang dikirim client otomatis berada di bawah prefix tersebut. Karakter `..` pada `key` akan ditolak.

---

## 2. Public S3 API (`/api/s3/v1`)

### 2.1 Upload Foto Base64 (Single / Batch)
**`POST /api/s3/v1/upload`** *(Izin: `allowUpload`)*

Mendukung format **batch (`files`)** maupun **single shorthand** (`fileName` + `base64` langsung di root JSON). Nilai `base64` boleh berupa raw base64 maupun Data URI (`data:image/jpeg;base64,...`).

**Request Body (Batch):**
```json
{
  "folder": "invoices/2026-12",
  "overwrite": false,
  "files": [
    {
      "fileName": "foto1.jpg",
      "base64": "data:image/jpeg;base64,/9j/4AAQSkZJRg...",
      "folder": "optional-override",
      "contentType": "image/jpeg",
      "overwrite": true
    }
  ]
}
```

**Request Body (Single Shorthand):**
```json
{
  "folder": "invoices/2026-12",
  "fileName": "foto1.jpg",
  "base64": "/9j/4AAQSkZJRg...",
  "contentType": "image/jpeg",
  "overwrite": false
}
```

**Response `200 OK`:**
```json
{
  "success": true,
  "bucket": "my-bucket",
  "uploadedCount": 1,
  "uploaded": [
    {
      "key": "erp/prod/invoices/2026-12/foto1.jpg",
      "fileName": "foto1.jpg",
      "size": 45120,
      "contentType": "image/jpeg"
    }
  ],
  "errors": []
}
```

---

### 2.2 Ambil 1 Foto (JSON Base64 atau Raw Image Bytes)
**`GET /api/s3/v1/photo`** *(Izin: `allowGet`)*

**Query Parameters:**
| Parameter | Wajib | Default | Keterangan |
|---|---|---|---|
| `key` | Ya (jika `fileName` kosong) | - | Full object key di bucket (otomatis diprefix `basePrefix` jika belum diawali `basePrefix`) |
| `folder` | Tidak | `""` | Subfolder jika memakai `fileName` |
| `fileName` | Ya (jika `key` kosong) | - | Nama file |
| `raw` | Tidak | `false` | `true` = kembalikan binary image (`Content-Type` asli + `Cache-Control: private, max-age=3600`) |
| `format` | Tidak | `""` | Jika memakai `?token=` / `?api_key=` di query string, default-nya mengembalikan **raw bytes** kecuali `format=json` |

**Contoh Pemakaian Langsung di HTML / Flutter `Image.network`:**
```text
GET /api/s3/v1/photo?folder=invoices/2026-12&fileName=foto1.jpg&token=<TOKEN>
```

**Response `200 OK` (Mode JSON):**
```json
{
  "success": true,
  "key": "erp/prod/invoices/2026-12/foto1.jpg",
  "fileName": "foto1.jpg",
  "folder": "erp/prod/invoices/2026-12/",
  "contentType": "image/jpeg",
  "size": 45120,
  "lastModified": "2026-12-07T06:00:00Z",
  "base64": "/9j/4AAQSkZJRg...",
  "dataUri": "data:image/jpeg;base64,/9j/4AAQSkZJRg..."
}
```

---

### 2.3 Ambil 1 atau Banyak Foto Base64 via POST
**`POST /api/s3/v1/get`** *(Izin: `allowGet`)*

Mendukung 4 bentuk input:
1. `{ "key": "invoices/foto1.jpg" }`
2. `{ "folder": "invoices", "fileName": "foto1.jpg" }`
3. `{ "keys": ["invoices/foto1.jpg", "invoices/foto2.jpg"] }`
4. `{ "folder": "invoices", "files": [{ "fileName": "foto1.jpg" }, { "key": "other/foto2.jpg" }] }`

**Response `200 OK`:**
```json
{
  "success": true,
  "count": 2,
  "items": [
    {
      "key": "erp/prod/invoices/foto1.jpg",
      "fileName": "foto1.jpg",
      "folder": "erp/prod/invoices/",
      "contentType": "image/jpeg",
      "size": 45120,
      "lastModified": "2026-12-07T06:00:00Z",
      "base64": "...",
      "dataUri": "data:image/jpeg;base64,..."
    }
  ],
  "errors": []
}
```
> Jika hanya 1 item berhasil dan `errors` kosong, field item (`key`, `fileName`, `base64`, `dataUri`, dll.) juga ikut di-flatten ke root response.

---

### 2.4 List Daftar Foto / Object
**`GET /api/s3/v1/list`** *(Izin: `allowGet`)*

**Query Parameters:**
| Parameter | Wajib | Default | Keterangan |
|---|---|---|---|
| `folder` | Tidak | `""` | Subfolder di dalam `basePrefix` |
| `month` | Tidak | `""` | Filter bulan format `YYYY-MM` |
| `includeBase64` | Tidak | `false` | `true` = sertakan `base64` & `dataUri` per item |
| `maxKeys` | Tidak | `50` | Batas maksimal `30` jika `includeBase64=true`, atau `200` jika `false` |

**Response `200 OK`:**
```json
{
  "success": true,
  "bucket": "my-bucket",
  "folder": "erp/prod/invoices/",
  "count": 2,
  "items": [
    {
      "key": "erp/prod/invoices/foto1.jpg",
      "fileName": "foto1.jpg",
      "size": 45120,
      "lastModified": "2026-12-07T06:00:00Z"
    }
  ]
}
```

---

### 2.5 Hapus Foto (Single / Batch)
**`POST /api/s3/v1/delete`** *(Izin: `allowDelete`)*

Mendukung `{ "key": "..." }`, `{ "folder": "...", "fileName": "..." }`, `{ "keys": [...] }`, atau `{ "folder": "...", "files": [...] }`.

**Response `200 OK`:**
```json
{
  "success": true,
  "deletedKeys": ["erp/prod/invoices/foto1.jpg"]
}
```

**`DELETE /api/s3/v1/photo`** *(Izin: `allowDelete`)*

Alternatif single delete via query params:
```text
DELETE /api/s3/v1/photo?folder=invoices&fileName=foto1.jpg
```
atau
```text
DELETE /api/s3/v1/photo?key=invoices/foto1.jpg
```

---

## 3. Admin & Gallery Management API (`/api/s3`)

Digunakan oleh dashboard untuk mengelola kredensial S3, browsing bucket/gallery, upload multipart, download ZIP, dan manajemen token API.

### 3.1 S3 Profiles
| Method | Endpoint | Keterangan |
|---|---|---|
| `GET` | `/api/s3/profiles` | List semua profile S3 (`secretKey` dimask `********`) |
| `POST` | `/api/s3/profiles` | Buat profile baru (`name`, `accessKey`, `secretKey`, `region`, `endpointUrl`) |
| `PUT` | `/api/s3/profiles/{id}` | Update profile |
| `DELETE` | `/api/s3/profiles/{id}` | Hapus profile |
| `POST` | `/api/s3/profiles/test` | Tes koneksi profile S3 & list bucket (`bucketCount`, `buckets`) |

### 3.2 Buckets & Gallery Objects
| Method | Endpoint | Parameter / Body | Keterangan |
|---|---|---|---|
| `GET` | `/api/s3/buckets` | `?profileId=...` | List bucket dari profile |
| `GET` | `/api/s3/objects` | `?profileId=...&bucket=...&prefix=&month=&date=&includeSubfolders=false&continuationToken=&maxKeys=200` | List isi gallery dengan pagination & filter |
| `POST` | `/api/s3/objects/upload` | `multipart/form-data`: `profileId`, `bucket`, `prefix`, `overwrite`, `files` | Upload banyak file sekaligus |
| `POST` | `/api/s3/objects/delete` | `{ "profileId": "...", "bucket": "...", "keys": ["..."] }` | Hapus banyak object |
| `GET` | `/api/s3/objects/download` | `?profileId=...&bucket=...&key=...` | Download 1 file sebagai attachment |
| `POST` | `/api/s3/objects/download-zip` | `{ "profileId": "...", "bucket": "...", "keys": ["..."] }` | Stream download banyak file dalam `s3-gallery-photos.zip` |

### 3.3 S3 API Tokens
| Method | Endpoint | Parameter / Body | Keterangan |
|---|---|---|---|
| `GET` | `/api/s3/tokens` | - | List semua token API |
| `POST` | `/api/s3/tokens` | `{ "name", "profileId", "bucket", "basePrefix", "allowGet", "allowUpload", "allowDelete", "isActive" }` | Buat token baru |
| `PUT` | `/api/s3/tokens/{id}` | `?regenerate=true\|false` + body `S3ApiToken` | Update izin/status token atau regenerate secret token |
| `DELETE` | `/api/s3/tokens/{id}` | - | Hapus token |

---

## 4. Ringkasan Status Error

| HTTP Status | Contoh Response | Penyebab |
|---|---|---|
| `401 Unauthorized` | `{"success": false, "error": "Token API tidak valid atau tidak aktif."}` | Header/query token kosong, salah, atau `isActive = false` |
| `403 Forbidden` | `{"success": false, "error": "Token ini tidak memiliki izin untuk aksi: upload"}` | Flag izin (`allowUpload` / `allowGet` / `allowDelete`) bernilai `false` |
| `400 Bad Request` | `{"success": false, "error": "..."}` | Parameter wajib kurang, base64 invalid, key mengandung `..`, atau error S3/MinIO |
| `404 Not Found` | *(empty body)* | `profileId` atau `tokenId` tidak ditemukan saat `PUT` |

---

## 5. Contoh `curl` Cepat

```bash
# Upload 1 foto base64
curl -X POST "https://your-host/api/s3/v1/upload" \
  -H "Authorization: Bearer YOUR_S3_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "folder": "spk/2026-12",
    "fileName": "bukti-1.jpg",
    "base64": "data:image/jpeg;base64,/9j/4AAQSkZJRg..."
  }'

# List foto di folder
curl -H "X-API-Key: YOUR_S3_TOKEN" \
  "https://your-host/api/s3/v1/list?folder=spk/2026-12&maxKeys=20"

# Ambil foto sebagai raw image (misal untuk <img> / Flutter)
curl "https://your-host/api/s3/v1/photo?folder=spk/2026-12&fileName=bukti-1.jpg&token=YOUR_S3_TOKEN" \
  --output bukti-1.jpg

# Hapus foto
curl -X DELETE -H "Authorization: Bearer YOUR_S3_TOKEN" \
  "https://your-host/api/s3/v1/photo?folder=spk/2026-12&fileName=bukti-1.jpg"
```
