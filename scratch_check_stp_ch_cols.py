import subprocess

def run_ch(q):
    p = subprocess.run(["clickhouse-client", "--password", "click!EnergyData@202608", "--query", q], capture_output=True, text=True)
    return p.stdout.strip()

print("--- dw_erp.trm_harga_pokok_tran columns ---")
print(run_ch("DESCRIBE dw_erp.trm_harga_pokok_tran FORMAT TabSeparated;"))

print("\n--- dw_erp.stp_serial_dokumen_arsip columns ---")
print(run_ch("DESCRIBE dw_erp.stp_serial_dokumen_arsip FORMAT TabSeparated;"))
