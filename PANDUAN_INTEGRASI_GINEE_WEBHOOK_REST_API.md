# Panduan Integrasi Ginee Webhook & REST API ke ERP Internal

Dokumen ini menjelaskan spesifikasi teknis aliran data (*data pipeline*), format payload JSON Webhook, pemanggilan REST API Ginee untuk pengambilan detail pesanan lengkap, serta pemetaannya untuk penerbitan **Nomor Faktur Penjualan** di sistem ERP internal.

---

## 1. Arsitektur Aliran Data (Architecture Pipeline)

Ginee Open Platform menerapkan standar industri e-commerce: **Webhook sebagai Pemicu (*Trigger*) $\rightarrow$ REST API sebagai Pengambil Data Lengkap (*Data Fetcher*)**.

```mermaid
sequenceDiagram
    autonumber
    actor Buyer as Pembeli Marketplace
    participant GineeWH as Ginee Webhook Engine
    participant DarkoSync as DarkoSync Inbound (Port 5173)
    participant StagingDB as ClickHouse (dw_erp.ginee_test)
    participant Worker as Auto-Fetcher Worker
    participant GineeAPI as Ginee Open REST API
    participant ERP as ERP Internal (Faktur Engine)

    Buyer->>GineeWH: Pesanan Lunas & Siap Kirim (READY_TO_SHIP)
    GineeWH->>DarkoSync: 1. POST Webhook (Kirim orderId & orderSn)
    DarkoSync->>StagingDB: 2. Ingest Payload Mentah ke Kolom detail_data
    Worker->>StagingDB: 3. Deteksi Trigger Order Baru Masuk
    Worker->>GineeAPI: 4. POST /openapi/order/v1/batch-get (Bawa orderId)
    GineeAPI-->>Worker: 5. Return Full Order JSON (SKU, Qty, Harga, Resi, Alamat)
    Worker->>StagingDB: 6. Simpan Detail Lengkap ke Database
    ERP->>StagingDB: 7. Ambil Data Order Lengkap
    ERP->>ERP: 8. Terbitkan Nomor Faktur Penjualan (trh_penjualan & trd_penjualan)
```

---

## 2. Spesifikasi Webhook Ginee (Trigger Inbound)

### A. Konfigurasi Endpoint Callback
* **URL Callback:** `http://94.237.69.119:5173/api/v1/webhooks/catch/ginee-order-push`
* **Metode HTTP:** `POST`
* **Content-Type:** `application/json`
* **Status Target Tabel:** `dw_erp.ginee_test` (ClickHouse)

### B. Format JSON Payload dari Webhook Ginee
Saat pesanan berubah status menjadi **Siap Dikirim (*Ready to Ship*)**, Ginee mengirimkan notifikasi event berikut:

```json
{
  "id": "GENIE654311C44CEABD00018A98BC",
  "entity": "order",
  "action": "UPDATE_STATUS",
  "topic": "order_updated",
  "createAt": "2026-09-09T03:04:36.565154Z",
  "payload": {
    "orderId": "SO6125178AF4428A0001DABC8F",
    "orderSn": "240909ABC998877",
    "channel": "SHOPEE",
    "shopId": "SHOP_ID_1001",
    "orderStatus": "READY_TO_SHIP",
    "updatedAt": "2026-09-09T03:04:35Z"
  }
}
```

#### Penjelasan Elemen Webhook:
| Field | Tipe | Deskripsi |
| :--- | :--- | :--- |
| `id` | String | ID unik pengiriman webhook dari Ginee (idempotency key). |
| `entity` | String | Modul sistem (`order`). |
| `action` | String | Aksi event (`CREATE` untuk order baru, `UPDATE_STATUS` untuk perubahan status). |
| `payload.orderId` | String | **ID kunci pesanan di Ginee** (digunakan untuk memanggil REST API). |
| `payload.orderSn` | String | Nomor referensi pesanan marketplace (Shopee, Tokopedia, TikTok, dll.). |
| `payload.orderStatus` | String | Status transaksi, bernilai **`READY_TO_SHIP`**. |

> **Catatan Penting:** Webhook sengaja dibuat ringan (*lightweight*) untuk efisiensi jaringan. Untuk mendapatkan detail rincian produk (SKU, kuantiti, harga satuan, dan alamat), sistem kita menembak REST API Ginee menggunakan `orderId` tersebut.

---

## 3. REST API Ginee: Mengambil Detail Pesanan Lengkap

