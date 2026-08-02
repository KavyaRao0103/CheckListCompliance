import fitz


def extract_pdf_pages(pdf_path):
    """
    Extract text from every page of a PDF.

    Returns:
        List of dictionaries:
        [
            {
                "page": 1,
                "text": "page content..."
            }
        ]
    """

    pages = []

    try:
        document = fitz.open(pdf_path)

        for page_number, page in enumerate(document, start=1):
            text = page.get_text("text")

            if text and text.strip():
                pages.append({
                    "page": page_number,
                    "text": text.strip()
                })

        document.close()

    except Exception as e:
        raise Exception(f"Error reading PDF: {str(e)}")

    return pages


def get_full_text(pages):
    """
    Combine all PDF pages into one string.
    """

    full_text = ""

    for page in pages:
        full_text += f"\n[Page {page['page']}]\n"
        full_text += page["text"]

    return full_text