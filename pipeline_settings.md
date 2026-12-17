# Pipeline Deployment Settings

Berikut adalah konfigurasi query, nama tabel (target di ClickHouse), dan primary key (untuk `ReplacingMergeTree`) dari masing-masing pipeline apabila Anda ingin melakukan *deploy* secara manual.

### 1. ms_area
- **Primary Key:** `kode_area`
- **Query:**
```sql
SELECT y.kode_perusahaan, x.kode_area, x.nama_area, x.kode_wilayah,
       x.input_by, x.input_dt, x.update_by, x.update_dt, x.kode_sales_default,
       x.tipe_area, x.keterangan_area, x.status_area, x.kode_pusat, x.kode_kategori_area,
       x.modify_dt
  FROM sch_erp_system.mhs_area x
       CROSS JOIN sch_erp_hr.mhs_perusahaan y;
```

### 2. ms_langganan_lead
- **Primary Key:** `id_tran`
- **Query:**
```sql
SELECT b.kode_perusahaan, a.id_tran, a.nama_lead, a.alamat_lead, a.kode_kecamatan, a.kode_cabang,
		 a.kode_divisi, a.kode_area, a.kode_input, a.nama_kontak, a.nama_panggilan, a.jenis_kelamin,
		 a.no_telp1, a.no_telp2, a.email1, a.email2, a.latitude, a.longitude, a.altitude,
		 a.status_proses, a.tgl_proses, a.ket_proses, a.input_by, a.input_dt, a.update_by, a.update_dt
  FROM sch_erp_system.mhs_langganan_lead a
  		 JOIN sch_erp_hr.mhs_cabang b ON a.kode_cabang = b.kode_cabang;
```

### 3. ms_merek_barang
- **Primary Key:** `kode_merek`
- **Query:**
```sql
SELECT y.kode_perusahaan, x.kode_merek, x.nama_merek, x.kode_kelompok,
	   x.nama_tagging, x.input_by, x.input_dt, x.update_by, x.update_dt
  FROM sch_erp_system.mhs_merek_barang x
	   CROSS JOIN sch_erp_hr.mhs_perusahaan y;
```

### 4. ms_sales
- **Primary Key:** `kode_perusahaan, kode_cabang, kode_sales`
- **Query:**
```sql
SELECT 
    y.kode_perusahaan, 
    y.kode_cabang, 
    x.nip_sales AS kode_sales, 
    y.nama_pegawai AS nama_sales,
    x.nip_supervisor, 
    z.nama_pegawai AS nama_supervisor, 
    x.aktif,
    x.input_by, 
    x.input_dt, 
    x.update_by, 
    x.update_dt
FROM 
    sch_erp_system.mhs_sales x
JOIN 
    sch_erp_hr.mhm_pegawai y ON y.nip = x.nip_sales
LEFT JOIN 
    sch_erp_hr.mhm_pegawai z ON z.nip = x.nip_supervisor;
```

### 5. ms_langganan
- **Primary Key:** `kode_perusahaan, kode_langganan`
- **Query:**
```sql
SELECT y.kode_perusahaan, x.kode_langganan, x.nama_langganan, x.alamat,
	   x.kode_pos, x.kode_kategori, x.kode_skala, x.contact_person, x.telepon, x.fax,
	   x.email1, x.email2, x.status_blokir, x.tgl_blokir, x.alasan_blokir, x.ket_blokir,
	   x.diblokir_oleh, x.nilai_plafon, x.npwp, x.alamat_npwp, x.top_nama, x.top_hari, x.alamat_gudang,
	   x.kode_jenis, x.top_fak, x.top_ar, x.keterangan, x.tgl_lahir, x.agama, x.hp,
	   x.nomor_ktp, x.tahun_berdiri, x.nama_ktp, x.alamat_ktp, x.kode_cabang, x.kode_relasi,
	   x.tipe_plafon, x.id_langganan, x.id_member, x.latitude, x.longitude, x.altitude,
	   x.luas_tempat, x.nilai_plafon_asuransi, x.hp2, x.kode_kelurahan, x.nama_jaminan,
	   x.nilai_jaminan, x.status_plafon_jual, x.list_plafon_jual, x.status_top_jual,
	   x.list_top_jual, x.kode_ekspedisi, x.nama_lain, x.kode_kelurahan_lgn,
	   x.npwp16, x.status_usaha, x.status_aktif, x.non_aktif_tgl,
	   x.non_aktif_alasan, x.non_aktif_ket, x.latitude_kirim, x.longitude_kirim,
	   x.altitude_kirim, x.input_by, x.input_dt, x.update_by, x.update_dt
  FROM sch_erp_system.mhs_langganan x
       JOIN sch_erp_hr.mhs_cabang y ON x.kode_cabang = y.kode_cabang;
```

