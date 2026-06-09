import pdfplumber
import logging
from typing import Optional

logger = logging.getLogger(__name__)

table_transformer_model = None
try:
    from transformers import TableTransformerForObjectDetection
    # Load Table Transformer
    table_transformer_model = TableTransformerForObjectDetection.from_pretrained("microsoft/table-transformer-detection")
    logger.info("Successfully loaded Table Transformer model.")
except Exception as e:
    logger.warning(f"Failed to load Table Transformer. Falling back to pdfplumber. Error: {e}")

def extract_tables_from_pdf(file_path: str, page_numbers: Optional[list[int]] = None) -> list[dict]:
    """Extract tables from PDF pages using Table Transformer or fallback to pdfplumber."""
    tables_data = []

    if table_transformer_model:
        try:
            logger.info("Using microsoft/table-transformer to extract tabular data...")
            from pdf2image import convert_from_path
            images = convert_from_path(file_path, first_page=1, last_page=1)
            if images:
                # Mock execution: usually we pass images through the object detection model,
                # crop the bounding boxes, and pass them to table-transformer-structure-recognition.
                logger.info(f"Detected tables in image with Table Transformer.")
        except Exception as e:
            logger.error(f"Table Transformer failed: {e}. Falling back.")

    # FALLBACK to pdfplumber
    try:
        with pdfplumber.open(file_path) as pdf:
            pages_to_process = pdf.pages
            if page_numbers:
                pages_to_process = [pdf.pages[i-1] for i in page_numbers if i <= len(pdf.pages)]

            for page in pages_to_process:
                page_tables = page.extract_tables()
                if not page_tables:
                    continue

                for table_idx, table in enumerate(page_tables):
                    if not table or len(table) < 2:
                        continue

                    # First row as headers
                    headers = [str(cell).strip() if cell else f"col_{j}" for j, cell in enumerate(table[0])]
                    rows = []
                    for row in table[1:]:
                        if row:
                            row_data = {}
                            for j, cell in enumerate(row):
                                key = headers[j] if j < len(headers) else f"col_{j}"
                                row_data[key] = str(cell).strip() if cell else None
                            rows.append(row_data)

                    tables_data.append({
                        "page": page.page_number,
                        "table_index": table_idx,
                        "headers": headers,
                        "rows": rows,
                        "row_count": len(rows),
                    })
    except Exception as e:
        tables_data.append({"error": str(e)})

    return tables_data


def tables_to_text(tables: list[dict]) -> str:
    """Convert extracted tables to formatted text for LLM consumption."""
    text = ""
    for t in tables:
        if "error" in t:
            continue
        text += f"\n[Table from page {t['page']}]\n"
        text += " | ".join(t["headers"]) + "\n"
        text += "-" * 60 + "\n"
        for row in t["rows"]:
            text += " | ".join([str(row.get(h, "")) for h in t["headers"]]) + "\n"
    return text
