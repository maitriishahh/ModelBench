from openai import OpenAI
import time

from config import get_api_key, GENERATION_SETTINGS

def agent(prompt:str, model_config:dict) -> dict:
    client = OpenAI(
        api_key=get_api_key(model_config),
        base_url=model_config["base_url"],
    )

    start_time = time.perf_counter()

    response = client.chat.completions.create(
        model = model_config["model"],
        messages = [
            {"role":"user", "content":prompt}
        ],
        temperature = GENERATION_SETTINGS["temperature"],
        max_tokens = GENERATION_SETTINGS["max_tokens"],
    )

    latency = time.perf_counter() - start_time

    raw_text = response.choices[0].message.content

    input_tokens = None
    output_tokens = None

    if response.usage is not None:
        input_tokens = getattr(response.usage,"prompt_tokens",None)
        output_tokens = getattr(response.usage,"completion_tokens",None)

    if raw_text is None or not raw_text.strip():
        raise ValueError("Provider returned an empty response.")

    return{
        "raw_text":raw_text,
        "latency":latency,
        "input_tokens":input_tokens,
        "output_tokens":output_tokens,
    }