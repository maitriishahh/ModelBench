import json
import random

def ingest_json():
    try:
        with open("data/squad-dataset.json", "r", encoding="utf8") as f:
            data = json.load(f)
    except FileNotFoundError:
        print("Dataset file not found.")
        return
    except json.JSONDecodeError:
        print("Invalid JSON file.")
        return

    if not isinstance(data, dict):
        print("Invalid JSON structure.")
        return

    if "data" not in data:
        print("Missing 'data' key.")
        return

    if not isinstance(data["data"], list) or not data["data"]:
        print("Empty or invalid dataset.")
        return

    extracted_data = []

    for article in data["data"]:
        if not isinstance(article, dict):
            continue

        for paragraph in article.get("paragraphs", []):
            if not isinstance(paragraph, dict):
                continue

            context = paragraph.get("context")

            for qas in paragraph.get("qas", []):
                if not isinstance(qas, dict):
                    continue

                new = {
                    "id": qas.get("id"),
                    "question": qas.get("question"),
                    "context": context,
                    "reference_answers": [
                        answer.get("text")
                        for answer in qas.get("answers", [])
                        if isinstance(answer, dict)
                    ]
                }

                extracted_data.append(new)

    print("\nTotal extracted questions:", len(extracted_data))

    if not extracted_data:
        print("No question records found.")
        return

    valid_records = []
    invalid_records = []
    seen_ids = set()

    for row in extracted_data:
        errors = []

        if not isinstance(row["id"], str) or not row["id"].strip():
            errors.append("Missing or invalid question ID")

        for field in ["question", "context"]:
            if not isinstance(row[field], str) or not row[field].strip():
                errors.append(f"Missing or invalid {field}")

        answers = row["reference_answers"]

        if not isinstance(answers, list) or not answers:
            errors.append("Missing or invalid reference answers")
        elif any(
            not isinstance(answer, str) or not answer.strip()
            for answer in answers
        ):
            errors.append("Empty or invalid reference answer")

        question_id = row["id"]

        if isinstance(question_id, str) and question_id.strip():
            if question_id in seen_ids:
                errors.append("Duplicate question ID")
            else:
                seen_ids.add(question_id)

        if errors:
            invalid_records.append({
                "record": row,
                "errors": errors
            })
        else:
            valid_records.append(row)

    print("\nDataset Validation Report")
    print("-------------------------")
    print("Total records:", len(extracted_data))
    print("Valid records:", len(valid_records))
    print("Invalid records:", len(invalid_records))

    for record in invalid_records:
        print("\nInvalid record ID:", record["record"]["id"])
        print("Errors:", record["errors"])

    if not valid_records:
        print("\nNo valid records available for evaluation.")
        return

    print("\nDataset validation completed.")

    # quest = random.choice(valid_records)
    #
    # print("\nSelected question ID:", quest["id"])
    # print("Question:", quest["question"])
    # print("Context:", quest["context"])
    # print("Reference answers:", quest["reference_answers"])

    return valid_records


