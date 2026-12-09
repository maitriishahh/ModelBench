# ModelBench — Project Handoff

## 1. Project Overview

**Project:** ModelBench  
**Type:** LLM Evaluation & Comparison Platform  
**Current Stage:** Terminal-based Python MVP  
**Primary Goal:** Evaluate LLM-generated answers using benchmark datasets and compare model performance under different prompt configurations.

ModelBench should help answer questions such as:
- How accurately does an LLM answer benchmark questions?
- How does changing a prompt affect answer quality?
- How do different prompt configurations compare using the same model and dataset?
- What are the latency and token usage differences between experiments?

### Core evaluation metrics

**Answer quality**
- Exact Match (EM)
- Token-level F1

**Performance**
- Average latency
- Input token usage
- Output token usage
- API errors (to be implemented)

The initial experiment focuses on comparing different prompts using the same model and fixed benchmark questions.

---

## 2. Development Environment

- OS: Windows
- IDE: PyCharm
- Python environment: `.venv`
- Package manager: `uv`
- Project location:

`C:\Users\hp\Desktop\PyCharm Projects\ModelBench`

- LLM provider: Google Gemini
- Integration method: OpenAI Python SDK using Gemini's OpenAI-compatible API endpoint.
- Environment variables are stored in `.env`.

Do not introduce paid infrastructure or unnecessary external services.

---

## 3. Current Project Structure

The project currently uses a simple modular structure:

```text
ModelBench/
│
├── main.py
├── csv_loader.py
├── json_loader.py
├── agent.py
├── evaluation.py
│
├── data/
│   ├── mock_dataset2.csv
│   └── squad-dataset.json
│
├── .env
├── pyproject.toml
└── .venv/
```

Preserve the existing structure unless there is a clear technical reason to change it.

### Responsibilities

| File | Responsibility |
|---|---|
| `main.py` | Main execution pipeline and orchestration |
| `csv_loader.py` | CSV ingestion, validation and normalization |
| `json_loader.py` | SQuAD JSON ingestion, validation and normalization |
| `agent.py` | Gemini API integration and answer generation |
| `evaluation.py` | Text normalization, Exact Match and Token F1 |

Keep ingestion, generation, evaluation and orchestration separate.

---

## 4. Dataset Ingestion

Two dataset sources are supported.

### CSV dataset

A small mock dataset is available for local testing.

Required fields:
- `question`
- `context`
- `reference_answer`

### SQuAD JSON dataset

The current benchmark dataset is SQuAD v1.1.

Dataset structure:

```text
data
 └── articles
      └── paragraphs
           ├── context
           └── qas
                ├── id
                ├── question
                └── answers
                     ├── text
                     └── answer_start
```

The JSON loader flattens this nested structure into individual question records.

### Common normalized record format

Both loaders should return records in this format:

```python
{
    "id": "...",
    "question": "...",
    "context": "...",
    "reference_answers": ["...", "..."]
}
```

Important:
- CSV has one reference answer, so it is wrapped in a list.
- SQuAD can contain multiple reference answers.
- Preserve all valid reference answers.
- Validate IDs, questions, contexts and reference answers.
- Detect duplicate IDs.
- Do not send reference answers to the LLM.

### Current ingestion status

Latest execution:

```text
Total extracted questions: 10570
Total records: 10570
Valid records: 10570
Invalid records: 0
```

All 10,570 extracted records passed validation.

---

## 5. Gemini Integration — agent.py

Gemini is integrated through the OpenAI Python SDK.

The existing configuration uses:

```python
from dotenv import load_dotenv
from openai import OpenAI
import os

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)
```

The model is configured through:

```python
os.getenv("GEMINI_MODEL")
```

Do not replace this integration with `google-genai`. The current OpenAI-compatible integration is intentional.

### Agent responsibilities

The agent:
1. Receives a question and context.
2. Constructs the model prompt.
3. Calls Gemini.
4. Measures API-call latency using `time.perf_counter()`.
5. Extracts the generated prediction.
6. Captures token usage when the provider supplies it.
7. Returns the results.

### Current prompt direction

The original prompt instructed Gemini to answer in complete sentences.

This caused low Exact Match scores because SQuAD reference answers are often short phrases.

The prompt was changed to:

```text
You are a question-answering assistant.
Answer the question using only the information in the provided context.
Return only the shortest correct answer, preferably a word or phrase.
Do not include explanations, introductory phrases, or complete sentences.
```

