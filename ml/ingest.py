"""Download official pages/PDFs listed in knowledge/sources.txt. Run: python -m ml.ingest"""

import hashlib
import io
import logging
import os

from datetime import date
from pathlib import Path
from urllib.parse import urlparse

from bs4 import BeautifulSoup
from pypdf import PdfReader

from app.features import safe_get


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path("knowledge")
PDF_DIR = BASE_DIR / "pdfs"

BASE_DIR.mkdir(parents=True, exist_ok=True)
PDF_DIR.mkdir(parents=True, exist_ok=True)

MAX_DOWNLOAD_SIZE = 10_000_000
MIN_TEXT_LENGTH = 300

SOURCES_FILE = BASE_DIR / "sources.txt"


# --------------------------------------------------
# 2. LOGGING CONFIGURATION
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# 3. PDF TEXT EXTRACTION
# --------------------------------------------------

def extract_pdf_text(pdf_source):
    """Extract readable text from a PDF."""

    try:
        reader = PdfReader(pdf_source)

        if reader.is_encrypted:
            logger.warning("Encrypted PDF skipped.")
            return ""

        extracted_pages = []

        for page in reader.pages:
            page_text = page.extract_text() or ""

            if page_text.strip():
                extracted_pages.append(page_text.strip())

        return "\n\n".join(extracted_pages)

    except Exception as error:
        logger.error("PDF extraction failed: %s", error)
        return ""


# --------------------------------------------------
# 4. SAVE KNOWLEDGE DOCUMENT
# --------------------------------------------------

def save_knowledge(name, source, text, document_type):
    """Save extracted information as a Markdown file."""

    if len(text.strip()) < MIN_TEXT_LENGTH:
        logger.warning("Insufficient readable text: %s", source)
        return False

    # Sanitize filename
    safe_name = "".join(
        char if char.isalnum() or char in "-_" else "_"
        for char in name
    )

    output_file = BASE_DIR / f"{safe_name}.md"

    content = f"""# {safe_name}

**Source:** {source}

**Document Type:** {document_type}

**Downloaded Date:** {date.today()}

---

{text}
"""

    try:
        output_file.write_text(content, encoding="utf-8")

        logger.info("Knowledge added: %s", output_file)

        return True

    except OSError as error:
        logger.error("Unable to save document: %s", error)
        return False


# --------------------------------------------------
# 5. PROCESS LOCAL PDF DOCUMENTS
# --------------------------------------------------

def process_local_pdfs():

    logger.info("Processing local PDF documents...")

    for pdf_path in PDF_DIR.glob("*.pdf"):

        logger.info("Reading PDF: %s", pdf_path.name)

        text = extract_pdf_text(str(pdf_path))

        save_knowledge(
            name=pdf_path.stem,
            source=pdf_path.name,
            text=text,
            document_type="Local Official PDF"
        )


# --------------------------------------------------
# 6. VALIDATE WEBSITE URL
# --------------------------------------------------

def is_valid_url(url):
    """Check whether the URL uses HTTP or HTTPS."""

    try:
        parsed = urlparse(url)

        return (
            parsed.scheme in ("http", "https")
            and bool(parsed.netloc)
            and not parsed.username
            and not parsed.password
        )

    except ValueError:
        return False


# --------------------------------------------------
# 7. PROCESS WEBSITE SOURCES
# --------------------------------------------------

def process_web_sources():

    if not SOURCES_FILE.exists():
        logger.warning("sources.txt file not found.")
        return

    urls = SOURCES_FILE.read_text(
        encoding="utf-8"
    ).splitlines()

    logger.info("Processing website sources...")

    for url in urls:

        url = url.strip()

        if not url or url.startswith("#"):
            continue

        if not is_valid_url(url):
            logger.warning("Invalid URL skipped: %s", url)
            continue

        try:

            final_url, body = safe_get(
                url,
                limit=MAX_DOWNLOAD_SIZE
            )

            if not body:
                logger.warning("Empty response: %s", url)
                continue

            # Check whether the downloaded content is PDF
            if body.startswith(b"%PDF"):

                text = extract_pdf_text(
                    io.BytesIO(body)
                )

                document_type = "Website PDF"

            else:

                soup = BeautifulSoup(
                    body,
                    "html.parser"
                )

                # Remove unnecessary webpage elements
                for element in soup(
                    ["script", "style", "nav", "footer", "header"]
                ):
                    element.decompose()

                text = soup.get_text(
                    separator=" ",
                    strip=True
                )

                document_type = "Website HTML"

            if len(text.strip()) < MIN_TEXT_LENGTH:
                logger.warning(
                    "Insufficient content: %s",
                    final_url
                )
                continue

            # Generate unique filename
            filename = hashlib.sha256(
                final_url.encode("utf-8")
            ).hexdigest()[:16]

            save_knowledge(
                name=filename,
                source=final_url,
                text=text,
                document_type=document_type
            )

        except Exception as error:

            logger.error(
                "Failed to process %s: %s",
                url,
                error
            )


# --------------------------------------------------
# 8. MAIN EXECUTION
# --------------------------------------------------

def main():

    logger.info("Starting knowledge base creation...")

    process_local_pdfs()

    process_web_sources()

    logger.info("Knowledge base processing completed.")


if __name__ == "__main__":
    main()
