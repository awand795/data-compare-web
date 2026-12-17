import psycopg2
from clickhouse_driver import Client
import decimal
import datetime
pg_conn = psycopg2.connect('postgresql://dbadmin:SsiJakarta@127.0.0.1:38873/ssidarkoerp')
pg_cur = pg_conn.cursor()
ch_client = Client('127.0.0.1', user='default', password='click!EnergyData@202608', database='dw_erp', port=9000)
pg_cur.execute("WITH q_perusahaan AS ( SELECT nilai1 AS kode_perusahaan FROM sch_erp_system.mhd_lookup WHERE kode_group_lookup = 'ERP-PARAMETER' AND kode_lookup = 'COMPANY-ID' ) SELECT b.kode_perusahaan, a.id_tran, a.nama_lead, a.alamat_lead, a.kode_kecamatan, a.kode_cabang, a.kode_divisi, a.kode_area, a.kode_input, a.nama_kontak, a.nama_panggilan, a.jenis_kelamin, a.no_telp1, a.no_telp2, a.email1, a.email2, a.latitude, a.longitude, a.altitude, a.status_proses, a.tgl_proses, a.ket_proses, a.input_by, a.input_dt, a.update_by, a.update_dt FROM sch_erp_system.mhs_langganan_lead a CROSS JOIN q_perusahaan b WHERE a.id_tran='12617'")
pg_row = pg_cur.fetchone()
cols = [desc[0] for desc in pg_cur.description]
if pg_row:
    data_dict = dict(zip(cols, pg_row))
    print('Data to insert:', data_dict)
    placeholders = ', '.join([f'%({col})s' for col in cols])
    col_str = ', '.join(cols)
    query = f'INSERT INTO ms_langganan_lead ({col_str}) VALUES'
    ch_client.execute(query, [data_dict])
    print('Successfully inserted into ClickHouse!')
else:
    print('Row not found in source!')
pg_conn.close()
