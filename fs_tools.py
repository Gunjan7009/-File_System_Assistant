"""File-system utilities for the GenAI Resume Assistant.

This module provides safe, project-scoped operations for reading resume
files, listing resume files, searching resume content, and writing summaries.
Supported resume formats are PDF, TXT, and DOCX.
"""

from pathlib import Path
from datetime import datetime

from pypdf import PdfReader
from docx import Document


# Project directories
BASE_DIR = Path(__file__).resolve().parent
RESUMES_DIR = (BASE_DIR / "resumes").resolve()
SUMMARIES_DIR = (BASE_DIR / "summaries").resolve()


def extract_pdf_text(filepath):
    """Extract text from a PDF file."""

    reader = PdfReader(str(filepath))

    text = []

    for page in reader.pages:
        page_text = page.extract_text() or ""
        text.append(page_text)

    return "\n".join(text)


def extract_txt_text(filepath):
    """Extract text from a TXT file."""

    with open(filepath, "r", encoding="utf-8-sig") as file:
        return file.read()


def extract_docx_text(filepath):
    """Extract text from a DOCX file."""

    document = Document(filepath)

    text = []

    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            text.append(paragraph.text)

    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    text.append(cell.text)

    return "\n".join(text)


def read_file(filepath: str) -> dict:
    """Read a resume and return its extracted text and metadata.

    Supported formats:
        PDF, TXT, and DOCX.

    Args:
        filepath: Path to a file inside the project's ``resumes/`` directory.
            Relative paths are resolved from the project root.

    Returns:
        A dictionary containing ``success``, ``filename``, ``file_type``,
        ``content``, ``metadata``, and ``error``. On failure, ``content`` and
        ``metadata`` are ``None`` and ``error`` contains the reason.
    """

    path = Path(filepath)

    # Resolve relative paths from project root
    if not path.is_absolute():
        path = BASE_DIR / path

    path = path.resolve()

    try:
        # Restrict reading to the resumes directory
        path.relative_to(RESUMES_DIR)

        # Check whether file exists
        if not path.exists() or not path.is_file():
            raise FileNotFoundError("File not found")

        # Identify file extension
        extension = path.suffix.lower()

        # Check supported formats
        if extension not in [".pdf", ".txt", ".docx"]:
            raise ValueError("Unsupported file format")

        # Extract content based on extension
        if extension == ".pdf":
            content = extract_pdf_text(path)

        elif extension == ".txt":
            content = extract_txt_text(path)

        else:
            content = extract_docx_text(path)

        # Get file metadata
        stats = path.stat()

        metadata = {
            "size": stats.st_size,
            "extension": extension,
            "modified_date": datetime.fromtimestamp(
                stats.st_mtime
            ).isoformat(timespec="seconds")
        }

        return {
            "success": True,
            "filename": path.name,
            "file_type": extension.lstrip("."),
            "content": content,
            "metadata": metadata,
            "error": None
        }

    except ValueError as error:
        return {
            "success": False,
            "filename": path.name,
            "content": None,
            "metadata": None,
            "error": str(error)
        }

    except FileNotFoundError:
        return {
            "success": False,
            "filename": path.name,
            "content": None,
            "metadata": None,
            "error": "File not found"
        }

    except Exception as error:
        return {
            "success": False,
            "filename": path.name,
            "content": None,
            "metadata": None,
            "error": str(error)
        }



def list_files(directory: str, extension: str = None) -> list:
    """
    List files in a directory with their metadata.

    Args:
        directory: Directory path to scan.
        extension: Optional extension filter such as .pdf.

    Returns:
        List of dictionaries containing file metadata.
    """

    folder = Path(directory)

    # Resolve relative paths from project root
    if not folder.is_absolute():
        folder = BASE_DIR / folder

    folder = folder.resolve()

    # Restrict listing to resumes directory
    try:
        folder.relative_to(RESUMES_DIR)
    except ValueError:
        return []

    # Check whether directory exists
    if not folder.exists() or not folder.is_dir():
        return []

    # Normalize extension
    if extension:
        extension = extension.lower()

        if not extension.startswith("."):
            extension = "." + extension

    files = []

    # Iterate through directory contents
    for file in folder.iterdir():

        # Skip directories
        if not file.is_file():
            continue

        # Apply extension filter
        if extension and file.suffix.lower() != extension:
            continue

        try:
            stats = file.stat()

            file_info = {
                "name": file.name,
                "size": stats.st_size,
                "modified_date": datetime.fromtimestamp(
                    stats.st_mtime
                ).isoformat(timespec="seconds"),
                "extension": file.suffix.lower()
            }

            files.append(file_info)

        except OSError:
            # Skip files whose metadata cannot be accessed
            continue

    return files



