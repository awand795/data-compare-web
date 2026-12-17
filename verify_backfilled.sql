SELECT 'trd_pelunasan_piutang P001', count(*) FROM dw_erp.trd_pelunasan_piutang FINAL WHERE is_deleted=0 AND kode_perusahaan='P001'
UNION ALL
SELECT 'trd_sales_order P001', count(*) FROM dw_erp.trd_sales_order FINAL WHERE is_deleted=0 AND kode_perusahaan='P001'
UNION ALL
SELECT 'trh_sales_order P001', count(*) FROM dw_erp.trh_sales_order FINAL WHERE is_deleted=0 AND kode_perusahaan='P001'
UNION ALL
SELECT 'trh_penjualan P003', count(*) FROM dw_erp.trh_penjualan FINAL WHERE is_deleted=0 AND kode_perusahaan='P003'