### 6. ms_cabang
- **Primary Key:** `kode_perusahaan, kode_cabang`
- **Query:**
```sql
SELECT x.kode_perusahaan, x.kode_cabang, x.nama_cabang, x.alamat,                                                                        
       x.kota, x.propinsi, x.kode_pos, x.telepon, x.fax, x.email1, x.email2,                                                             
       x.input_by, x.input_dt, x.update_by, x.update_dt, x.kode_kelurahan, x.latitude,                                                   
       x.longitude, x.induk_cabang                                                                
  FROM sch_erp_hr.mhs_cabang x; 
```

### 7. trm_target_jual_salesman
- **Primary Key:** `kode_perusahaan, jenis_target, kode_cabang, periode_tahun, periode_bulan, kode_sales, kode_divisi`
- **Query:**
```sql
SELECT v.kode_perusahaan,
    CASE l.kode_lookup
        WHEN 'TARGET-OMSET' THEN 'TG-OMSET'
        WHEN 'TARGET-AR-COLLECTION' THEN 'TG-AR-COL'
        WHEN 'TARGET-OUTLET-ACTIVE' THEN 'TG-OT-ACTIVE'
        WHEN 'TARGET-OUTLET-EXISTING' THEN 'TG-OT-EXISTING'
        WHEN 'TARGET-OUTLET-REGISTER' THEN 'TG-OT-REGISTER'
        WHEN 'TARGET-OUTLET-PROSPEK' THEN 'TG-OT-PROSPEK'
    END AS jenis_target,
    t.kode_cabang, t.periode_tahun, t.periode_bulan,
    t.no_tran_target,
    (CAST(u.data_level_target AS json) ->> 0) AS kode_sales,
    (CAST(u.data_level_target AS json) ->> 1) AS kode_divisi,
    CASE WHEN l.kode_lookup IN ('TARGET-OMSET', 'TARGET-AR-COLLECTION') THEN u.target_nominal ELSE u.target_qty END AS nilai_target,
    t.input_by, t.input_dt, t.update_by, t.update_dt
FROM sch_erp_system.mhd_lookup l
JOIN sch_erp_inventory.trm_target_jual t ON l.nilai1 = t.kode_group_target
JOIN sch_erp_inventory.trd_pengajuan_target_jual u ON t.no_tran_target = u.no_tran
JOIN sch_erp_hr.mhs_cabang v ON t.kode_cabang = v.kode_cabang
WHERE l.kode_group_lookup = 'INV-PARAMETER'
AND l.kode_lookup IN ( 'TARGET-OMSET', 'TARGET-AR-COLLECTION', 'TARGET-OUTLET-ACTIVE', 'TARGET-OUTLET-EXISTING', 'TARGET-OUTLET-REGISTER', 'TARGET-OUTLET-PROSPEK' )
AND u.data_level_target IS NOT NULL;
```

### 8. ms_barang
- **Primary Key:** `kode_perusahaan, kode_barang`
- **Query:**
```sql
SELECT y.kode_perusahaan, x.kode_barang, x.nama_barang,
	   x.nama_lain, x.model, x.warna, x.kode_satuan, x.kode_merek, x.kode_jenis,
	   x.kode_group, x.kode_kategori, x.status_barang, x.hrg_jual, x.hrg_beli, x.kode_mata_uang,
	   x.standar_dus, x.berat, x.dus_panjang, x.dus_lebar, x.dus_tinggi, x.volume_satuan,
	   x.volume_qty, x.kode_barcode, x.keterangan, x.deskripsi, x.kode_hs, x.kode_klasifikasi,
	   x.kode_golongan, x.kode_bentuk_barang, x.kode_oem,
	   x.input_by, x.input_dt, x.update_by, x.update_dt, x.attribute1, x.attribute2, x.attribute3,
	   CURRENT_TIMESTAMP AT TIME ZONE 'Asia/Jakarta' AS transfer_dt
  FROM sch_erp_system.mhs_barang x
	   CROSS JOIN sch_erp_hr.mhs_perusahaan y;
```

