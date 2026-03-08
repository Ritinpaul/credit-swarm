"""
PDF Annual Report Parser — powered by Docling + LLM fallback.
Parses Indian corporate financial PDFs, handling tables, layouts, and OCR.
"""
from pathlib import Path
from typing import Dict, Any, List

from loguru import logger
from docling.document_converter import DocumentConverter

from backend.core.llm_client import get_llm

class PDFParser:
    def __init__(self):
        # Initialize Docling converter (handles layout + OCR if needed)
        self.converter = DocumentConverter()
        self.llm = get_llm(temperature=0.1)

    def parse_document(self, file_path: Path | str) -> Dict[str, Any]:
        """
        Parses a PDF financial document and extracts text, tables, and structured data.
        """
        file_path = Path(file_path)
        logger.info(f"[PDFParser] Parsing document: {file_path.name}")
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        try:
            # Docling handles the heavy lifting of layout-aware parsing
            result = self.converter.convert(file_path)
            doc = result.document
            
            text_content = doc.export_to_markdown()
            tables = [table.export_to_dataframe() for table in doc.tables]
            
            logger.info(f"[PDFParser] Extracted {len(text_content)} chars and {len(tables)} tables.")
            
            return {
                "source": file_path.name,
                "markdown_content": text_content,
                "tables_count": len(tables),
                # Note: Dataframes are not JSON serializable, so we don't return them directly
                # in the raw output dictionary unless converted to dicts
                "raw_tables": [t.to_dict(orient="records") for t in tables]
            }
        except Exception as e:
            logger.error(f"[PDFParser] Error parsing {file_path.name}: {e}")
            # Fallback to LLM or rough OCR reading if Docling fails
            return self._fallback_parse(file_path)

    def _fallback_parse(self, file_path: Path) -> Dict[str, Any]:
        """Fallback mechanism using basic PDF reading if layout-parser fails."""
        import pdfplumber
        logger.warning(f"[PDFParser] Using pdfplumber fallback for {file_path.name}")
        text_content = ""
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        text_content += text + "\n"
            return {
                "source": file_path.name,
                "markdown_content": text_content,
                "tables_count": 0,
                "raw_tables": [],
                "fallback_used": True
            }
        except Exception as fallback_error:
            logger.error(f"[PDFParser] Fallback also failed: {fallback_error}")
            raise Exception(f"Failed to parse {file_path.name} entirely.")

    async def extract_financial_summary(self, markdown_text: str) -> Dict[str, str]:
        """
        Uses LLM to extract key financial metrics (Revenue, EBITDA, PAT) from parsed text.
        """
        prompt = f"""
        You are an expert financial analyst reviewing an Indian Corporate Annual Report.
        Given the following extracted markdown text, output a JSON object containing
        'Revenue', 'EBITDA', 'PAT', 'Total_Debt', and 'Net_Worth'.
        If a value is not found, use null.
        
        Text Snippet:
        {markdown_text[:8000]} # Send first 8k chars for summary
        """
        try:
            response = await self.llm.ainvoke(prompt)
            content = response.content if hasattr(response, "content") else str(response)
            # In reality, use structured output parser. Returning raw string for mockup.
            return {"raw_llm_extraction": content}
        except Exception as e:
            logger.error(f"LLM Extraction failed: {e}")
            return {}
