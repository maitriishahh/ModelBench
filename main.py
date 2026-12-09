from csv_loader import ingest_csv
from json_loader import ingest_json
from agent import agent
from evaluation import exact_match, token_f1, normalize_text
import random

def main():
    print("Hello from modelbench!\n")

    valid_records = ingest_json()

    if not valid_records:
        print("No valid records found.")
        return

    sample_records = random.sample(valid_records, min(2, len(valid_records)))

    results = []
    for record in sample_records:
        response = agent(record["question"], record["context"])

        result = {
            "id": record["id"],
            "question": record["question"],
            "reference_answers": record["reference_answers"],
            "prediction": response["prediction"],
            "latency": response["latency"],
            "input_tokens": response["input_tokens"],
            "output_tokens": response["output_tokens"],
        }

        result["exact_match"] = exact_match(result["prediction"], result["reference_answers"])

        result["token_f1"] = token_f1(result["prediction"], result["reference_answers"])

        results.append(result)
        print("\nModelBench Evaluation Results")
        print("-----------------------------")

    for result in results:
        print("\nQuestion ID:", result["id"])
        print("Question:", result["question"])
        print("Reference Answers:", result["reference_answers"])
        print("Predicted Answer:", result["prediction"])
        print("Exact Match:", result["exact_match"])
        print("Token F1:", round(result["token_f1"], 4))
        print("Latency:", round(result["latency"], 4), "seconds")
        print("Input tokens:", result["input_tokens"] if result["input_tokens"] is not None else "0.0")
        print("Output tokens:", result["output_tokens"] if result["output_tokens"] is not None else "0.0")

if __name__ == "__main__":
    print("\nEvaluation Function Test")

    prediction = "Denver scored with a 33-yard field goal."
    references = ["field goal", "field goal"]

    print("Normalized prediction:", normalize_text(prediction))
    print("Exact Match:", exact_match(prediction, references))
    print("Token F1:", token_f1(prediction, references))
    main()