### A. Spesifikasi Endpoint
* **Host URL:** `https://api.ginee.com`
* **Endpoint:** `POST /openapi/order/v1/batch-get`
* **Format Request Body:** `application/json`

### B. Header Wajib
Setiap request ke Ginee Open API memerlukan header autentikasi resmi:
```http
Content-Type: application/json
X-Advai-Country: ID
Authorization: {AccessKey}:{Signature}
```

> **Rumus Signature (HMAC-SHA256):**
> $$\text{Signature} = \text{HMAC-SHA256}(\text{Key} = \text{SecretKey}, \text{Message} = \text{"POST\$/openapi/order/v1/batch-get\$"})$$
> Hasil di-encode menjadi string Hexadecimal lowercase.

### C. Body Request
Kirimkan satu atau beberapa `orderId` yang diperoleh dari Webhook:
```json
{
  "orderIds": [
    "SO6125178AF4428A0001DABC8F"
  ]
}
```

---

## 4. Format JSON Lengkap Response Ginee (Data Sumber Faktur)

Berikut adalah struktur JSON lengkap yang dikembalikan oleh Ginee:

```json
{
  "code": "0",
  "message": "SUCCESS",
  "data": [
    {
      "orderId": "SO6125178AF4428A0001DABC8F",
      "orderSn": "240909ABC998877",
      "channel": "SHOPEE",
      "shopId": "SHOP_ID_1001",
      "shopName": "Toko Resmi Official ID",
      "orderStatus": "READY_TO_SHIP",
      "orderType": "NORMAL",
      "country": "ID",
      "currency": "IDR",
      "totalAmount": 275000.00,
      "paymentMethod": "ShopeePay",
      "paidTime": "2026-09-09T02:45:00.000Z",
      "customerInfo": {
        "buyerName": "Budi Santoso",
        "phone": "081234567890",
        "email": "budisantoso@example.com"
      },
      "shippingAddress": {
        "recipientName": "Budi Santoso",
        "phone": "081234567890",
        "province": "DKI Jakarta",
        "city": "Jakarta Selatan",
        "district": "Tebet",
        "postalCode": "12810",
        "fullAddress": "Jl. Tebet Barat Dalam No. 12 RT 05 / RW 02"
      },
      "logisticsInfo": {
        "logisticProvider": "J&T Express",
        "shippingType": "REGULER",
        "trackingNumber": "JP0987654321"
      },
      "orderItems": [
        {
          "orderItemId": "ITEM_001",
          "msku": "BRG-ELK-001",
          "productName": "Power Bank Fast Charging 20000mAh",
          "variation": "Hitam",
          "quantity": 1,
          "price": 200000.00,
          "discountAmount": 0.00,
          "totalPrice": 200000.00
        },
        {
          "orderItemId": "ITEM_002",
          "msku": "KBL-TYPC-002",
          "productName": "Kabel Data Type-C Braided 1M",
          "variation": "Hitam",
          "quantity": 1,
          "price": 75000.00,
          "discountAmount": 0.00,
          "totalPrice": 75000.00
        }
      ]
    }
  ]
}
```

---

## 5. Pemetaan (Mapping) Data ke Faktur ERP

Data JSON di atas dipetakan langsung ke tabel transaksi ERP kantor Anda:

### A. Header Faktur Penjualan (`trh_penjualan`)
| Kolom di ERP | Sumber Field JSON Ginee | Fungsi & Keterangan |
| :--- | :--- | :--- |
| `no_referensi` | `orderSn` | Nomor unik pesanan dari Shopee/Tokopedia (**Cegah Faktur Ganda**) |
| `tgl_faktur` | `paidTime` | Tanggal pembayaran pesanan |
| `kode_customer` / `channel` | `channel` / `shopName` | Identifikasi akun marketplace di ERP |
| `nama_penerima` | `shippingAddress.recipientName` | Nama pembeli / penerima paket |
| `alamat_kirim` | `shippingAddress.fullAddress` | Alamat fisik pengiriman |
| `kurir` | `logisticsInfo.logisticProvider` | Ekspedisi (J&T, SiCepat, Shopee Express, dll.) |
| `no_resi` | `logisticsInfo.trackingNumber` | Nomor Resi Pengiriman (AWB) |
| `total_faktur` | `totalAmount` | Nilai total nominal penjualan |

