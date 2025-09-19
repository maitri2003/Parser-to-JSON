import pdfplumber
import json
import re
import os


def detect_headers(line: str):
    """
    Detects if a line is a section or subsection header.
    """
    line_stripped = line.strip()

    # All CAPS = Section (e.g., MONTHLY MARKET UPDATE)
    if re.match(r'^[A-Z][A-Z\s&]+$', line_stripped):
        return "section"

    # Capitalized / short headings = Sub-section
    if re.match(r'^[A-Z][A-Za-z0-9\s:&\-\(\)]+$', line_stripped) and len(line_stripped.split()) < 10:
        return "sub_section"

    return None


def classify_block(text: str):
    """
    Classify block into paragraph or chart.
    """
    tokens = text.split()
    numeric_count = sum(1 for t in tokens if re.match(r"^[0-9]+(\.[0-9]+)?[A-Za-z]*$", t))
    if len(tokens) > 5 and (numeric_count / len(tokens)) > 0.5:
        return "chart"
    return "paragraph"


def flush_buffer(page_content, buffer_text, current_section, current_subsection):
    """
    Save buffered lines into structured JSON content.
    """
    if not buffer_text:
        return
    text_block = " ".join(buffer_text).strip()
    if not text_block:
        return
    block_type = classify_block(text_block)
    page_content.append({
        "type": block_type,
        "section": current_section,
        "sub_section": current_subsection,
        "text": text_block
    })
    buffer_text.clear()


def pdf_to_structured_json(pdf_path: str, output_json: str):
    """
    Parse PDF into structured JSON.
    """
    structured_data = {"pages": []}

    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages, start=1):
            text = page.extract_text()
            lines = text.split("\n") if text else []
            page_content = []

            # ---- Cover Page ----
            if page_num == 1:
                cover_text = " ".join([l.strip() for l in lines if l.strip()])
                page_content.append({
                    "type": "paragraph",
                    "section": "Cover",
                    "sub_section": None,
                    "text": cover_text
                })
                structured_data["pages"].append({
                    "page_number": page_num,
                    "content": page_content
                })
                continue

            # ---- Other Pages ----
            current_section = None
            current_subsection = None
            buffer_text = []

            for line in lines:
                header_type = detect_headers(line)

                if header_type == "section":
                    flush_buffer(page_content, buffer_text, current_section, current_subsection)
                    current_section = line.strip()
                    current_subsection = None

                elif header_type == "sub_section":
                    flush_buffer(page_content, buffer_text, current_section, current_subsection)
                    current_subsection = line.strip()

                else:
                    buffer_text.append(line.strip())

            # Flush remaining buffer
            flush_buffer(page_content, buffer_text, current_section, current_subsection)

            # ---- Extract Tables ----
            try:
                tables = page.extract_tables()
                for table in tables:
                    if table:
                        page_content.append({
                            "type": "table",
                            "section": current_section,
                            "sub_section": current_subsection,
                            "description": f"Extracted table on page {page_num}",
                            "table_data": table
                        })
            except Exception as e:
                print(f"⚠️ Table extraction failed on page {page_num}: {e}")

            structured_data["pages"].append({
                "page_number": page_num,
                "content": page_content
            })

    # ---- Save JSON ----
    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(structured_data, f, indent=2, ensure_ascii=False)

    print(f"✅ Extraction complete! JSON saved at: {os.path.abspath(output_json)}")


if __name__ == "__main__":
    input_pdf = "sample.pdf"   # make sure sample.pdf is in the same folder
    output_json = "parsed_output.json"
    pdf_to_structured_json(input_pdf, output_json)
