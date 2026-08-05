import re
import json
import os
import pdfplumber
from pathlib import Path

os.makedirs("data/chunks", exist_ok=True)

def make_chunk(i, source, language, chunk_type, text, **meta):
    return {
        "chunk_id":   i,
        "source":     source,
        "language":   language,
        "type":       chunk_type,
        "word_count": len(text.split()),
        "text":       text,
        **meta,
    }

#documents
documents = [
    ("pdfs_cleaned/01_company_product_overview_normalized.txt", "01_company_product_overview.pdf", "english"),
    ("pdfs_cleaned/04_intellacx_analytics_docs_normalized.txt", "04_intellacx_analytics_docs.pdf", "english"),
    ("pdfs_cleaned/05_intellamx_media_translation_docs_normalized.txt", "05_intellamx_media_translation_docs.pdf", "english"),
    ("pdfs_cleaned/06_pricing_subscription_plans_normalized.txt", "06_pricing_subscription_plans.pdf", "english"),
    ( "pdfs_cleaned/09_account_roles_authority_policy_normalized.txt", "09_account_roles_authority_policy.pdf", "english"),
    ("pdfs_cleaned/10_data_security_privacy_residency_policy_normalized.txt", "10_data_security_privacy_residency_policy.pdf", "english"),
    ("pdfs_cleaned/11_faq_all_categories_normalized.txt", "11_faq_all_categories.pdf", "english"),
    ("markdowns_cleaned/INT-DOC-002_intellavx_api_technical_docs_normalized.txt", "INT-DOC-002_intellavx_api_technical_docs.md", "english"),
    ("markdowns_cleaned/INT-DOC-003_ziila_setup_configuration_guide_normalized.txt", "INT-DOC-003_ziila_setup_configuration_guide.md", "english"),
    ("markdowns_cleaned/INT-DOC-007_billing_invoicing_policy_normalized.txt", "INT-DOC-007_billing_invoicing_policy.md", "english"),
    ("markdowns_cleaned/INT-DOC-008_refund_cancellation_policy_normalized.txt", "INT-DOC-008_refund_cancellation_policy.md", "english"),
    ("markdowns_cleaned/INT-DOC-012_out_of_scope_platform_boundaries_policy_normalized.txt", "INT-DOC-012_out_of_scope_platform_boundaries_policy.md", "english"),
    ("markdowns_cleaned/INT-DOC-013_technical_faq_authentication_access_normalized.txt", "INT-DOC-013_technical_faq_authentication_access.md", "english"),
    ("markdowns_cleaned/INT-DOC-014_technical_faq_data_reports_export_normalized.txt", "INT-DOC-014_technical_faq_data_reports_export.md", "english"),
    ("markdowns_cleaned/INT-DOC-015_technical_faq_dashboard_navigation_ui_normalized.txt", "INT-DOC-015_technical_faq_dashboard_navigation_ui.md", "english"),
]

#chunking by topic
def chunk_by_topic(text: str, source: str, language: str) -> list:
    sections = re.split(r'\n(?=[A-Z][^\n]{3,50}\n(?!\n))', text)
    chunks = []
    for section in sections:
        section = section.strip()
        if len(section.split()) > 20:
            chunks.append({"text": section, "source": source, "language": language, "chunk_type": "topic"})
    return chunks

#QA

_QUESTION_RE = re.compile(
    r"^(?:what|how|why|when|where|who|which|is|are|can|does|do|should|would|could|will)\b.+\?$",
    re.IGNORECASE,
)

