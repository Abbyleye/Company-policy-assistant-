
import numpy as np

from app.embeddings import embed_documents, embed_question


def normalize_vectors(vectors: np.ndarray) -> np.ndarray:
    """
    Normalize vectors so their lengths equal 1.

    This allows cosine similarity to be calculated
    efficiently using matrix multiplication.
    """

    vectors = np.asarray(vectors, dtype=np.float32)

    if not np.isfinite(vectors).all():
        raise ValueError("Vectors contain invalid values.")

    norms = np.linalg.norm(vectors, axis=-1, keepdims=True)

    if np.any(norms == 0):
        raise ValueError("Cannot normalize a zero-length vector.")

    return vectors / norms


def build_search_index(chunks: list[dict]) -> np.ndarray:
    """
    Generate policy embeddings once and normalize them.

    The returned matrix can be reused for every question.
    """

    if not chunks:
        raise ValueError("Cannot build an index without policy sections.")

    document_vectors = embed_documents(chunks)

    if len(document_vectors) != len(chunks):
        raise ValueError("Embedding count does not match policy sections.")

    return normalize_vectors(document_vectors)


def retrieve_chunks(
    question: str,
    chunks: list[dict],
    normalized_vectors: np.ndarray,
    top_k: int = 4
) -> list[dict]:
    """
    Retrieve the top matching policy sections.

    Each result includes its original citation metadata
    and a similarity score.
    """

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    if len(chunks) == 0:
        raise ValueError("No policy sections are available.")

    if len(normalized_vectors) != len(chunks):
        raise ValueError("Index and policy sections do not match.")

    # Convert the employee's question into a vector.
    question_vector = embed_question(question)

    # Normalize the question vector.
    question_vector = normalize_vectors(question_vector)

    # Compare the question against every policy section.
    scores = normalized_vectors @ question_vector

    # Find the indices of the highest-scoring sections.
    best_indices = np.argsort(scores)[::-1][:top_k]

    results = []

    for index in best_indices:

        # Keep all original citation information.
        result = chunks[int(index)].copy()

        # Add the similarity score for inspection.
        result["similarity_score"] = float(scores[index])

        results.append(result)

    return results