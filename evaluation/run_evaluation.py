import csv
import json
import re
from pathlib import Path

import httpx

API_URL = "http://127.0.0.1:8000/ask"
OUTPUT_FILE = Path("results.csv")

QUESTIONS = [
    {
        "id": 1,
        "question": "How many days of annual leave do I get after my probation ends?",
        "refusal": False,
        "terms": [["20 working days"]],
        "citations": {"01_annual_leave_policy#3"},
    },
    {
        "id": 2,
        "question": "How many unused leave days can I carry over into next year, and when do I have to use them?",
        "refusal": False,
        "terms": [["5"], ["31 March"]],
        "citations": {"01_annual_leave_policy#5"},
    },
    {
        "id": 3,
        "question": "When do I need a medical certificate for sick leave?",
        "refusal": False,
        "terms": [["2 consecutive working days"]],
        "citations": {"02_sick_leave_policy#3"},
    },
    {
        "id": 4,
        "question": "Which days am I expected to be in the office?",
        "refusal": False,
        "terms": [["Tuesday"], ["Thursday"], ["2 days"]],
        "citations": {"03_remote_and_hybrid_work_policy#1"},
    },
    {
        "id": 5,
        "question": "How far in advance do I need to request an international trip?",
        "refusal": False,
        "terms": [["21 days"]],
        "citations": {"04_business_travel_policy#2"},
    },
    {
        "id": 6,
        "question": "What is the deadline for submitting an expense claim?",
        "refusal": False,
        "terms": [["30 days"]],
        "citations": {"05_expense_reimbursement_policy#2"},
    },
    {
        "id": 7,
        "question": "I lost my work laptop. What should I do?",
        "refusal": False,
        "terms": [["24 hours"], ["IT Support"]],
        "citations": {"06_it_equipment_and_security_policy#2"},
    },
    {
        "id": 8,
        "question": "What is my yearly budget for training and courses?",
        "refusal": False,
        "terms": [["400,000"], ["permanent"]],
        "citations": {"07_learning_and_development_policy#1"},
    },
    {
        "id": 9,
        "question": "How much paternity leave do I get?",
        "refusal": False,
        "terms": [["10 working days"], ["full pay"]],
        "citations": {"08_parental_leave_policy#2"},
    },
    {
        "id": 10,
        "question": "A supplier sent me a gift worth NGN 25,000. Can I keep it?",
        "refusal": False,
        "terms": [["15,000"], ["5 working days"], ["Compliance"]],
        "citations": {"09_gifts_and_hospitality_policy#2"},
    },
    {
        "id": 11,
        "question": "I stayed in a hotel costing NGN 70,000 per night on a domestic work trip. Is that within the limit, and who needs to approve my claim?",
        "refusal": False,
        "terms": [["80,000"], ["line manager"], ["Finance"]],
        "citations": {
            "04_business_travel_policy#4",
            "05_expense_reimbursement_policy#3",
        },
    },
    {
        "id": 12,
        "question": "The company paid NGN 300,000 for my certification. If I resign 8 months after finishing it, what do I owe, and what happens to my unused annual leave?",
        "refusal": False,
        "terms": [["150,000"], ["50%"], ["basic daily rate"]],
        "citations": {
            "07_learning_and_development_policy#4",
            "01_annual_leave_policy#6",
        },
    },
    {
        "id": 13,
        "question": "What percentage of my salary does the company contribute to my pension?",
        "refusal": True,
    },
    {
        "id": 14,
        "question": "Can I bring my dog to the office?",
        "refusal": True,
    },
    {
        "id": 15,
        "question": "What is the vesting schedule for employee stock options?",
        "refusal": True,
    },
]


def normalize(value):
    return re.sub(r"\s+", " ", str(value)).strip().lower()


def grade_result(test, response):
    answered = response.get("answered")
    answer = response.get("answer", "")
    citations = response.get("citations", [])

    if not isinstance(answered, bool) or not isinstance(answer, str):
        return "incorrect", "Response has an invalid answer format."

    if test["refusal"]:
        if not answered and citations == []:
            return "correct_refusal", ""
        if answered:
            return "missed_refusal", (
                "The policy documents do not provide this information, "
                "but the assistant attempted to answer."
            )
        return "incorrect", "Refusal response did not have an empty citation list."

    if not answered:
        return "wrong_refusal", (
            "The question is covered by the supplied policy documents, "
            "but the assistant refused to answer."
        )

    answer_text = normalize(answer)
    missing_terms = []

    for alternatives in test["terms"]:
        if not any(normalize(term) in answer_text for term in alternatives):
            missing_terms.append(" or ".join(alternatives))

    actual_citations = {
        f"{item.get('doc_id', '')}#{item.get('section', '')}"
        for item in citations
    }
    missing_citations = test["citations"] - actual_citations

    problems = []
    if missing_terms:
        problems.append("Missing expected information: " + ", ".join(missing_terms))
    if missing_citations:
        problems.append(
            "Missing expected citations: " + ", ".join(sorted(missing_citations))
        )

    if not problems:
        return "correct", ""

    return "partially_correct", "; ".join(problems)


def main():
    rows = []

    with httpx.Client(timeout=60.0) as client:
        for test in QUESTIONS:
            print(f"Testing question {test['id']}/15...")

            try:
                response = client.post(
                    API_URL,
                    json={"question": test["question"]}
                )

                if response.status_code != 200:
                    rows.append({
                        "id": test["id"],
                        "question": test["question"],
                        "answered": "",
                        "answer": "",
                        "citations": "",
                        "outcome": "incorrect",
                        "notes": (
                            f"API returned HTTP {response.status_code}: "
                            f"{response.text[:300]}"
                        ),
                    })
                    print(f"  HTTP error: {response.status_code}")
                    continue

                data = response.json()
                outcome, notes = grade_result(test, data)

                citation_text = ";".join(
                    f"{item['doc_id']}#{item['section']}"
                    for item in data.get("citations", [])
                )

                rows.append({
                    "id": test["id"],
                    "question": test["question"],
                    "answered": data.get("answered"),
                    "answer": data.get("answer", ""),
                    "citations": citation_text,
                    "outcome": outcome,
                    "notes": notes,
                })

                print(f"  Outcome: {outcome}")

            except Exception as exc:
                rows.append({
                    "id": test["id"],
                    "question": test["question"],
                    "answered": "",
                    "answer": "",
                    "citations": "",
                    "outcome": "incorrect",
                    "notes": f"Evaluation request failed: {type(exc).__name__}: {exc}",
                })
                print(f"  Request failed: {exc}")

    columns = [
        "id",
        "question",
        "answered",
        "answer",
        "citations",
        "outcome",
        "notes",
    ]

    with OUTPUT_FILE.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)

    counts = {}
    for row in rows:
        counts[row["outcome"]] = counts.get(row["outcome"], 0) + 1

    print("\nEvaluation completed.")
    print(f"Results saved to: {OUTPUT_FILE.resolve()}")
    print(f"Questions tested: {len(rows)}")

    for outcome in [
        "correct",
        "correct_refusal",
        "partially_correct",
        "incorrect",
        "wrong_refusal",
        "missed_refusal",
    ]:
        print(f"{outcome}: {counts.get(outcome, 0)}")


if __name__ == "__main__":
    main()
