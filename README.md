# Company Policy Q&A Assistant

A Retrieval-Augmented Generation (RAG) application that answers employee questions using company policy documents.

The assistant retrieves relevant policy sections, generates plain-language answers using Google's Gemini model, and provides citations containing the source document, section number, and exact supporting quotation.

The system is designed to:
- Answer questions using only the supplied company policies.
- Provide source citations for supported answers.
- Refuse questions when the policies do not contain the requested information.
- Validate citations against the original policy documents.
- Expose a REST API through FastAPI.

## 1. Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| API framework | FastAPI |
| AI text generation | Google Gemini |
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