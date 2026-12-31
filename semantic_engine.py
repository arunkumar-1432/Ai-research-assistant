import os

from torch import chunk

# Prevent OpenBLAS from creating too many threads
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import faiss
import numpy as np

from functools import lru_cache
from sentence_transformers import SentenceTransformer


# Lightweight embedding model
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def load_embedding_model():
    return SentenceTransformer(MODEL_NAME)


def build_semantic_index(chunks):
    """
    Convert research paper chunks into embeddings
    and store them in a FAISS index.
    """

    if not chunks:
        raise ValueError("No research paper chunks available.")

    model = load_embedding_model()

    texts = []
    metadata = []

    for i, chunk in enumerate(chunks):

        # Support both dictionary and string chunks
        if isinstance(chunk, dict):
            chunk_text = chunk.get("text", "")

            if not chunk_text:
                chunk_text = chunk.get("content", "")

            page = chunk.get("page", "Unknown")

            filename = chunk.get(
                "filename",
                chunk.get("file", "Research Paper")
            )

        else:
            chunk_text = str(chunk)
            page = "Unknown"
            filename = "Research Paper"

        if chunk_text.strip():
            texts.append(chunk_text.strip())

            metadata.append({
                "text": chunk_text.strip(),
                "page": page,
                "filename": filename
            })

    if not texts:
        raise ValueError("No valid text found in research paper chunks.")

    # Generate semantic embeddings
    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    embeddings = np.asarray(embeddings, dtype="float32")

    # Create FAISS similarity index
    dimension = embeddings.shape[1]

    index = faiss.IndexFlatIP(dimension)
    index.add(embeddings)

    return index, metadata


def semantic_search(query, index, metadata, top_k=5):
    """
    Search for semantically similar research paper passages.
    """

    if not query.strip():
        return []

    if index.ntotal == 0:
        return []

    model = load_embedding_model()

    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    query_embedding = np.asarray(
        query_embedding,
        dtype="float32"
    )

    k = min(top_k, index.ntotal)

    scores, indices = index.search(query_embedding, k)

    results = []

    for score, idx in zip(scores[0], indices[0]):

        if idx < 0:
            continue

        result = metadata[idx].copy()
        result["similarity"] = float(score)

        results.append(result)

    return results
