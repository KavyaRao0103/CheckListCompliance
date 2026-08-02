def chunk_pages(pages, chunk_size=1000, overlap=200):
    """
    Split PDF pages into overlapping text chunks.

    Args:
        pages: List of dictionaries containing page number and text.
        chunk_size: Maximum approximate number of characters per chunk.
        overlap: Number of overlapping characters.

    Returns:
        List of chunks.
    """

    chunks = []

    for page_data in pages:

        page_number = page_data["page"]
        text = page_data["text"]

        if not text.strip():
            continue

        start = 0
        text_length = len(text)

        while start < text_length:

            end = start + chunk_size

            chunk_text = text[start:end]

            if chunk_text.strip():

                chunks.append({
                    "text": chunk_text.strip(),
                    "page": page_number
                })

            if end >= text_length:
                break

            start = end - overlap

    return chunks