"""PDF text extraction tool for processing GP referral letters."""

import base64
import io
import logging

import pdfplumber

logger = logging.getLogger(__name__)


def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> str:
    """Extract text from PDF file bytes.

    Args:
        pdf_bytes: Raw PDF file content as bytes.

    Returns:
        Extracted text from all pages concatenated.
    """
    extracted_pages: list[str] = []
    try:
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            for i, page in enumerate(pdf.pages):
                text = page.extract_text()
                if text:
                    extracted_pages.append(text)
                    logger.info("Extracted %d characters from page %d", len(text), i + 1)
                else:
                    logger.warning("No text extracted from page %d", i + 1)
    except Exception:
        logger.exception("Failed to extract text from PDF")
        raise

    full_text = "\n\n".join(extracted_pages)
    logger.info("Total extracted text: %d characters from %d pages", len(full_text), len(extracted_pages))
    return full_text


def extract_text_from_base64_pdf(base64_pdf: str) -> str:
    """Extract text from a base64-encoded PDF string.

    Args:
        base64_pdf: Base64-encoded PDF content.

    Returns:
        Extracted text from the PDF.
    """
    pdf_bytes = base64.b64decode(base64_pdf)
    return extract_text_from_pdf_bytes(pdf_bytes)


def extract_text_from_pdf_path(file_path: str) -> str:
    """Extract text from a PDF file on disk.

    Args:
        file_path: Path to the PDF file.

    Returns:
        Extracted text from the PDF.
    """
    with open(file_path, "rb") as f:
        return extract_text_from_pdf_bytes(f.read())