def write_file(filepath: str, content: str) -> dict:
    """
    Write text content to a file inside the summaries directory.

    Parent directories are created automatically when needed. If the target
    file already exists, its previous contents are overwritten.

    Args:
        filepath: Destination path inside the project's ``summaries/``
            directory. Relative paths are resolved from the project root.
        content: String content to write. Empty strings are allowed.

    Returns:
        A dictionary containing ``success``, ``message``, ``filepath``, and
        ``error``. The filepath is returned relative to the project root
        after a successful write.
    """

    try:
        # Validate inputs
        if not isinstance(filepath, str) or not filepath.strip():
            raise ValueError("Invalid file path")

        if not isinstance(content, str):
            raise ValueError("Content must be a string")

        # Convert filepath into Path object
        path = Path(filepath)

        # Resolve relative paths from project root
        if not path.is_absolute():
            path = BASE_DIR / path

        path = path.resolve()

        # Restrict writing to summaries directory
        path.relative_to(SUMMARIES_DIR)

        # Create parent directories
        path.parent.mkdir(parents=True, exist_ok=True)

        # Write content into file
        with open(path, "w", encoding="utf-8") as file:
            file.write(content)

        return {
            "success": True,
            "message": "File created successfully",
            "filepath": str(path.relative_to(BASE_DIR)),
            "error": None
        }

    except ValueError as error:
        return {
            "success": False,
            "message": "File creation failed",
            "filepath": None,
            "error": str(error)
        }

    except OSError as error:
        return {
            "success": False,
            "message": "File creation failed",
            "filepath": None,
            "error": str(error)
        }

    except Exception as error:
        return {
            "success": False,
            "message": "File creation failed",
            "filepath": None,
            "error": str(error)
        }



def search_in_file(filepath: str, keyword: str) -> dict:
    """
    Search resume text for a keyword without case sensitivity.

    The function reads the file through :func:`read_file`, finds each
    non-overlapping occurrence, and returns a context snippet around it.

    Args:
        filepath: Path to a resume inside the project's ``resumes/`` folder.
        keyword: Non-empty text to search for.

    Returns:
        A dictionary containing ``success``, ``filename``, ``keyword``,
        ``matches``, ``total_matches``, and ``error``. Each match contains
        the character ``position`` and its surrounding ``context``.
    """

    # Validate keyword
    if not isinstance(keyword, str) or not keyword.strip():
        return {
            "success": False,
            "keyword": keyword,
            "matches": [],
            "total_matches": 0,
            "error": "Keyword cannot be empty"
        }

    # Reuse our existing read_file() function
    file_result = read_file(filepath)

    # Handle file reading errors
    if not file_result["success"]:
        return {
            "success": False,
            "keyword": keyword,
            "matches": [],
            "total_matches": 0,
            "error": file_result["error"]
        }

    content = file_result["content"]

    # Case-insensitive search
    searchable_content = content.casefold()
    searchable_keyword = keyword.casefold()

    matches = []

    # Find every occurrence
    position = 0

    while True:

        position = searchable_content.find(
            searchable_keyword,
            position
        )

        # Stop when no more matches exist
        if position == -1:
            break

        # Extract surrounding context
        context_start = max(0, position - 50)

        context_end = min(
            len(content),
            position + len(keyword) + 50
        )

        context = content[context_start:context_end]

        matches.append({
            "position": position,
            "context": context
        })

        # Continue searching after current match
        position += len(searchable_keyword)

    return {
        "success": True,
        "filename": file_result["filename"],
        "keyword": keyword,
        "matches": matches,
        "total_matches": len(matches),
        "error": None
    }
