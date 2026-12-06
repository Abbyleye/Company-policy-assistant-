# Company Policy Q&A Assistant

A Retrieval-Augmented Generation (RAG) application that answers employee questions using supplied company policy documents.

The application retrieves relevant policy sections, generates plain-language answers using Google's Gemini model, and provides citations containing the source document, section number, and supporting quotation.

## 1. Features

- Answers questions using the supplied company policy documents.
- Retrieves relevant policy sections using semantic search.
- Provides citations containing document IDs, section numbers, and supporting quotations.
- Instructs the language model to refuse questions unsupported by retrieved policy evidence.
- Validates generated citations against the original policy text.
- Exposes a REST API through FastAPI.
- Includes an evaluation script and recorded results for 15 test questions.

## 2. Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python 3.15.0 (tested) |
| API framework | FastAPI |
| API server | Uvicorn |
| Generation model | gemini-3.5-flash-lite |
| Embedding model | gemini-embedding-001 |
| Numerical computation | NumPy |
| Configuration | python-dotenv |
| Evaluation | Python, HTTPX, CSV |

## 3. Project Structure

```text
company-policy-assistant/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── ingestion.py
│   ├── embeddings.py
│   ├── retrieval.py
│   ├── generator.py
│   ├── citations.py
│   └── schemas.py
├── documents/
│   ├── 01_annual_leave_policy.md
│   ├── 02_sick_leave_policy.md
│   ├── 03_remote_and_hybrid_work_policy.md
│   ├── 04_business_travel_policy.md
│   ├── 05_expense_reimbursement_policy.md
│   ├── 06_it_equipment_and_security_policy.md
│   ├── 07_learning_and_development_policy.md
│   ├── 08_parental_leave_policy.md
│   ├── 09_gifts_and_hospitality_policy.md
│   └── 10_working_hours_and_overtime_policy.md
├── evaluation/
│   └── run_evaluation.py
├── results.csv
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 4. Setup and Installation

### Requirements

- Python 3.15.0 (the version used for the successful project run).
- A Google Gemini API key.
- Internet connection for Gemini API requests.

### Clone the repository

```bash
git clone https://github.com/Abbyleye/Company-policy-assistant-.git
cd Company-policy-assistant-
```

### Create and activate a virtual environment

Windows Git Bash:

```bash
python -m venv .venv
source .venv/Scripts/activate
```

### Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Configure environment variables

Create a local environment file:

```bash
cp .env.example .env
```

Open `.env` and replace the placeholder with your own Gemini API key.

The configuration includes:

- `GEMINI_API_KEY`: Your private Gemini API key.
- `GEMINI_MODEL`: The generation model.
- `EMBEDDING_MODEL`: The embedding model.
- `PORT`: The API server port, defaulting to 8000.

Never commit your real `.env` file or expose your API key.

### Start the application

```bash
python -m app.main
```

The service runs on port 8000 by default. Keep the server running while sending API requests or running the evaluation.

## 5. RAG Design and Implementation

### Document ingestion and chunking

The application loads 10 Markdown company policy documents and separates them into numbered policy sections.

Each numbered section is treated as a retrieval chunk. The policy collection contains 48 sections.

### Embeddings and retrieval

The application uses Google's `gemini-embedding-001` embedding model to represent policy sections and user questions as vectors.

NumPy cosine similarity is used to rank relevant policy sections. The application retrieves the top 4 sections for answer generation.

The vector index is held in memory and built when the application starts.

### Answer generation

The application uses `gemini-3.5-flash-lite` to generate answers using retrieved policy evidence.

The generation instructions require the assistant to:

- Use the supplied policy evidence rather than general knowledge.
- Avoid inventing policy details.
- Include source citations and supporting quotations.
- Consider relevant conditions and multiple policy documents.
- Refuse questions that cannot be answered from the available evidence.

### Citation validation

The citation validation utility checks generated quotations against the original policy text. It normalizes Markdown formatting, whitespace, and letter case so that formatting differences do not automatically invalidate a quotation.

### Refusal handling

The generation instructions tell Gemini to refuse questions when the retrieved evidence does not support an answer. Refusals return `answered: false` with an empty citations list.

The retrieval implementation currently selects the top four sections without applying an independent similarity-confidence threshold. Therefore, refusal behavior depends on the model following its instructions; it is not guaranteed by a separate retrieval threshold.

## 6. API Documentation

The application exposes the following endpoints.

### Health check

**GET `/health`**

Checks whether the API is responding.

Example:

```bash
curl http://127.0.0.1:8000/health
```

Expected response:

```json
{
  "status": "ok"
}
```

### Ask a policy question

**POST `/ask`**

Accepts a JSON question and returns an answer with citations or a refusal.

Request:

```json
{
  "question": "How many days of annual leave do I get after my probation ends?"
}
```

Example successful response:

```json
{
  "question": "How many days of annual leave do I get after my probation ends?",
  "answered": true,
  "answer": "After completing probation, full-time employees receive 20 working days of paid annual leave per calendar year.",
  "citations": [
    {
      "doc_id": "01_annual_leave_policy",
      "section": "3",
      "quote": "Full-time employees receive **20 working days** of paid annual leave."
    }
  ]
}
```

Example refusal response:

```json
{
  "question": "What percentage of my salary does the company contribute to my pension?",
  "answered": false,
  "answer": "The policy documents do not contain information about this.",
  "citations": []
}
```

### Request validation and errors

- The `question` field is required.
- The question must be a string containing between 1 and 1000 characters.
- Whitespace-only questions are rejected.
- Additional request fields are not accepted.
- Invalid requests return HTTP 422 with an error message.
- Internal or provider failures return HTTP 500 with an error message.

## 7. Evaluation and Results

The project includes an evaluation runner:

```bash
python evaluation/run_evaluation.py
```

The script tests 15 predefined questions against the running API and records the outcomes in `results.csv`.

The CSV includes:

- Question ID and question text.
- Whether the assistant answered.
- The generated answer.
- Citation references.
- Evaluation outcome.
- Notes where applicable.

### Evaluation summary

| Outcome | Number |
|---|---:|
| Correct answers | 12 |
| Correct refusals | 3 |
| Partially correct | 0 |
| Incorrect | 0 |
| Wrong refusals | 0 |
| Missed refusals | 0 |
| Total questions | 15 |

All 15 predefined test questions received their expected outcome under the project's automated evaluation script.

The three refusal tests covered questions about pension contributions, bringing a dog to the office, and employee stock-option vesting schedules. These subjects were not covered by the supplied policy documents.

The automated evaluator checks whether expected answer keywords are present and whether expected citation references are returned. For refusal tests, it checks that the response has `answered: false` and an empty citations list.

This evaluation does not independently verify every factual statement, establish that every quotation supports every claim, or detect all additional unsupported details in generated answers. The results represent performance on the predefined test set, not a guarantee of correctness for every possible employee question.

## 8. Known Limitations and Future Improvements

- The application depends on the availability of the Gemini API.
- The vector index is stored in memory and rebuilt at startup.
- Retrieval currently uses a fixed top-four section strategy without an independent similarity-confidence threshold.
- Refusal decisions depend on the language model following its generation instructions.
- Citation validation checks quotations against source text but does not independently verify every factual statement in the generated answer.
- The evaluation set contains 15 predefined questions and is not a comprehensive measure of real-world performance.
- The application does not currently include a user interface or employee authentication.
- Dependencies are listed in `requirements.txt` without pinned versions.

Possible future improvements include persistent vector storage, a larger evaluation dataset, stronger retrieval-confidence checks, more comprehensive answer verification, user authentication, role-based document access, and a web-based interface.

## 9. Security

- API credentials are stored in environment variables.
- `.env` is excluded through `.gitignore`.
- `.env.example` provides configuration placeholders without exposing private credentials.
- Users must provide their own Gemini API key when running the application.

## 10. Conclusion

This project demonstrates a practical RAG-based approach to company policy question answering. It combines document ingestion, semantic retrieval, language-model generation, citation validation, and refusal handling through a FastAPI service.

The recorded evaluation results show that the application handled all 15 predefined test questions according to their expected outcomes under the automated evaluation criteria.
