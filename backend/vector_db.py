import faiss
import numpy as np


def build_faiss_index(embeddings):
    """
    Create a FAISS similarity search index.
    """

    embeddings = np.asarray(
        embeddings,
        dtype="float32"
    )

    dimension = embeddings.shape[1]

    index = faiss.IndexFlatIP(dimension)

    index.add(embeddings)

    return index


def search_faiss(
    index,
    query_embedding,
    chunks,
    top_k=5
):
    """
    Search the FAISS index and return
    the most relevant chunks.
    """

    query_embedding = np.asarray(
        query_embedding,
        dtype="float32"
    )

    if len(query_embedding.shape) == 1:
        query_embedding = query_embedding.reshape(1, -1)

    scores, indices = index.search(
        query_embedding,
        min(top_k, len(chunks))
    )

    results = []

    for score, idx in zip(
        scores[0],
        indices[0]
    ):

        if idx == -1:
            continue

        result = chunks[idx].copy()

        result["similarity_score"] = float(score)

        results.append(result)

    return results