# Laporan Pengecekan Relasi Tabel Header (TRH) dan Detail (TRD)

Laporan ini berisi daftar anomali di mana terdapat tabel detail (`trd`) yang tidak memiliki header (`trh`), atau sebaliknya, header yang tidak memiliki detail.

## trh_nd_penjualan & trd_nd_penjualan
**Join Key:** `no_tran`

### ✅ Detail Tanpa Header (Orphan TRD)
*Tidak ada data yatim. (Semua detail punya header)*

### ✅ Header Tanpa Detail (Empty TRH)
*Tidak ada header kosong. (Semua header punya minimal 1 detail)*

---

## trh_nk_penjualan & trd_nk_penjualan
**Join Key:** `no_tran`

### ✅ Detail Tanpa Header (Orphan TRD)
*Tidak ada data yatim. (Semua detail punya header)*

### ✅ Header Tanpa Detail (Empty TRH)
*Tidak ada header kosong. (Semua header punya minimal 1 detail)*

---

## trh_pelunasan_piutang & trd_pelunasan_piutang
**Join Key:** `no_tran`

### ⚠️ Detail Tanpa Header (Orphan TRD)
Ditemukan baris di `trd_pelunasan_piutang` namun nomor transaksinya tidak ada di `trh_pelunasan_piutang`:
| Kode Perusahaan | Nomor Transaksi | Jumlah Item |
|-----------------|-----------------|-------------|
| P003 | LTP10122000754 | 5 |
| P001 | LTP00322004254 | 5 |
| P003 | LTP10522000909 | 6 |
| P003 | LTP10122000719 | 1 |
| P001 | LTP00222001168 | 2 |
| P003 | LTP10122000745 | 4 |
| P001 | LTP00122001789 | 12 |
| P003 | LTP10222000750 | 2 |
| P003 | LTP10222000794 | 5 |
| P001 | LTP00222001190 | 9 |

*(Total: 254 detail tanpa header)*

### ✅ Header Tanpa Detail (Empty TRH)
*Tidak ada header kosong. (Semua header punya minimal 1 detail)*

---

## trh_pemindahan_barang & trd_pemindahan_barang
**Join Key:** `no_tran`

### ✅ Detail Tanpa Header (Orphan TRD)
*Tidak ada data yatim. (Semua detail punya header)*

### ⚠️ Header Tanpa Detail (Empty TRH)
Ditemukan baris di `trh_pemindahan_barang` namun tidak punya item sama sekali di `trd_pemindahan_barang`:
| Kode Perusahaan | Nomor Transaksi |
|-----------------|-----------------|
| P003 | MPG10125000575 |

*(Total: 1 header kosong)*

---

## trh_penjualan & trd_penjualan
**Join Key:** `no_ord_jl`

### ✅ Detail Tanpa Header (Orphan TRD)
*Tidak ada data yatim. (Semua detail punya header)*

### ⚠️ Header Tanpa Detail (Empty TRH)
Ditemukan baris di `trh_penjualan` namun tidak punya item sama sekali di `trd_penjualan`:
| Kode Perusahaan | Nomor Transaksi |
|-----------------|-----------------|
| P001 | 008.24.47983489 |
| P001 | 008.24.47983494 |
| P001 | 008.24.47983495 |
| P001 | 008.24.47983498 |
| P001 | 008.24.47983540 |
| P001 | 008.24.47983541 |
| P001 | 008.24.47983646 |
| P001 | 008.24.47983647 |
| P001 | 008.24.47983671 |
| P001 | 010.008-24.36706780 |

*(Total: 31 header kosong)*

---

## trh_penyelesaian_titipan & trd_penyelesaian_titipan
**Join Key:** `no_tran`

### ⚠️ Detail Tanpa Header (Orphan TRD)
Ditemukan baris di `trd_penyelesaian_titipan` namun nomor transaksinya tidak ada di `trh_penyelesaian_titipan`:
| Kode Perusahaan | Nomor Transaksi | Jumlah Item |
|-----------------|-----------------|-------------|
| P001 | PTP00122000039 | 13 |
| P003 | PTP10622000004 | 4 |
| P003 | PTP10122000025 | 3 |
| P003 | PTP10722000004 | 10 |
| P003 | PTP10422000015 | 2 |
| P001 | PTP00122000040 | 46 |
| P001 | PTP00122000041 | 1 |
| P003 | PTP10322000014 | 2 |
| P003 | PTP10522000015 | 26 |
| P003 | PTP10122000026 | 9 |

*(Total: 134 detail tanpa header)*

### ✅ Header Tanpa Detail (Empty TRH)
*Tidak ada header kosong. (Semua header punya minimal 1 detail)*

---

## trh_potong_retur_penjualan & trd_potong_retur_penjualan
**Join Key:** `no_tran`