This improved the alignment between generated predictions and reference answers.

### Agent response format

The agent returns:

```python
{
    "prediction": prediction,
    "latency": latency,
    "input_tokens": input_tokens,
    "output_tokens": output_tokens
}
```

Token usage rules:
- Capture `prompt_tokens` and `completion_tokens` when available.
- If usage is unavailable, store `None`.
- Never estimate token usage.
- Do not treat zero as missing.
- Do not make additional API calls to obtain metrics.

Latency should measure the API generation call, not the entire application execution.

---

## 6. Evaluation — evaluation.py

The evaluation module contains pure Python functions.

It should not make API calls or depend on the Gemini client.

### Text normalization

The current normalization logic:
- Converts text to lowercase.
- Removes punctuation.
- Removes articles (`a`, `an`, `the`).
- Normalizes whitespace while preserving spaces between words.

Current implementation:

```python
def normalize_text(text):
    text = text.lower()

    text = "".join(
        char for char in text
        if char not in string.punctuation
    )

    text = re.sub(r"\b(a|an|the)\b", " ", text)

    return " ".join(text.split())
```

**Important bug already fixed:**

Previously, the return statement was:

```python
return "".join(text.split())
```

This removed all spaces, making each prediction appear as one token. Consequently, Token F1 incorrectly returned zero.

The correct implementation is:

```python
return " ".join(text.split())
```

Do not revert this change.

### Exact Match

Exact Match compares the normalized prediction against every normalized reference answer.

- Returns `1` if any reference matches exactly.
- Returns `0` otherwise.

The implementation uses the maximum score across multiple references.

### Token F1

Token F1 uses:
- `Counter`
- Token overlap
- Precision
- Recall
- Harmonic mean of precision and recall

For multiple reference answers, calculate F1 against each answer and return the maximum score.

Formula:

```text
Precision = Common Tokens / Prediction Tokens

Recall = Common Tokens / Reference Tokens

F1 = 2 * Precision * Recall / (Precision + Recall)
```

Return `0.0` when there are no matching tokens, except for the explicitly handled empty-token case.

### Important evaluation rules

- EM and F1 must remain separate metrics.
- Do not change EM to reward partial matches.
- Do not use semantic similarity as a substitute for Exact Match.
- Do not send reference answers to Gemini.
- Calculate metrics using saved predictions and references.

---

## 7. Current Main Execution Pipeline

`main.py` is responsible for orchestration.

The current workflow is:

1. Load SQuAD records using `ingest_json()`.
2. Check that valid records exist.
3. Randomly select five records.
4. Send each question and context to Gemini.
5. Capture the prediction, latency and token usage.
6. Calculate EM and Token F1.
7. Append each result to the results list.
8. Print the final evaluation report.

The result dictionary currently contains:

```python
result = {
    "id": record["id"],
    "question": record["question"],
    "reference_answers": record["reference_answers"],
    "prediction": response["prediction"],
    "latency": response["latency"],
    "input_tokens": response["input_tokens"],
    "output_tokens": response["output_tokens"]
}
```

It also contains:

```python
result["exact_match"] = exact_match(
    result["prediction"],
    result["reference_answers"]
)

result["token_f1"] = token_f1(
    result["prediction"],
    result["reference_answers"]
)
```

All results are appended to:

```python
results = []
```

### Important printing rule

The final report should be printed only once.

Keep these two loops separate:

- Generation and evaluation loop: `for record in sample_records`
- Final reporting loop: `for result in results`

The final report heading must also be outside the generation loop.

The detailed report should display:
- Question ID
- Question
- Reference answers
- Predicted answer
- Exact Match
- Token F1
- Latency
- Input tokens
- Output tokens

---

## 8. Work Completed So Far

The following functionality is implemented:

- [x] Project initialization and Python environment setup.
- [x] CSV dataset ingestion.
- [x] SQuAD JSON ingestion.
- [x] Nested JSON extraction and flattening.
- [x] Dataset validation.
- [x] Common normalized record format.
- [x] Gemini integration through OpenAI SDK.
- [x] Context-based question answering.
- [x] Latency measurement using `time.perf_counter()`.
- [x] Input and output token extraction when available.
- [x] Text normalization.
- [x] Exact Match implementation.
- [x] Token F1 implementation.
- [x] Multiple reference answer handling.
- [x] Random sampling of five records.
- [x] Per-question evaluation results.
- [x] Manual inspection of reference answers and predictions.
- [x] Fixed whitespace normalization bug.
- [x] Updated generation prompt to produce concise answers.

