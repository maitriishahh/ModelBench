from dotenv import load_dotenv
from openai import OpenAI
import os
import time

load_dotenv()

def agent(question: str, context:str, prompt:str, model:str) -> dict:
    prompt_a = (
        "You are a question-answering assistant. "
        "Answer the question using only the information in the provided context. "
        "Explain your answer in a complete sentence. "
    )

    prompt_b = (
        "You are a question-answering assistant. "
        "Answer the question using only the information in the provided context. "
        "Return only the shortest correct answer, preferably a word or phrase. "
    )
    client = OpenAI(
        api_key=os.getenv("GEMINI_API_KEY"),
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
    )
    messages = [
        {"role": "system", "content": prompt},
    ]

    user_input = f"\nContext:{context}\nQuestion:{question}"
    messages.append({"role": "user", "content": user_input})

    start_time = time.perf_counter()

    response = client.chat.completions.create(
        model=model,
        messages=messages,
    )

    latency = time.perf_counter() - start_time
    prediction = response.choices[0].message.content
    usage = response.usage

    input_tokens = None
    output_tokens = None

    if usage is not None:
        input_tokens = getattr(usage,"prompt_tokens",None)
        output_tokens = getattr(usage,"completion_tokens",None)
    # print(f"Latency: {latency:.4f} seconds")
    # print("Input tokens:", input_tokens if input_tokens is not None else "0.0")
    # print("Output tokens:", output_tokens if output_tokens is not None else "0.0")

    return {
        "prediction": prediction,
        "latency": latency,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
    }