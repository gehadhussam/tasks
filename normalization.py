import os
from pathlib import Path
import re
import unicodedata
import fitz
from dateutil import parser as dateparser
import pdfplumber
import hashlib



def extract_text_from_pdf(pdf_path: str) -> str:
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text()
    doc.close()
    return text

def read_markdown(file_path: str) -> str:
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()


#raw = extract_text_from_pdf("01_company_product_overview.pdf")
#print(raw[:1000])

def remove_headers_footers(text: str) -> str:
    # Remove "intella" on its own line (header)
    text = re.sub(r'^intella\s*$', '', text, flags=re.IGNORECASE | re.MULTILINE)
    text = re.sub(r'Technical Doc\s*·\s*INT-DOC-\d+', '', text, flags=re.IGNORECASE)
    text = re.sub(r'intella\s*[—\-]\s*Internal Knowledge Base.*', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\bPage\s+\d+\b', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\bPage\s+\d+\s+of\s+\d+\b', '', text, flags=re.IGNORECASE)
    text = re.sub(r'Confidential\s*[-–]\s*Internal Use Only', '', text, flags=re.IGNORECASE)
    text = re.sub(r'©\s*\d{4}.*?All Rights Reserved', '', text, flags=re.IGNORECASE)
    
    return text

def normalize_table(text: str) -> str:
    text = re.sub(r'\|[-:]+\|[-:| :]+', '', text)
    text = re.sub(r'\|', ' ', text)
    text = re.sub(r'[ \t]+', ' ', text)
    return text

DOC_REFERENCES = {
    "INT-DOC-002": "intellavx_api_technical_docs",
    "INT-DOC-003": "ziila_setup_configuration_guide",
    "INT-DOC-007": "billing_invoicing_policy",
    "INT-DOC-008": "refund_cancellation_policy",
    "INT-DOC-012": "out_of_scope_platform_boundaries_policy",
    "INT-DOC-013": "technical_faq_authentication_access",
    "INT-DOC-014": "technical_faq_data_reports_export",
    "INT-DOC-015": "technical_faq_dashboard_navigation_ui"
}

def expand_doc_references(text: str) -> str:
    for code, name in DOC_REFERENCES.items():
        text = text.replace(code, f"{code} ({name})")
    return text

def normalize_dates(text: str) -> str:
    date_pattern = r'\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b'
    
    def replace_date(match):
        try:
            parsed = dateparser.parse(match.group())
            return parsed.strftime("%B %d, %Y")  
        except:
            return match.group()  
    
    return re.sub(date_pattern, replace_date, text)

#cleaning markdown files
def clean_markdown(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r'!\[.*?\]\(.*?\)', '', text)
    text = re.sub(r'\[(.+?)\]\(.*?\)', r'\1', text)
    text = re.sub(r'<[^>]+>', '', text)
    text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
    text = re.sub(r'\*(.+?)\*', r'\1', text)   
    text = re.sub(r'__(.+?)__', r'\1', text)         
    text = re.sub(r'_(.+?)_', r'\1', text)           
    
    text = re.sub(r'`(.+?)`', r'\1', text)
    text = re.sub(r'```[\s\S]*?```', '', text)
    text = re.sub(r'^[-*_]{3,}$', '', text, flags=re.MULTILINE)
    text = re.sub(r'\|[-:| ]+\|', '', text)   
    text = re.sub(r'\|', ' ', text)           
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r'[ \t]+', ' ', text)
    
    return text.strip()


def normalize_document(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)   # unicode consistency
    text = remove_headers_footers(text)  
    text = remove_headers_footers(text)
    text = normalize_table(text)                   # table formatting
    text = expand_doc_references(text)             # INT-DOC-006 → full name
    text = normalize_dates(text)                   # date format consistency
    text = re.sub(r'\n{3,}', '\n\n', text)        # excessive blank lines
    text = re.sub(r'[ \t]+', ' ', text)           # extra spaces
    return text.strip()


Path("pdfs_cleaned").mkdir(exist_ok=True)
Path("markdowns_cleaned").mkdir(exist_ok=True)

# Process PDF files
for pdf_file in Path("pdfs").glob("*.pdf"):
    print(f"Processing PDF: {pdf_file.name}")

    raw = extract_text_from_pdf(str(pdf_file))
    cleaned = normalize_document(raw)

    output_path = Path("pdfs_cleaned") / f"{pdf_file.stem}_normalized.txt"

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(cleaned)

    print(f"Saved: {output_path}")


# Process Markdown files
for md_file in Path("markdowns").glob("*.md"):
    print(f"Processing Markdown: {md_file.name}")

    raw = read_markdown(str(md_file))
    cleaned = clean_markdown(raw)

    output_path = Path("markdowns_cleaned") / f"{md_file.stem}_normalized.txt"

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(cleaned)

    print(f"Saved: {output_path}")

