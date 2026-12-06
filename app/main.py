
import logging
import os

from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.ingestion import load_documents
from app.retrieval import build_search_index, retrieve_chunks
from app.generator import generate_answer
from app.citations import canonicalize_quote
from app.schemas import AskRequest, AskResponse


load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Load policy documents and create embeddings once
    when the application starts.
    """

    logger.info("Loading company policy documents...")

    chunks = load_documents()

    logger.info("Loaded %s policy sections.", len(chunks))

    logger.info("Building Gemini embedding search index...")

    index = build_search_index(chunks)

    app.state.policy_chunks = chunks
    app.state.search_index = index

    logger.info("Policy search index is ready.")

    yield

    logger.info("Company Policy Assistant shutting down.")


app = FastAPI(
    title="Company Policy Q&A Assistant",
    description=(
        "A retrieval-augmented generation assistant "
        "that answers questions using company policies "
        "with source citations."
    ),
    version="1.0.0",
    lifespan=lifespan
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    """Return validation errors in the required JSON format."""

    return JSONResponse(
        status_code=422,
        content={
            "error": (
                "Invalid request. Provide a question "
                "containing 1 to 1000 characters."
            )
        }
    )


@app.get("/health")
def health():
    """Check whether the API is running."""

    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse)
def ask_question(request: AskRequest):
    """
    Retrieve relevant company policies and generate
    an answer with verified citations.
    """

    try:
        chunks = app.state.policy_chunks
        index = app.state.search_index

        # Step 1: Retrieve relevant policy sections.
        retrieved_chunks = retrieve_chunks(
            question=request.question,
            chunks=chunks,
            normalized_vectors=index,
            top_k=4
        )

        # Step 2: Generate an evidence-based answer.
        result = generate_answer(
            question=request.question,
            retrieved_chunks=retrieved_chunks
        )

        # Step 3: Validate citations against the original
        # policy sections loaded by the application.
        for citation in result["citations"]:

            matching_sections = [
                chunk for chunk in chunks
                if chunk["doc_id"] == citation["doc_id"]
                and str(chunk["section"]) == str(citation["section"])
            ]

            if not matching_sections:
                raise RuntimeError(
                    "Citation references an unknown policy section."
                )

            source_text = matching_sections[0]["text"]

            try:
                citation["quote"] = canonicalize_quote(
                    source_text,
                    citation["quote"]
                )
            except ValueError as exc:
                raise RuntimeError(
                    "Citation quotation does not match the original policy."
                ) from exc


        # Step 4: Return the exact assessment response structure.
        return {
            "question": request.question,
            "answered": result["answered"],
            "answer": result["answer"],
            "citations": result["citations"]
        }

    except Exception:
        logger.exception("Question processing failed.")

        return JSONResponse(
            status_code=500,
            content={
                "error": "The assistant could not process your question."
            }
        )


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("PORT", "8000"))

    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=port,
        reload=False
    )