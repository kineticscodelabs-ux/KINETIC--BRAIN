import pandas as pd
import fitz  # PyMuPDF
from pathlib import Path
from loguru import logger
from tools.registry import tool_registry
from core.types import ToolMetadata, CapabilityEnum, RiskLevel
import json

class DocumentTool:
    """Unified handler for extracting data from various document formats."""
    
    @staticmethod
    def read_document(filepath: str, **kwargs) -> str:
        path = Path(filepath).resolve()
        ext = path.suffix.lower()
        
        if not path.exists():
            return f"Error: File {filepath} not found."
            
        try:
            if ext in ['.xls', '.xlsx', '.csv']:
                return DocumentTool._read_tabular(path, ext, **kwargs)
            elif ext == '.pdf':
                return DocumentTool._read_pdf(path)
            elif ext in ['.md', '.txt', '.json']:
                return DocumentTool._read_text(path)
            else:
                return f"Unsupported format: {ext}"
        except Exception as e:
            logger.error(f"Document Tool Error on {path.name}: {e}")
            return f"Error processing document: {e}"

    @staticmethod
    def _read_tabular(path: Path, ext: str, sheet_name: str = None, rows: int = 100) -> str:
        if ext == '.csv':
            df = pd.read_csv(path)
        else:
            df = pd.read_excel(path, sheet_name=sheet_name)
        return df.head(rows).to_markdown()
        
    @staticmethod
    def _read_pdf(path: Path) -> str:
        doc = fitz.open(path)
        text = "".join([page.get_text() for page in doc])
        doc.close()
        return text[:10000] # Cap context
        
    @staticmethod
    def _read_text(path: Path) -> str:
        with open(path, 'r', encoding='utf-8') as f:
            if path.suffix == '.json':
                data = json.load(f)
                return json.dumps(data, indent=2)[:10000]
            return f.read()[:10000]

def document_read_wrapper(filepath: str, sheet_name: str = None) -> str:
    return DocumentTool.read_document(filepath, sheet_name=sheet_name)

def document_create_word(filepath: str, content: str) -> str:
    try:
        from docx import Document
        doc = Document()
        doc.add_paragraph(content)
        path = Path(filepath).resolve()
        path.parent.mkdir(parents=True, exist_ok=True)
        doc.save(path)
        return f"Word document created successfully at {filepath}"
    except Exception as e:
        logger.error(f"Word Creation Error: {e}")
        return f"Error: {e}"

def document_create_excel(filepath: str, json_data: str) -> str:
    try:
        import pandas as pd
        import json
        data = json.loads(json_data)
        df = pd.DataFrame(data)
        path = Path(filepath).resolve()
        path.parent.mkdir(parents=True, exist_ok=True)
        df.to_excel(path, index=False)
        return f"Excel document created successfully at {filepath}"
    except Exception as e:
        logger.error(f"Excel Creation Error: {e}")
        return f"Error: {e}"

def document_create_pdf(filepath: str, content: str) -> str:
    try:
        from fpdf import FPDF
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        # Handle multi-line strings
        for line in content.split('\n'):
            pdf.cell(200, 10, line, 0, 1)
        path = Path(filepath).resolve()
        path.parent.mkdir(parents=True, exist_ok=True)
        pdf.output(str(path))
        return f"PDF document created successfully at {filepath}"
    except Exception as e:
        logger.error(f"PDF Creation Error: {e}")
        return f"Error: {e}"

tool_registry.register_tool(
    ToolMetadata(
        name="document_read",
        description="Unified tool to read PDF, Word, Excel, CSV, JSON, and Markdown files.",
        capability=CapabilityEnum.OFFICE,
        risk_level=RiskLevel.LOW,
        input_schema={"filepath": "string", "sheet_name": "string (optional)"}
    ),
    document_read_wrapper
)

tool_registry.register_tool(
    ToolMetadata(
        name="document_create_word",
        description="Creates a new Word (.docx) document with the specified text content.",
        capability=CapabilityEnum.OFFICE,
        risk_level=RiskLevel.MEDIUM,
        input_schema={"filepath": "string", "content": "string"}
    ),
    document_create_word
)

tool_registry.register_tool(
    ToolMetadata(
        name="document_create_excel",
        description="Creates a new Excel (.xlsx) document from tabular JSON data.",
        capability=CapabilityEnum.OFFICE,
        risk_level=RiskLevel.MEDIUM,
        input_schema={"filepath": "string", "json_data": "string (JSON representation of an array of objects)"}
    ),
    document_create_excel
)

tool_registry.register_tool(
    ToolMetadata(
        name="document_create_pdf",
        description="Creates a new PDF document with the specified text content.",
        capability=CapabilityEnum.OFFICE,
        risk_level=RiskLevel.MEDIUM,
        input_schema={"filepath": "string", "content": "string"}
    ),
    document_create_pdf
)
