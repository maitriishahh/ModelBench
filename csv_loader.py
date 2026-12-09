import pandas as pd

def ingest_csv():
    df = pd.read_csv("data/mock_dataset2.csv")

    required_cols = ["question", "context", "reference_answer"]

    missing_cols = [
        col for col in required_cols
        if col not in df.columns
    ]

    if missing_cols:
        print("Missing columns:", missing_cols)
        return

    if df.empty:
        print("Empty dataset. Upload a dataset.")
        return

    valid_records = []
    invalid_records = []

    for index, row in df.iterrows():
        errors = []

        for field in required_cols:
            value = row[field]

            if pd.isna(value):
                errors.append(f"Missing {field}")
            elif not str(value).strip():
                errors.append(f"Empty {field}")

        record = {
            "id": str(index+1),
            "question": row["question"],
            "context": row["context"],
            "reference_answers": [row["reference_answer"]]
        }

        if errors:
            invalid_records.append({
                "row": index + 1,
                "record": record,
                "errors": errors
            })
        else:
            valid_records.append(record)

    print("\nDataset Validation Report")
    print("-------------------------")
    print("Total records:", len(df))
    print("Valid records:", len(valid_records))
    print("Invalid records:", len(invalid_records))

    for record in invalid_records:
        print("\nInvalid row:", record["row"])
        print("Errors:", record["errors"])

    if not valid_records:
        print("\nNo valid records available for evaluation.")
        return

    print("\nDataset validation completed.")

    # quest = pd.DataFrame(valid_records).sample(n=1).iloc[0]
    #
    # print("\nSelected question:", quest["question"])
    # print("Context:", quest["context"])
    # print("Reference answer:", quest["reference_answer"])

    return valid_records