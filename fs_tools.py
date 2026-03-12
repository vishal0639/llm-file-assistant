"""
Core file system tools for the LLM File Assistant.
Supports reading resumes (PDF, TXT, DOCX), listing files, writing files, and searching content.
"""

import os
from pathlib import Path
from datetime import datetime
from typing import Optional

# Optional imports for document parsing (graceful fallback if not installed)
try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None

try:
    from docx import Document as DocxDocument
except ImportError:
    DocxDocument = None


# ---------------------------------------------------------------------------
# read_file
# ---------------------------------------------------------------------------

def read_file(filepath: str) -> dict:
    """
    Read resume files (PDF, TXT, DOCX) and return structured content with metadata.

    Args:
        filepath: Path to the file (relative or absolute).

    Returns:
        dict with keys:
            - success: bool
            - content: str (extracted text) or None on error
            - metadata: dict with filepath, extension, size_bytes, modified_iso, error (if any)
    """
    result = {
        "success": False,
        "content": None,
        "metadata": {
            "filepath": os.path.normpath(filepath),
            "extension": None,
            "size_bytes": None,
            "modified_iso": None,
            "error": None,
        },
    }

    try:
        path = Path(filepath)
        if not path.exists():
            result["metadata"]["error"] = f"File not found: {filepath}"
            return result
        if not path.is_file():
            result["metadata"]["error"] = f"Not a file: {filepath}"
            return result

        result["metadata"]["extension"] = path.suffix.lower()
        result["metadata"]["size_bytes"] = path.stat().st_size
        result["metadata"]["modified_iso"] = datetime.fromtimestamp(
            path.stat().st_mtime
        ).isoformat()

        if result["metadata"]["extension"] == ".txt":
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                result["content"] = f.read()
            result["success"] = True
            return result

        if result["metadata"]["extension"] == ".pdf":
            if PdfReader is None:
                result["metadata"]["error"] = "PDF support not available (install pypdf)"
                return result
            reader = PdfReader(path)
            parts = []
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    parts.append(text)
            result["content"] = "\n\n".join(parts) if parts else ""
            result["success"] = True
            return result

        if result["metadata"]["extension"] in (".docx", ".doc"):
            if DocxDocument is None:
                result["metadata"]["error"] = "DOCX support not available (install python-docx)"
                return result
            doc = DocxDocument(path)
            result["content"] = "\n".join(p.text for p in doc.paragraphs)
            result["success"] = True
            return result

        result["metadata"]["error"] = (
            f"Unsupported format: {result['metadata']['extension']}. "
            "Supported: .txt, .pdf, .docx"
        )
        return result

    except Exception as e:
        result["metadata"]["error"] = str(e)
        return result


# ---------------------------------------------------------------------------
# list_files
# ---------------------------------------------------------------------------

def list_files(directory: str, extension: Optional[str] = None) -> list:
    """
    List all files in a directory with optional filter by extension.

    Args:
        directory: Path to the directory.
        extension: Optional filter, e.g. ".pdf", ".txt" (case-insensitive).
                   If None, all files are listed.

    Returns:
        list of dicts with keys: name, path, size_bytes, modified_iso.
        Empty list on error (e.g. directory not found).
    """
    out = []
    try:
        path = Path(directory)
        if not path.exists():
            return []
        if not path.is_dir():
            return []

        ext_lower = extension.strip().lower() if extension else None
        if ext_lower and not ext_lower.startswith("."):
            ext_lower = "." + ext_lower

        for entry in path.iterdir():
            if not entry.is_file():
                continue
            if ext_lower and entry.suffix.lower() != ext_lower:
                continue
            stat = entry.stat()
            out.append({
                "name": entry.name,
                "path": str(entry.resolve()),
                "size_bytes": stat.st_size,
                "modified_iso": datetime.fromtimestamp(stat.st_mtime).isoformat(),
            })

        return sorted(out, key=lambda x: x["name"])
    except Exception:
        return []


# ---------------------------------------------------------------------------
# write_file
# ---------------------------------------------------------------------------

def write_file(filepath: str, content: str) -> dict:
    """
    Write content to a file. Creates parent directories if needed.

    Args:
        filepath: Path to the output file.
        content: String content to write.

    Returns:
        dict with keys: success (bool), filepath (str), error (str or None).
    """
    result = {"success": False, "filepath": os.path.normpath(filepath), "error": None}
    try:
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        result["success"] = True
        return result
    except Exception as e:
        result["error"] = str(e)
        return result


# ---------------------------------------------------------------------------
# search_in_file
# ---------------------------------------------------------------------------

def search_in_file(filepath: str, keyword: str) -> dict:
    """
    Search for a keyword in file content (case-insensitive). Returns matches with context.

    Args:
        filepath: Path to the file.
        keyword: Search term.

    Returns:
        dict with keys:
            - success: bool
            - filepath: str
            - keyword: str
            - matches: list of dicts with line_number, line_text, context_before, context_after
            - total_count: int
            - error: str or None
    """
    result = {
        "success": False,
        "filepath": os.path.normpath(filepath),
        "keyword": keyword,
        "matches": [],
        "total_count": 0,
        "error": None,
    }

    try:
        read_result = read_file(filepath)
        if not read_result["success"] or read_result["content"] is None:
            result["error"] = read_result["metadata"].get("error", "Could not read file")
            return result

        text = read_result["content"]
        if not keyword.strip():
            result["success"] = True
            return result

        kw_lower = keyword.strip().lower()
        lines = text.splitlines()
        context_lines = 2  # lines of context before/after

        for i, line in enumerate(lines):
            if kw_lower in line.lower():
                before = lines[max(0, i - context_lines):i]
                after = lines[i + 1 : i + 1 + context_lines]
                result["matches"].append({
                    "line_number": i + 1,
                    "line_text": line,
                    "context_before": "\n".join(before),
                    "context_after": "\n".join(after),
                })

        result["total_count"] = len(result["matches"])
        result["success"] = True
        return result
    except Exception as e:
        result["error"] = str(e)
        return result
