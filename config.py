import os
from dotenv import load_dotenv

load_dotenv()

WRITERS = [
    {
        "name":"Gemini 3.8 Flash",
        "provider":"google",
        "model":"gemini-3.8-flash",
        "base_url":"https://generativelanguage.googleapis.com/v1beta/openai/",
        "api_key":"GEMINI_API_KEY",
    },
    {
        "name":"Gemini 3.5 Flash-Lite",
        "provider":"google",
        "model":"gemini-3.5-flash-lite",
        "base_url":"https://generativelanguage.googleapis.com/v1beta/openai/",
        "api_key":"GEMINI_API_KEY",
    },
    {
        "name":"GPT-OSS 120B",
        "provider":"groq",
        "model":"openai/gpt-oss-120b",
        "base_url":"https://api.groq.com/openai/v1",
        "api_key":"GROQ_API_KEY",
    },
    {
        "name":"Qwen 3.8 27B",
        "provider":"groq",
        "model":"qwen/qwen3.8-27b",
        "base_url":"https://api.groq.com/openai/v1",
        "api_key":"GROQ_API_KEY",
    },
]

JUDGE = {
    "name":"DeepSeek",
    "provider":"deepseek",
    "model":"deepseek-flash",
    "base_url": "https://api.deepseek.com",
    "api_key": "DEEPSEEK_API_KEY",
}

GENERATION_SETTINGS = {
    "temperature": 0,
    "max_tokens":800,
}

def get_api_key(model_config):
    env_var = model_config["api_key"]
    api_key = os.environ.get(env_var)

    if not api_key:
        raise ValueError(f"Missing environment variable: {env_var}")
    return api_key