### 9. ms_channel_langganan
- **Primary Key:** `kode_perusahaan, kode_channel`
- **Query:**
```sql
SELECT y.kode_perusahaan, x.kode_channel, x.nama_channel, x.kode_divisi,
   x.input_by, x.input_dt, x.update_by, x.update_dt
  FROM sch_erp_system.mhs_channel_langganan x
  CROSS JOIN sch_erp_hr.mhs_perusahaan y;
```

### 10. ms_sales_divisi_area
- **Primary Key:** `kode_perusahaan, kode_sales, kode_divisi, kode_area`
- **Query:**
```sql
SELECT y.kode_perusahaan, x.kode_sales, x.kode_divisi, x.kode_area,
	    x.input_by, x.input_dt, x.update_by, x.update_dt
  FROM sch_erp_system.mhs_sales_divisi_area x
		 CROSS JOIN sch_erp_hr.mhs_perusahaan y;
```

### 11. tr_penjualan
- **Primary Key:** `kode_perusahaan, kode_cabang, no_fak_jl, kode_barang`
- **Query:**
```sql
SELECT c.kode_perusahaan, h.kode_cabang, h.no_fak_jl, h.tgl_fak_jl, h.no_ord_jl, h.tgl_ord_jl, h.no_tmp_jl, h.top, h.hari_jth_tempo, h.tgl_jth_tempo, h.nip_sales AS kode_sales, h.kode_divisi, h.kode_langganan, h.jenis_ppn, h.persen_ppn, h.no_seri_pajak, h.kode_alamat_kirim, h.tgl_acc AS tgl_approve, h.kode_klasifikasi, d.kode_barang, d.kode_status_jual, d.qty_jual, d.hrg_jual, d.disc_item_p1, d.disc_item_p2, d.disc_item_p3, d.disc_item_p4, d.disc_item_p5, d.disc_item_nom, d.jenis_disc, d.total_harga, d.total_disc, d.total_dpp, d.total_ppn, d.total_netto, d.acuan_nilai_hpp AS hrg_pokok, d.input_by, d.input_dt, d.update_by, d.update_dt
FROM sch_erp_inventory.trh_penjualan h
JOIN sch_erp_inventory.trd_penjualan d ON h.no_fak_jl = d.no_fak_jl
JOIN sch_erp_hr.mhs_cabang c ON h.kode_cabang = c.kode_cabang
WHERE h.no_fak_jl != '';
```

### 12. ms_sales_cabang
- **Primary Key:** `kode_perusahaan, kode_sales, kode_cabang`
- **Query:**
```sql
SELECT y.kode_perusahaan, x.kode_sales AS kode_sales, x.kode_cabang, x.input_by, x.input_dt, 
		 x.update_by, x.update_dt
  FROM sch_erp_system.mhs_sales_cabang x
  		 CROSS JOIN sch_erp_hr.mhs_perusahaan y;
```

### 13. trm_check_in_out_salesman
- **Primary Key:** `kode_perusahaan, seq, imei`
- **Query:**
```sql
SELECT b.kode_perusahaan, a.seq, a.imei, a.kode_sales, a.status_check, a.waktu_check, a.latitude, a.longitude, a.altitude,
		 a.accuracy, a.no_ref_kunjungan, a.keterangan, a.langganan_terdaftar, a.kode_langganan,
		 a.alamat_langganan, a.latitude_langganan, a.longitude_langganan, a.kode_ref_langganan,
		 a.nama_langganan_baru, a.alamat_langganan_baru, a.kode_kab_kota, a.alasan_order_kosong,
		 a.tipe_langganan, a.no_rencana_kerja, a.input_by, a.input_dt, a.update_by, a.update_dt
  FROM sch_erp_system.trm_check_in_out_salesman a
		 CROSS JOIN sch_erp_hr.mhs_perusahaan b;
```

### 14. ms_divisi_marketing
- **Primary Key:** `kode_perusahaan, kode_divisi`
- **Query:**
```sql
SELECT y.kode_perusahaan, x.kode_divisi, x.nama_divisi, x.keterangan_divisi,
	    x.input_by, x.input_dt, x.update_by, x.update_dt
  FROM sch_erp_system.mhs_divisi_marketing x
		 CROSS JOIN sch_erp_hr.mhs_perusahaan y;
```
