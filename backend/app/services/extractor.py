from app.services.pdf_parser import extract_text_from_pdf
from app.services.table_extractor import extract_tables_from_pdf, tables_to_text
from app.services.gemini_service import extract_structured_data
from app.services.schema_defaults import get_default_schema


async def extract_document_data(file_path: str, doc_type: str, custom_schema: dict = None) -> dict:
    """Full extraction pipeline: parse PDF -> extract tables -> build context -> Gemini extract."""

    # Step 1: Extract text
    pdf_data = extract_text_from_pdf(file_path)
    full_text = pdf_data.get("full_text", "")

    # Step 2: Extract tables
    tables = extract_tables_from_pdf(file_path)
    tables_text = tables_to_text(tables)

    # Step 3: Combine text + tables for context
    combined_text = full_text
    if tables_text:
        combined_text += "\n\n--- EXTRACTED TABLES ---\n" + tables_text

    # Step 4: Get schema
    schema = custom_schema or get_default_schema(doc_type)

    # Step 5: Call Gemini for structured extraction
    extracted = await extract_structured_data(combined_text, schema, doc_type)

    # Step 6: Add metadata
    result = {
        "extracted_data": extracted,
        "schema_used": schema.get("schema_name", doc_type),
        "page_count": pdf_data.get("page_count", 0),
        "has_tables": pdf_data.get("has_tables", False),
        "tables_found": len(tables),
        "confidence": extracted.get("confidence", 0.5),
    }

    return result