### ⚠️ Detail Tanpa Header (Orphan TRD)
Ditemukan baris di `trd_potong_retur_penjualan` namun nomor transaksinya tidak ada di `trh_potong_retur_penjualan`:
| Kode Perusahaan | Nomor Transaksi | Jumlah Item |
|-----------------|-----------------|-------------|
| P003 | PRJ10522000029 | 1 |
| P003 | PRJ10122000024 | 1 |
| P003 | PRJ10122000023 | 1 |

*(Total: 3 detail tanpa header)*

### ✅ Header Tanpa Detail (Empty TRH)
*Tidak ada header kosong. (Semua header punya minimal 1 detail)*

---

## trh_retur_penjualan & trd_retur_penjualan
**Join Key:** `no_tran`

### ⚠️ Detail Tanpa Header (Orphan TRD)
Ditemukan baris di `trd_retur_penjualan` namun nomor transaksinya tidak ada di `trh_retur_penjualan`:
| Kode Perusahaan | Nomor Transaksi | Jumlah Item |
|-----------------|-----------------|-------------|
| P003 | NRBB10322000089 | 1 |
| P001 | NRBB00222000126 | 1 |

*(Total: 2 detail tanpa header)*

### ✅ Header Tanpa Detail (Empty TRH)
*Tidak ada header kosong. (Semua header punya minimal 1 detail)*

---

## trh_sales_order & trd_sales_order
**Join Key:** `no_order`

### ✅ Detail Tanpa Header (Orphan TRD)
*Tidak ada data yatim. (Semua detail punya header)*

### ⚠️ Header Tanpa Detail (Empty TRH)
Ditemukan baris di `trh_sales_order` namun tidak punya item sama sekali di `trd_sales_order`:
| Kode Perusahaan | Nomor Transaksi |
|-----------------|-----------------|
| P001 | SO00326000895 |

*(Total: 1 header kosong)*

---

## trh_spb & trd_spb
**Join Key:** `no_tran`

### ⚠️ Detail Tanpa Header (Orphan TRD)
Ditemukan baris di `trd_spb` namun nomor transaksinya tidak ada di `trh_spb`:
| Kode Perusahaan | Nomor Transaksi | Jumlah Item |
|-----------------|-----------------|-------------|
| P001 | SPKB00322001367 | 17 |
| P001 | SPKB00322001361 | 6 |
| P001 | SPKB00322000924 | 3 |
| P001 | SPKB00322001366 | 46 |
| P001 | SPKB00322001167 | 4 |
| P001 | SPKB00322001227 | 6 |
| P001 | SPKB00322000725 | 21 |
| P001 | SPKB00322001362 | 43 |
| P001 | SPKB00322001276 | 48 |
| P001 | SPKB00117000831 | 2 |

*(Total: 208 detail tanpa header)*

### ⚠️ Header Tanpa Detail (Empty TRH)
Ditemukan baris di `trh_spb` namun tidak punya item sama sekali di `trd_spb`:
| Kode Perusahaan | Nomor Transaksi |
|-----------------|-----------------|
| P001 | SPKB00123000546 |
| P001 | SPKB00123000811 |
| P001 | SPKB00123000838 |
| P001 | SPKB00126000247 |
| P001 | SPKB00126000261 |
| P001 | SPKB00126000451 |
| P001 | SPKB00126000732 |
| P001 | SPKB00126000864 |
| P001 | SPKB00223000103 |
| P001 | SPKB00223000152 |

*(Total: 728 header kosong)*

---

## trh_surat_jalan & trd_surat_jalan
**Join Key:** `no_tran`

### ⚠️ Detail Tanpa Header (Orphan TRD)
Ditemukan baris di `trd_surat_jalan` namun nomor transaksinya tidak ada di `trh_surat_jalan`:
| Kode Perusahaan | Nomor Transaksi | Jumlah Item |
|-----------------|-----------------|-------------|
| P001 | SJ00122003902 | 1 |
| P001 | SJ00122003968 | 2 |

*(Total: 3 detail tanpa header)*

### ⚠️ Header Tanpa Detail (Empty TRH)
Ditemukan baris di `trh_surat_jalan` namun tidak punya item sama sekali di `trd_surat_jalan`:
| Kode Perusahaan | Nomor Transaksi |
|-----------------|-----------------|
| P001 | SJ00123000108 |
| P001 | SJ00123000189 |
| P001 | SJ00123000468 |
| P001 | SJ00123000511 |
| P001 | SJ00123000641 |
| P001 | SJ00123000678 |
| P001 | SJ00123000774 |
| P001 | SJ00123000775 |
| P001 | SJ00123000776 |
| P001 | SJ00123001030 |

*(Total: 685 header kosong)*

---

