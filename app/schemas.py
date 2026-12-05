
from pydantic import BaseModel, ConfigDict, Field, field_validator


class AskRequest(BaseModel):
    """The employee's question."""

    model_config = ConfigDict(extra="forbid")

    question: str = Field(min_length=1, max_length=1000)

    @field_validator("question")
    @classmethod
    def validate_question(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Question cannot be empty.")

        # Return the original value without stripping it.
        return value


class Citation(BaseModel):
    """A quotation from an original policy section."""

    doc_id: str
    section: str
    quote: str


class AskResponse(BaseModel):
    """The required assessment response format."""

    question: str
    answered: bool
    answer: str
    citations: list[Citation]


class ErrorResponse(BaseModel):
    """A short API error message."""

    error: str
