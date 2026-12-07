# AGENTS.md

Guidance for coding agents working in this repository.

## What this project is

ModelBench is a small LLM evaluation and comparison platform. It runs a fixed
benchmark dataset through one model with different prompt configurations,
scores the answers, and lets a user compare runs and inspect individual cases.

The authoritative scope is
[`ModelBench_MVP_Project_Specification.md`](ModelBench_MVP_Project_Specification.md).
Read it before making design or scope decisions. It is a one-week MVP, not a
SaaS product: prefer the smallest working implementation.

## Current repository state

This repo is still a scaffold:

- `main.py` is the default `uv init` hello-world entry point.
- `pyproject.toml` currently declares no dependencies.
- There is no application package, database code, dashboard, benchmark data, or
  test suite yet.
- The git repository has no commits.
- `.venv` already uses CPython 3.13 (created by uv).

Do not assume modules or dependencies exist; verify before importing.

## Environment and commands

Use Python 3.13 and `uv` for all environment operations.

```powershell
uv sync                      # install runtime + dev dependencies
uv run python main.py        # run a script
uv run uvicorn app.main:app --reload   # FastAPI (once app/ exists)
uv run streamlit run dashboard/app.py  # Streamlit UI (once it exists)
uv run pytest                # run tests
uv run ruff check .          # lint
```

- Keep `requires-python = ">=3.13,<3.14"` in `pyproject.toml`.
- Add runtime dependencies to `[project].dependencies` and test-only
  dependencies to the `dev` dependency group.
- Ollama is optional; keep it behind an optional extra or an import guard so the
  hosted app does not require it.
- Never commit `.venv/`, `.idea/`, `.ruff_cache/`, `__pycache__/`, `.env`, or the
  SQLite database file. Add a root `.gitignore` before the first commit.

## Intended stack

| Layer            | Choice                                      |
| ---------------- | ------------------------------------------- |
| Language         | Python 3.13                                 |
| Backend          | FastAPI + Uvicorn                           |
| UI               | Streamlit                                   |
| Database         | SQLite                                      |
| ORM              | SQLAlchemy                                  |
| Hosted provider  | Gemini via `google-genai`                   |
| Local provider   | Ollama (optional, not required for the demo)|
| Data handling    | Pandas                                      |
| Testing          | Pytest (+ `httpx` for API tests)            |

Do not add LangGraph, Redis, Celery, Kubernetes, microservices, Terraform,
authentication, or distributed job infrastructure.

## Suggested layout

There is no layout yet. If you need to create one, keep it close to this:

```text
app/
  main.py            # FastAPI app and routes
  db.py              # engine, session, init
  models.py          # SQLAlchemy models
  schemas.py         # Pydantic request/response models
  datasets.py        # bundled loading, CSV/JSON upload, validation
  experiments.py     # experiment creation and sequential execution
  providers/
    base.py          # common adapter interface
    gemini.py        # hosted adapter
    ollama.py        # optional local adapter
  evaluation/
    squad.py         # SQuAD-style normalization, EM, token F1
    similarity.py    # embedding cosine similarity
    judge.py         # fixed LLM judge rubric + parsing
dashboard/
  app.py             # Streamlit UI; talks to FastAPI over HTTP
data/
  squad_subset.json  # fixed 100-200 example SQuAD v1.1 subset
tests/
```

The Streamlit app must not import backend internals directly; it should call the
FastAPI API. Keep provider-specific code behind the adapter interface.

## Domain rules and invariants

These are correctness requirements from the spec, not preferences:

1. **Controlled comparisons.** Compare prompts on the same dataset, model, and
   generation settings. Record the model, prompt, and judge model with each
   experiment.
2. **Fixed benchmark.** Use a documented, reproducible SQuAD v1.1 subset of
   100-200 examples. Store it in the repo; do not fetch it at runtime.
3. **Dataset schema.** Each record has `question`, `reference_answer`, and an
   optional `id`. Reject empty datasets and records missing required fields.
   Accept both CSV and JSON uploads with the same schema.
4. **No invented usage data.** Record latency and input/output tokens only when
   the provider reports them. Show "unavailable" otherwise.
5. **Record failures.** A failed case must be stored with its `error_message`,
   not silently dropped. Aggregates use completed cases and expose counts.
6. **Evaluation definitions.**
   - Exact Match: SQuAD-style normalization (lowercase, remove punctuation and
     articles, normalize whitespace), then exact string match.
   - Token F1: SQuAD-style token overlap with precision, recall, and F1.
   - Semantic similarity: cosine similarity between generated and reference
     embeddings; treat as a separate signal.
   - LLM judge: fixed rubric, structured parseable output, fixed across runs.
     Disclose the judge model, especially if it is the same as the generator.
7. **No opaque aggregate score.** Report EM, F1, similarity, judge score,
   latency, token totals, and success/failure counts separately. Per-example
   results must be inspectable.
8. **Four tables are enough:** `datasets`, `test_cases`, `experiments`,
   `experiment_results`, with the columns listed in the spec.

## API surface

Keep the backend small and limited to the spec:

- `POST /datasets/upload` — upload and validate a dataset
- `GET /datasets` — list datasets
- `POST /experiments/run` — create and execute an experiment
- `GET /experiments/{id}` — experiment details and results
- `GET /experiments/compare` — compare two runs

Do not add an endpoint per dashboard widget.

## Testing expectations

- Tests must not make paid API calls. Mock provider and judge responses.
- Cover valid and invalid datasets, malformed/empty files, provider timeouts,
  rate limits, missing token metadata, and malformed judge output.
- Cover EM normalization (casing, punctuation, articles), partial and zero token
  overlap, empty generated answers, failed-case persistence, aggregate
  calculations, and comparison behavior.
- Run `uv run pytest` before declaring work complete.

## Style

- Follow the existing style once code exists; until then use standard modern
  Python: type hints on public functions, small modules, explicit names.
- Keep configuration in environment variables (for example
  `GEMINI_API_KEY`) loaded from `.env` via `python-dotenv`. Never hardcode keys.
- Use a single configurable SQLite path (for example `modelbench.db`) so tests
  can use a temporary database.
- Prefer straightforward sequential execution over concurrency for the MVP.

## Out of scope

Do not build prompt/dataset version management, multi-tenancy, auth, RAG,
human evaluation, automated regression detection, complex analytics, multiple
judges, or deployment infrastructure. Finish the core run → evaluate → compare
→ inspect workflow first.

## Definition of done

- A bundled benchmark or valid uploaded dataset can be loaded.
- At least two prompts run against the same model and dataset.
- Answers, latency, and available token metadata are persisted.
- EM and token F1 are implemented and tested; similarity is included when the
  embedding setup works.
- Judge scores are included only if reliable, with model and limitations
  disclosed.
- Two runs can be compared and individual examples inspected.
- The README contains setup instructions, methodology, actual benchmark
  results, screenshots, and limitations.

Priority order: repeatable runs → reliable reference-based metrics → comparison
and inspection → similarity/judge scoring → deployment polish.
