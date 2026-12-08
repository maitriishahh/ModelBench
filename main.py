import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI
import os
import json
from jsonschema import validate, ValidationError

load_dotenv()

def agent(question: str, context:str) -> str:
    prompt = "You are a question-answering assistant. Answer the question using only the information provided in the context in complete sentence and do not say based on provided context."
    client = OpenAI(
        api_key=os.getenv("GEMINI_API_KEY"),
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
    )
    messages = [
        {"role": "system", "content": prompt},
    ]

    user_input = f"\nContext:{context}\nQuestion:{question}"
    #print("user_input:",user_input)
    print("\n",question)
    messages.append({"role": "user", "content": user_input})

    response = client.chat.completions.create(
        model=os.getenv("GEMINI_MODEL"),
        messages=messages,
    )
    return response.choices[0].message.content

def main():
    print("Hello from modelbench!\n")

    #for csv
    pd.set_option("display.max_rows", None)
    df = pd.read_csv("data/mock_dataset2.csv")
    print(df)

    #data validation
    required_cols = ["question", "context", "reference_answer"]
    missing_cols = [
        col for col in required_cols
        if col not in df.columns
    ]

    if missing_cols:
        print("Missing columns:",missing_cols)
        return

    if df.empty:
        print("Empty dataset. Upload a dataset.")
        return

    null_values = df[required_cols].isna().any(axis=1)
    empty_values = (df[required_cols].astype("string").apply(lambda col: col.str.strip().eq("")).any(axis=1))

    invalid_mask = null_values | empty_values
    invalid_rows = df[invalid_mask]
    valid_rows = df[~invalid_mask]

    print("\nTotal records:", len(df))
    print("Valid records:", len(valid_rows))
    print("Invalid records:", len(invalid_rows))

    if not invalid_rows.empty:
        print("\nRows containing validation errors:")
        print(invalid_rows)

    if valid_rows.empty:
        print("\nNo valid records available for evaluation.")
        return

    print("\nDataset validation completed.")

    quest = valid_rows[["question","context","reference_answer"]].sample(n=1).iloc[0]
    for i in quest:
        print(i)

    #for json
    with open("data/squad-dataset.json","r",encoding="utf8") as f:
        data = json.load(f)

    if not isinstance(data, dict):
        print("Invalid JSON structure.")
        return

    if "data" not in data:
        print("Missing 'data' key.")
        return

    if not isinstance(data["data"], list) or not data["data"]:
        print("Empty or invalid dataset.")
        return

    article = data["data"][0]
    paragraph = article["paragraphs"][0]
    context = paragraph["context"]
    question_data = paragraph["qas"][0]
    question = question_data["question"]
    reference_answers = question_data["answers"]

    extracted_data = []
    for article in data["data"]:
        for paragraph in article["paragraphs"]:
            context = paragraph["context"]

            for qas in paragraph["qas"]:
                new = {
                    "id": qas["id"],
                    "question": qas["question"],
                    "context": context,
                    "reference_answers": [
                        answer["text"] for answer in qas["answers"]
                    ]
                }
                extracted_data.append(new)
    print("total extracted questions:", len(extracted_data))
    print("extracted data:",extracted_data[0])


    # q = agent(quest["question"], quest["context"])
    # return print("gemini response:",q)

if __name__ == "__main__":
    main()