def chunk_by_qa(text: str, source: str, language: str) -> list:
    chunks = []
    lines = text.split('\n')

    # Pattern 1: Q: / Q1: / Question: format
    qa_pattern = re.compile(
        r'((?:Q\d*[:.)]|Question\s*\d*[:.)])[^\n]+(?:\n(?!Q\d*[:.)]|Question)[^\n]+)*)',
        re.IGNORECASE
    )
    matches = list(qa_pattern.finditer(text))
    for i, match in enumerate(matches):
        start = match.start()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        chunk_text = text[start:end].strip()
        if len(chunk_text.split()) > 10:
            chunks.append({"text": chunk_text, "source": source, "language": language, "chunk_type": "qa"})

    # Pattern 2: plain English questions ending with ?
    for i, line in enumerate(lines):
        if _QUESTION_RE.match(line.strip()):
            # Grab the question + next few lines as the answer
            answer_lines = lines[i:i + 6]
            chunk_text = '\n'.join(answer_lines).strip()
            if len(chunk_text.split()) > 10:
                chunks.append({"text": chunk_text, "source": source, "language": language, "chunk_type": "qa"})

    return chunks

#tables
def chunk_by_table(text: str, source: str, language: str) -> list:
    lines = text.split('\n')
    chunks = []
    table_block = []
    surrounding_lines = 2

    for i, line in enumerate(lines):
        if re.search(r'\s{3,}', line) and len(line.strip()) > 10:
            table_block.append(i)
        else:
            if table_block:
                start = max(0, table_block[0] - surrounding_lines)
                end = min(len(lines), table_block[-1] + surrounding_lines + 1)
                chunk_text = '\n'.join(lines[start:end]).strip()
                if len(chunk_text.split()) > 15:
                    chunks.append({"text": chunk_text, "source": source, "language": language, "chunk_type": "table"})
                table_block = []

    return chunks


#markdowns
_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)")

def chunk_by_section(text: str, source: str, language: str) -> list:
    sections = re.split(r'\n(?=#{1,3} )', text)
    chunks = []
    for section in sections:
        section = section.strip()
        if len(section.split()) <= 20:
            continue
        
        if len(section.split()) > 250:
            sentences = re.split(r'(?<=[.!?])\s+', section)
            current, count = [], 0
            for sentence in sentences:
                current.append(sentence)
                count += len(sentence.split())
                if count >= 250:
                    chunks.append({"text": ' '.join(current), "source": source, "language": language, "chunk_type": "section"})
                    current, count = [], 0
            if current:
                chunks.append({"text": ' '.join(current), "source": source, "language": language, "chunk_type": "section"})
        else:
            chunks.append({"text": section, "source": source, "language": language, "chunk_type": "section"})
    
    return chunks

def deduplicate(chunks: list) -> list:
    seen = set()
    unique = []
    for chunk in chunks:
        if chunk["text"] not in seen:
            seen.add(chunk["text"])
            unique.append(chunk)
    return unique

def chunk_file(file_path: str, source: str, language: str) -> list:
    with open(file_path, 'r', encoding='utf-8') as f:
        text = f.read()

    chunks = []

    if source.endswith('.md'):
       chunks += chunk_by_section(text, source, language)
    else:
       chunks += chunk_by_topic(text, source, language)
       chunks += chunk_by_qa(text, source, language)
       chunks += chunk_by_table(text, source, language)

    return deduplicate(chunks)

#run&save
all_chunks = []
chunk_id = 0

for file_path, source, language in documents:
    print(f"Chunking: {source}")
    chunks = chunk_file(file_path, source, language)

    for chunk in chunks:
        chunk["chunk_id"] = chunk_id
        chunk_id += 1

    all_chunks += chunks
    print(f"  → {len(chunks)} chunks")

    source_stem = Path(source).stem
    individual_path = f"data/chunks/{source_stem}_chunks.json"
    with open(individual_path, 'w', encoding='utf-8') as f:
        json.dump(chunks, f, indent=2, ensure_ascii=False)
    print(f"  → Saved: {individual_path}")

with open("data/chunks/all_chunks.json", 'w', encoding='utf-8') as f:
    json.dump(all_chunks, f, indent=2, ensure_ascii=False)

print(f"\nTotal chunks: {len(all_chunks)}")
print("Saved to data/chunks/all_chunks.json")
