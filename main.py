from csv_loader import ingest_csv
from json_loader import ingest_json
from agent import agent
from evaluation import exact_match, token_f1, normalize_text
import random
import json
from pathlib import Path
import os

PROMPT_A = """You are a question-answering assistant.
Answer the question using the provided context.
Explain your answer in a complete sentence."""

PROMPT_B = """You are a question-answering assistant.
Answer the question using only the information in the provided context.
Return only the shortest correct answer, preferably a word or phrase."""

def get_fixed_samples(valid_records, sample_size=2):
    sample_file = Path(__file__).parent / "data" / "fixed_sample_ids.json"
    if sample_file.exists():
        with open(sample_file, "r", encoding="utf-8") as f:
            fixed_ids = json.load(f)
    else:
        sample_records = random.sample(valid_records, min(sample_size, len(valid_records)))
        fixed_ids = [record["id"] for record in sample_records]

        with open(sample_file, "w", encoding="utf-8") as f:
            json.dump(fixed_ids, f, indent=4)

    records_by_id = {
        record["id"]: record for record in valid_records
    }

    missing_ids = [
        record_id
        for record_id in fixed_ids
        if record_id not in records_by_id
    ]
    if missing_ids:
        raise ValueError(f"Fixed sample IDs not found in dataset: {missing_ids}")
    return [records_by_id[record_id] for record_id in fixed_ids]


def run_experiment(records, prompt, model):
    if not records:
        raise ValueError("Cannot run an experiment with no records.")

    results = []

    for record in records:
        response = agent(
            record["question"],
            record["context"],
            prompt,
            model
        )

        result = {
            "id": record["id"],
            "question": record["question"],
            "reference_answers": record["reference_answers"],
            "prediction": response["prediction"],
            "latency": response["latency"],
            "input_tokens": response["input_tokens"],
            "output_tokens": response["output_tokens"],
        }

        result["exact_match"] = exact_match(
            result["prediction"],
            result["reference_answers"]
        )

        result["token_f1"] = token_f1(
            result["prediction"],
            result["reference_answers"]
        )

        results.append(result)

    total_records = len(results)

    aggregate = {
        "average_exact_match": sum(
            result["exact_match"] for result in results
        ) / total_records,

        "average_token_f1": sum(
            result["token_f1"] for result in results
        ) / total_records,

        "average_latency": sum(
            result["latency"] for result in results
        ) / total_records,

        "total_input_tokens": (
            sum(result["input_tokens"] for result in results)
            if all(result["input_tokens"] is not None for result in results)
            else None
        ),

        "total_output_tokens": (
            sum(result["output_tokens"] for result in results)
            if all(result["output_tokens"] is not None for result in results)
            else None
        )
    }

    return results, aggregate


def experiment_results(name, results):
    print(f"\n{name} RESULTS:")
    print("-----------------------------")

    for result in results:
        print("\nQuestion ID:", result["id"])
        print("Question:", result["question"])
        print("Reference Answers:", result["reference_answers"])
        print("Predicted Answer:", result["prediction"])
        print("Exact Match:", result["exact_match"])
        print("Token F1:", round(result["token_f1"], 4))
        print("Latency:", round(result["latency"], 4), "seconds")
        print("Input tokens:", result["input_tokens"] if result["input_tokens"] is not None else "Unavailable")
        print("Output tokens:", result["output_tokens"] if result["output_tokens"] is not None else "Unavailable")


def main():
    print("Hello from modelbench!\n")

    valid_records = ingest_json()

    if not valid_records:
        print("No valid records found.")
        return

    sample_records = get_fixed_samples(valid_records)

    model = os.getenv("GEMINI_MODEL")
    if not model:
        raise ValueError("GEMINI_MODEL is not configured.")

    print("\nFixed Question IDs:")
    for record in sample_records:
        print(record["id"])

    print("\nRunning Prompt A...")
    results_a, aggregate_a = run_experiment(
        sample_records,
        PROMPT_A,
        model
    )

    print("\nRunning Prompt B...")
    results_b, aggregate_b = run_experiment(
        sample_records,
        PROMPT_B,
        model
    )
    experiment_results("Prompt A", results_a)
    experiment_results("Prompt B", results_b)

    print("\nPROMPT COMPARISON")
    print("=" * 65)

    print(f"{'Metric':<25} {'Prompt A':>18} {'Prompt B':>18}")
    print("-" * 65)

    metrics = [
        ("Average Exact Match", "average_exact_match"),
        ("Average Token F1", "average_token_f1"),
        ("Average Latency", "average_latency"),
        ("Total Input Tokens", "total_input_tokens"),
        ("Total Output Tokens", "total_output_tokens")
    ]

    for label, key in metrics:

        value_a = aggregate_a[key]
        value_b = aggregate_b[key]

        if value_a is None:
            value_a = "Unavailable"
        elif isinstance(value_a, float):
            value_a = f"{value_a:.4f}"

        if value_b is None:
            value_b = "Unavailable"
        elif isinstance(value_b, float):
            value_b = f"{value_b:.4f}"

        print(f"{label:<25} {str(value_a):>18} {str(value_b):>18}")
    return

if __name__ == "__main__":
    main()