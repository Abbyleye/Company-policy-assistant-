# Company Policy Q&A Assistant

A Retrieval-Augmented Generation (RAG) application that answers employee questions using supplied company policy documents.

The application retrieves relevant policy sections, generates plain-language answers using Google's Gemini model, and provides citations containing the source document, section number, and supporting quotation.

## Features

- Answers questions using only the supplied company policies.
- Retrieves relevant policy sections using semantic search.
- Provides citations with document IDs, section numbers, and source quotations.
- Refuses questions when the documents do not contain the requested information.
- Validates citations against original policy text.
- Exposes a REST API through FastAPI.

## 1. Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| API framework | FastAPI |
| Text generation | Google Gemini |
| Generation model | gemini-3.5-flash-lite |
| Embedding model | gemini-embedding-001 |
| Numerical computation | NumPy |
| Configuration | python-dotenv |
| API server | Uvicorn |
| Evaluation | Python, HTTPX, CSV |

## 2. Project Structure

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