### B. Detail Barang Faktur (`trd_penjualan`)
Looping elemen pada array `orderItems`:
| Kolom di ERP | Sumber Field JSON Ginee | Fungsi & Keterangan |
| :--- | :--- | :--- |
| `kode_barang` | `item.msku` | **Master SKU**, wajib cocok dengan Master Barang di ERP |
| `nama_barang` | `item.productName` | Nama barang |
| `varian` | `item.variation` | Varian barang (warna, ukuran) |
| `qty_penjualan` | `item.quantity` | Jumlah unit yang dipotong dari stok ERP |
| `harga_satuan` | `item.price` | Harga satuan barang |
| `subtotal` | `item.totalPrice` | Total per baris item barang |

---

## 6. Penyimpanan & Pengolahan Data di ClickHouse

### DDL Tabel Staging (`dw_erp.ginee_test`)
Tabel staging telah dibuat di ClickHouse mengikuti standar 5 kolom:
```sql
CREATE TABLE dw_erp.ginee_test (
    seq UInt64,
    kode_data String,
    detail_data String,
    input_by String,
    input_dt DateTime DEFAULT now()
) ENGINE = ReplacingMergeTree()
ORDER BY (seq, kode_data);
```

### Query Contoh untuk Parsing JSON di ClickHouse
Untuk membaca data tabular dari kolom `detail_data`:
```sql
SELECT 
    seq,
    input_dt,
    JSONExtractString(detail_data, 'orderSn') AS no_pesanan,
    JSONExtractString(detail_data, 'channel') AS marketplace,
    JSONExtractString(detail_data, 'orderStatus') AS status_pesanan,
    JSONExtractFloat(detail_data, 'totalAmount') AS total_nilai,
    JSONExtractString(detail_data, 'customerInfo', 'buyerName') AS pembeli,
    JSONExtractString(detail_data, 'logisticsInfo', 'trackingNumber') AS no_resi,
    JSONExtractString(detail_data, 'logisticsInfo', 'logisticProvider') AS kurir
FROM dw_erp.ginee_test
WHERE JSONExtractString(detail_data, 'orderStatus') = 'READY_TO_SHIP'
ORDER BY seq DESC;
```

---

## 7. Contoh Kode Python Auto-Fetcher (Worker Otomatis)

Script ini dapat dijalankan sebagai background worker untuk mendengarkan webhook `orderId`, otomatis memanggil API `batch-get`, dan menyimpan data lengkapnya:

```python
import hmac
import hashlib
import json
import requests

GINEE_ACCESS_KEY = "YOUR_ACCESS_KEY"
GINEE_SECRET_KEY = "YOUR_SECRET_KEY"
GINEE_HOST = "https://api.ginee.com"

def get_ginee_signature(http_method: str, uri: str, secret_key: str) -> str:
    """Menghasilkan signature HMAC-SHA256 sesuai standar Ginee."""
    message = f"{http_method.upper()}${uri}$"
    return hmac.new(
        secret_key.encode('utf-8'),
        message.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()

def fetch_order_details(order_ids: list):
    """Memanggil API Ginee batch-get untuk mengambil detail produk lengkap."""
    uri = "/openapi/order/v1/batch-get"
    url = f"{GINEE_HOST}{uri}"
    
    signature = get_ginee_signature("POST", uri, GINEE_SECRET_KEY)
    headers = {
        "Content-Type": "application/json",
        "X-Advai-Country": "ID",
        "Authorization": f"{GINEE_ACCESS_KEY}:{signature}"
    }
    payload = {"orderIds": order_ids}
    
    response = requests.post(url, headers=headers, json=payload, timeout=10)
    response.raise_for_status()
    return response.json()

# Contoh Penggunaan saat webhook orderId diterima:
if __name__ == "__main__":
    order_id_from_webhook = "SO6125178AF4428A0001DABC8F"
    order_data = fetch_order_details([order_id_from_webhook])
    print("Data Order Lengkap untuk ERP:\n", json.dumps(order_data, indent=2))
```

---

## 8. Ringkasan Kebutuhan untuk Tim Kantor

1. **Akses Kredensial Ginee:**
   * Minta ke staf/admin Ginee kantor Anda: **`Access Key`** dan **`Secret Key`** aplikasi Open API.
2. **Pendaftaran Webhook Callback:**
   * Daftarkan URL: `http://94.237.69.119:5173/api/v1/webhooks/catch/ginee-order-push` untuk event `Order Push` / `order.status_updated`.
3. **Penerbitan Faktur di ERP:**
   * Gunakan `orderSn` sebagai nomor referensi unik agar faktur tidak terbit ganda.
   * Gunakan `msku` untuk memotong stok dan mencatat item penjualan di ERP.
