
import os

import numpy as np
from dotenv import load_dotenv
from google import genai
from google.genai import types


# Load private settings from the .env file.
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "gemini-embedding-001"
)

if not API_KEY:
    raise RuntimeError(
        "GEMINI_API_KEY is missing. Add it to your .env file."
    )

# Create a Gemini client.
client = genai.Client(api_key=API_KEY)


def embed_documents(
    chunks: list[dict],
    batch_size: int = 16
) -> np.ndarray:
    """
    Convert policy sections into numerical vectors.

    Uses RETRIEVAL_DOCUMENT because these are the
    documents we want employees to search.
    """

    if not chunks:
        raise ValueError("No document chunks were provided.")

    all_embeddings = []

    # Process sections in small batches.
    for start in range(0, len(chunks), batch_size):

        batch = chunks[start:start + batch_size]

        texts = [
            f"{chunk['section_title']}\n{chunk['text']}"
            for chunk in batch
        ]

        response = client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents=texts,
            config=types.EmbedContentConfig(
                task_type="RETRIEVAL_DOCUMENT"
            )
        )

        if not response.embeddings:
            raise RuntimeError(
                "Gemini returned no document embeddings."
            )

        if len(response.embeddings) != len(batch):
            raise RuntimeError(
                "The number of embeddings does not match "
                "the number of policy sections."
            )

        for item in response.embeddings:
            all_embeddings.append(item.values)

    vectors = np.array(all_embeddings, dtype=np.float32)

    if vectors.ndim != 2 or not np.isfinite(vectors).all():
        raise RuntimeError("Gemini returned invalid embeddings.")

    return vectors


def embed_question(question: str) -> np.ndarray:
    """
    Convert an employee's question into a search vector.

    Uses RETRIEVAL_QUERY because this is a search question.
    """

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=question.strip(),
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_QUERY"
        )
    )

    if not response.embeddings:
        raise RuntimeError(
            "Gemini returned no question embedding."
        )

    vector = np.array(
        response.embeddings[0].values,
        dtype=np.float32
    )

    if vector.ndim != 1 or not np.isfinite(vector).all():
        raise RuntimeError("Gemini returned an invalid question embedding.")

    return vector