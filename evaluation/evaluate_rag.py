
import json
import csv
import time
import re
import requests
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

API_URL = "http://127.0.0.1:8000/api/chat"

DATASET_PATH = BASE_DIR / "test_dataset.json"
RESULTS_PATH = BASE_DIR / "evaluation_results.csv"
REPORT_PATH = BASE_DIR / "evaluation_report.json"


def check_keywords(answer, keywords):
    answer = answer.lower()

    synonyms = {
        "report": ["report", "notify", "inform"],
        "refund": ["refund", "reversal", "money back"],
        "personal": [
            "personal",
            "confidential",
            "sensitive"
        ],
        "complaint": ["complaint", "grievance"],
        "never": ["never", "do not", "should not"],
        "links": ["links", "urls"]
    }

    for keyword in keywords:
        keyword = keyword.lower()
        alternatives = synonyms.get(keyword, [keyword])

        if not any(word in answer for word in alternatives):
            return False

    return True


def check_numeric_value(answer, expected):
    clean_answer = answer.replace(",", "")

    numbers = re.findall(
        r"\d+(?:\.\d+)?", clean_answer
    )

    return any(
        abs(float(number) - expected) <= 0.10
        for number in numbers
    )


def evaluate():
    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        dataset = json.load(file)

    results = []

    print("\n" + "=" * 60)
    print("FINORA AI - PERFORMANCE EVALUATION")
    print("=" * 60)

    for test in dataset:
        question = test["question"]

        print(f"\nTesting Question {test['id']}")
        print(question)

        start_time = time.perf_counter()

        try:
            response = requests.post(
                API_URL,
                json={"question": question},
                timeout=180
            )

            response.raise_for_status()
            data = response.json()

            response_time = round(
                time.perf_counter() - start_time, 2
            )

            answer = data.get("answer", "")
            route = data.get("route", "")
            sources = data.get("sources") or []

            route_correct = (
                route == test["expected_route"]
            )

            if "expected_value" in test:
                answer_correct = check_numeric_value(
                    answer,
                    test["expected_value"]
                )

            elif "expected_keywords" in test:
                answer_correct = check_keywords(
                    answer,
                    test["expected_keywords"]
                )

            else:
                answer_correct = (
                    route_correct
                    and data.get("answer_type") == "out_of_scope"
                )

            results.append({
                "id": test["id"],
                "category": test["category"],
                "question": question,
                "answer": answer,
                "expected_route": test["expected_route"],
                "actual_route": route,
                "route_correct": route_correct,
                "answer_check_passed": answer_correct,
                "response_time": response_time,
                "source_count": len(sources),
                "sources": json.dumps(
                    sources, ensure_ascii=False
                ),
                "verified": data.get("verified", False),
                "status": "SUCCESS",
                "error": ""
            })

            print("Answer Check:",
                  "PASS" if answer_correct else "FAIL")

            print("Route Check:",
                  "PASS" if route_correct else "FAIL")

            print(f"Response Time: {response_time} seconds")
            print(f"Sources: {len(sources)}")

        except Exception as error:
            print(f"ERROR: {error}")

            results.append({
                "id": test["id"],
                "category": test["category"],
                "question": question,
                "answer": "",
                "expected_route": test["expected_route"],
                "actual_route": "",
                "route_correct": False,
                "answer_check_passed": False,
                "response_time": round(
                    time.perf_counter() - start_time, 2
                ),
                "source_count": 0,
                "sources": "[]",
                "verified": False,
                "status": "ERROR",
                "error": str(error)
            })

        time.sleep(10)

    total = len(results)

    if total == 0:
        print("No test questions found.")
        return

    correct_answers = sum(
        r["answer_check_passed"] for r in results
    )

    correct_routes = sum(
        r["route_correct"] for r in results
    )

    successful = [
        r for r in results if r["status"] == "SUCCESS"
    ]

    calculator_tests = [
        r for r in results
        if r["category"] == "calculator"
    ]

    rag_tests = [
        r for r in results
        if r["expected_route"] == "rag"
    ]

    calculator_correct = sum(
        r["answer_check_passed"]
        for r in calculator_tests
    )

    rag_with_sources = sum(
        r["source_count"] > 0
        for r in rag_tests
    )

    report = {
        "project": "Finora AI",
        "total_questions": total,
        "successful_requests": len(successful),
        "failed_requests": total - len(successful),

        "answer_check_pass_rate": round(
            correct_answers / total * 100, 2
        ),

        "routing_accuracy": round(
            correct_routes / total * 100, 2
        ),

        "calculator_check_pass_rate": round(
            calculator_correct /
            max(len(calculator_tests), 1) * 100, 2
        ),

        "rag_source_coverage": round(
            rag_with_sources /
            max(len(rag_tests), 1) * 100, 2
        ),

        "average_response_time_seconds": round(
            sum(r["response_time"] for r in successful)
            / max(len(successful), 1), 2
        )
    }

    with open(
        RESULTS_PATH, "w",
        newline="", encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=results[0].keys()
        )

        writer.writeheader()
        writer.writerows(results)

    with open(
        REPORT_PATH, "w", encoding="utf-8"
    ) as file:

        json.dump(report, file, indent=4)

    print("\n" + "=" * 60)
    print("FINAL EVALUATION REPORT")
    print("=" * 60)

    print(json.dumps(report, indent=4))

    print("\nResults saved successfully!")
    print(f"CSV: {RESULTS_PATH}")
    print(f"JSON: {REPORT_PATH}")


if __name__ == "__main__":
    evaluate()
