
import re
from io import BytesIO

from pypdf import PdfReader


# ==========================================
# PDF VALIDATION LIMITS
# ==========================================

MAX_PDF_PAGES = 20
MAX_EXTRACTED_TEXT_LENGTH = 200_000


# ==========================================
# EXTRACT ORIGINAL PATIENT NARRATIVE
# ==========================================

def extract_patient_narrative(extracted_text: str) -> str:
    """
    Extract the original patient narrative from a MediReview
    evidence report.

    If the heading is not found, return the complete extracted text.
    """

    pattern = (
        r"(?:^|\n)\s*"
        r"(?:\d+\.\s*)?"
        r"Original\s+patient\s+narrative\s*:?\s*"
    )

    match = re.search(
        pattern,
        extracted_text,
        flags=re.IGNORECASE
    )

    if not match:
        return extracted_text.strip()

    narrative = extracted_text[match.end():].strip()

    if not narrative:
        raise ValueError(
            "The Original Patient Narrative section is empty."
        )

    return narrative


# ==========================================
# EXTRACT TEXT FROM PDF
# ==========================================

def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """
    Extract selectable text from a PDF supplied as bytes.

    Validates:
    - PDF signature
    - Empty file
    - Encrypted PDF
    - Page count
    - Corrupted PDF
    - Selectable text
    - Extracted text size

    Allows:
    - Medical terminology
    - Patient IDs
    - Report IDs
    - Reference numbers
    - Dates
    - Quoted patient statements
    - Additional report metadata
    """

    # Check empty file
    if not pdf_bytes:
        raise ValueError(
            "The uploaded PDF is empty."
        )

    # Check PDF signature
    if not pdf_bytes.startswith(b"%PDF-"):
        raise ValueError(
            "The uploaded file is not a valid PDF."
        )

    try:

        reader = PdfReader(
            BytesIO(pdf_bytes)
        )

        # ======================================
        # CHECK PASSWORD PROTECTION
        # ======================================

        if reader.is_encrypted:
            raise ValueError(
                "The PDF is password-protected. "
                "Please upload an unlocked PDF."
            )

        # ======================================
        # CHECK PAGE COUNT
        # ======================================

        page_count = len(reader.pages)

        if page_count == 0:
            raise ValueError(
                "The PDF contains no pages."
            )

        if page_count > MAX_PDF_PAGES:
            raise ValueError(
                f"PDF contains {page_count} pages. "
                f"Maximum allowed is {MAX_PDF_PAGES} pages."
            )

        # ======================================
        # EXTRACT TEXT FROM EACH PAGE
        # ======================================

        extracted_pages = []

        for page in reader.pages:

            page_text = page.extract_text() or ""

            if page_text.strip():
                extracted_pages.append(
                    page_text.strip()
                )

        extracted_text = "\n\n".join(
            extracted_pages
        ).strip()

        # ======================================
        # CHECK SELECTABLE TEXT
        # ======================================

        if not extracted_text:
            raise ValueError(
                "No selectable text was found in the PDF. "
                "Scanned or image-only PDFs are not supported."
            )

        # ======================================
        # CHECK EXTRACTED TEXT SIZE
        # ======================================

        if len(extracted_text) > MAX_EXTRACTED_TEXT_LENGTH:
            raise ValueError(
                "The extracted PDF text is too large. "
                "Please upload a smaller document."
            )

        # ======================================
        # EXTRACT ORIGINAL PATIENT NARRATIVE
        # ======================================

        patient_narrative = extract_patient_narrative(
            extracted_text
        )

        patient_narrative = patient_narrative.strip()

        # ======================================
        # CHECK EMPTY NARRATIVE
        # ======================================

        if not patient_narrative:
            raise ValueError(
                "No readable patient narrative was found."
            )

        # ======================================
        # RETURN EXTRACTED NARRATIVE
        # ======================================

        return patient_narrative

    except ValueError:
        raise

    except Exception as exc:
        raise ValueError(
            "Could not read the PDF. "
            "It may be corrupted or incorrectly formatted."
        ) from exc