### Latest evaluation status

After changing the generation prompt, the sampled questions returned:

```text
Exact Match: 1
Token F1: 1.0
```

Both metrics reached 1 for the tested answers.

This is an initial successful test, not evidence that the model will achieve perfect scores across the entire dataset.

---

## 9. Current Pending Tasks — Follow This Order

### Task 1: Aggregate evaluation metrics

This is the immediate next task.

Calculate the following from the existing `results` list:

| Metric | Calculation |
|---|---|
| Average EM | Sum of EM / number of records |
| Average Token F1 | Sum of F1 / number of records |
| Average latency | Sum of latency / number of records |
| Total input tokens | Sum of available input token counts |
| Total output tokens | Sum of available output token counts |

Handle missing token usage (`None`) correctly.

Display aggregate metrics after the per-question report.

Do not call Gemini again to calculate these values.

### Task 2: Make experiments repeatable

Currently:

```python
sample_records = random.sample(
    valid_records,
    min(5, len(valid_records))
)
```

This selects different questions every execution.

For fair prompt comparisons:
- Select the benchmark sample once.
- Save the selected records or their IDs.
- Reuse exactly the same questions for every prompt experiment.

Do not independently sample questions for Prompt A and Prompt B.

### Task 3: Prompt A vs Prompt B comparison

Once aggregate metrics work:

- Define Prompt A as the baseline.
- Define Prompt B as the optimized prompt.
- Use the same model.
- Use the same dataset.
- Use the same selected questions.
- Keep generation settings consistent.
- Store each prompt's results separately.
- Compare average EM, average F1 and average latency.

The primary purpose of the experiment is to measure the effect of prompt changes.

### Task 4: Result persistence

After the comparison pipeline works, persist experiment results.

Start with JSON or SQLite.

Store:
- Experiment ID
- Prompt configuration
- Model name
- Dataset name
- Question ID
- Reference answers
- Prediction
- EM
- F1
- Latency
- Input tokens
- Output tokens

SQLite is a suitable local persistence option. Python already includes `sqlite3`; do not install a package named `sqlite`.

### Task 5: Future improvements

Only after the core MVP works:

- API error handling.
- Configurable sample size.
- Full-dataset evaluation.
- More model integrations through a common interface.
- Semantic similarity metrics.
- LLM-as-a-judge evaluation.
- Experiment comparison reports.
- FastAPI backend.
- Streamlit dashboard.

Do not implement these prematurely.

---

## 10. Important Development Constraints

Follow these instructions throughout development:

1. Keep the architecture simple.
2. Prefer Python's standard library where practical.
3. Avoid adding unnecessary frameworks or dependencies.
4. Do not rewrite working files without a clear reason.
5. Inspect the existing implementation before suggesting modifications.
6. Preserve the existing Gemini integration.
7. Keep ingestion, model execution, evaluation and orchestration separate.
8. Never leak reference answers into the model prompt.
9. Never estimate token usage when the API does not provide it.
10. Keep evaluation functions independent of model execution.
11. Use repeatable benchmark samples for comparisons.
12. Do not add paid cloud infrastructure or unnecessary SaaS dependencies.

### How to collaborate with the developer

The developer is learning AI engineering through this project.

- Work incrementally, one task at a time.
- Explain the reasoning behind implementation decisions.
- Do not dump the entire application or rewrite multiple files at once.
- Prefer explaining the approach before providing code.
- When code changes are necessary, keep them focused.
- Identify the exact file and function that need modification.
- Avoid introducing abstractions before they are needed.

---

## 11. Immediate Instruction to OpenCode

Start by inspecting the existing project files:

- `main.py`
- `agent.py`
- `evaluation.py`
- `json_loader.py`
- `csv_loader.py`

Understand the current implementation before making changes.

**Your first task is to implement aggregate evaluation metrics using the existing `results` list.**

Do not modify the ingestion pipeline, Gemini integration or evaluation functions unless an actual issue is identified.

After completing aggregate metrics:
1. Explain the implementation.
2. Show an example of the expected report.
3. Identify the next task without implementing it automatically.

The objective is to finish a reliable terminal-based LLM evaluation MVP before introducing a UI or additional infrastructure.
