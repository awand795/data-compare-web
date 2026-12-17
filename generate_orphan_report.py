import urllib.request
import urllib.parse
import json

CH_URL = 'http://localhost:8123/'
def run_ch_query(query):
    req = urllib.request.Request(
        CH_URL,
        data=query.encode('utf-8'),
        method="POST"
    )
    req.add_header("Authorization", "Basic ZGVmYXVsdDpjbGljayFFbmVyZ3lEYXRhQDIwMjYwOA==")
    with urllib.request.urlopen(req) as response:
        return response.read().decode('utf-8').strip()

# 1. Get all tables in dw_erp
tables_raw = run_ch_query("SHOW TABLES FROM dw_erp FORMAT TSV")
tables = [t for t in tables_raw.split('\n') if t]

trh_tables = set(t for t in tables if t.startswith('trh_'))
trd_tables = set(t for t in tables if t.startswith('trd_'))

pairs = []
for trh in trh_tables:
    suffix = trh[4:]
    trd = f"trd_{suffix}"
    if trd in trd_tables:
        pairs.append((trh, trd))

def get_columns(table):
    cols_raw = run_ch_query(f"SELECT name FROM system.columns WHERE database='dw_erp' AND table='{table}' FORMAT TSV")
    return set(c for c in cols_raw.split('\n') if c)

report = ["# Laporan Pengecekan Relasi Tabel Header (TRH) dan Detail (TRD)\n"]
report.append("Laporan ini berisi daftar anomali di mana terdapat tabel detail (`trd`) yang tidak memiliki header (`trh`), atau sebaliknya, header yang tidak memiliki detail.\n")

for trh, trd in sorted(pairs):
    h_cols = get_columns(trh)
    d_cols = get_columns(trd)
    
    # Find common keys
    common = h_cols.intersection(d_cols)
    # usually it's no_tran, no_ord_jl, no_fak_jl, no_spb
    possible_keys = [c for c in common if c.startswith('no_') and c not in ('no_proses_jl', 'no_tmp_jl')]
    
    if not possible_keys:
        report.append(f"## {trh} & {trd}\n* **Error:** Tidak menemukan kolom kunci relasi yang cocok (dimulai dengan `no_`).\n")
        continue
    
    # Prioritize certain keys
    if 'no_tran' in possible_keys:
        join_key = 'no_tran'
    elif 'no_ord_jl' in possible_keys:
        join_key = 'no_ord_jl'
    elif 'no_spb' in possible_keys:
        join_key = 'no_spb'
    elif 'no_packing_slip' in possible_keys:
        join_key = 'no_packing_slip'
    else:
        join_key = possible_keys[0]
        
    report.append(f"## {trh} & {trd}")
    report.append(f"**Join Key:** `{join_key}`\n")
    
    # Find orphans in TRD
    q_orphan = f"""
    SELECT kode_perusahaan, {join_key}, count() as jml 
    FROM dw_erp.{trd} FINAL 
    WHERE is_deleted=0 AND {join_key} NOT IN (
        SELECT {join_key} FROM dw_erp.{trh} FINAL WHERE is_deleted=0
    ) 
    GROUP BY kode_perusahaan, {join_key}
    LIMIT 10 FORMAT TSV
    """
    orphans = run_ch_query(q_orphan)
    
    if orphans:
        report.append("### ⚠️ Detail Tanpa Header (Orphan TRD)")
        report.append(f"Ditemukan baris di `{trd}` namun nomor transaksinya tidak ada di `{trh}`:")
        report.append("| Kode Perusahaan | Nomor Transaksi | Jumlah Item |")
        report.append("|-----------------|-----------------|-------------|")
        for line in orphans.split('\n'):
            if line:
                parts = line.split('\t')
                report.append(f"| {parts[0]} | {parts[1]} | {parts[2]} |")
        
        # Get count
        q_o_c = f"SELECT count() FROM dw_erp.{trd} FINAL WHERE is_deleted=0 AND {join_key} NOT IN (SELECT {join_key} FROM dw_erp.{trh} FINAL WHERE is_deleted=0) FORMAT TSV"
        c_o = run_ch_query(q_o_c)
        report.append(f"\n*(Total: {c_o} detail tanpa header)*\n")
    else:
        report.append("### ✅ Detail Tanpa Header (Orphan TRD)\n*Tidak ada data yatim. (Semua detail punya header)*\n")
        
    # Find empty headers
    q_empty = f"""
    SELECT kode_perusahaan, {join_key}
    FROM dw_erp.{trh} FINAL 
    WHERE is_deleted=0 AND {join_key} NOT IN (
        SELECT {join_key} FROM dw_erp.{trd} FINAL WHERE is_deleted=0
    )
    LIMIT 10 FORMAT TSV
    """
    empties = run_ch_query(q_empty)
    
    if empties:
        report.append("### ⚠️ Header Tanpa Detail (Empty TRH)")
        report.append(f"Ditemukan baris di `{trh}` namun tidak punya item sama sekali di `{trd}`:")
        report.append("| Kode Perusahaan | Nomor Transaksi |")
        report.append("|-----------------|-----------------|")
        for line in empties.split('\n'):
            if line:
                parts = line.split('\t')
                report.append(f"| {parts[0]} | {parts[1]} |")
                
        # Get count
        q_e_c = f"SELECT count() FROM dw_erp.{trh} FINAL WHERE is_deleted=0 AND {join_key} NOT IN (SELECT {join_key} FROM dw_erp.{trd} FINAL WHERE is_deleted=0) FORMAT TSV"
        c_e = run_ch_query(q_e_c)
        report.append(f"\n*(Total: {c_e} header kosong)*\n")
    else:
        report.append("### ✅ Header Tanpa Detail (Empty TRH)\n*Tidak ada header kosong. (Semua header punya minimal 1 detail)*\n")
        
    report.append("---\n")

print("\n".join(report))
