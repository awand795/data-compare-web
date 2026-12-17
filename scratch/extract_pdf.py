import sys, os
sys.stdout.reconfigure(encoding='utf-8')

pdf_path = r"c:\Users\awand\Downloads\Memo_Pengajuan_Pengembangan_Monitoring_Customer_&_Web_Fleet (2).pdf"

try:
    import pdfplumber
    with pdfplumber.open(pdf_path) as f:
        for i, page in enumerate(f.pages):
            txt = page.extract_text()
            if txt:
                print(f"--- Page {i+1} ---")
                print(txt)
except ImportError:
    print("pdfplumber not installed, trying PyPDF2...")
    try:
        import PyPDF2
        with open(pdf_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for i, page in enumerate(reader.pages):
                print(f"--- Page {i+1} ---")
                print(page.extract_text())
    except ImportError:
        print("PyPDF2 not installed either, installing pdfplumber...")
        os.system("pip install pdfplumber -q")
        import pdfplumber
        with pdfplumber.open(pdf_path) as f:
            for i, page in enumerate(f.pages):
                txt = page.extract_text()
                if txt:
                    print(f"--- Page {i+1} ---")
                    print(txt)
