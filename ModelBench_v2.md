# ModelBench --- LLM Evaluation & Comparison Platform

## 1. Project Overview

**ModelBench** is a lightweight platform for running repeatable
evaluations of LLMs and prompt configurations against a fixed benchmark
dataset.

It helps answer a practical AI engineering question: **when a model or
prompt changes, does the quality of its answers actually improve, and
what does that improvement cost in latency and tokens?**

The project focuses on evaluation, experimentation, and reliable
measurement---not building another chatbot.

**Time limit:** Build a useful MVP in approximately one week. Keep the
architecture small and avoid turning this into a SaaS product.

### Problem Statement

Connecting an LLM to an application is relatively straightforward.
Measuring whether its outputs are consistently useful and correct is
harder.

ModelBench runs the same questions through controlled configurations,
evaluates the answers using clearly defined methods, and makes the
results inspectable and comparable.

### Primary Goals

-   Run repeatable experiments on the same benchmark examples.
-   Compare prompt configurations while keeping the model and dataset
    fixed.
-   Evaluate outputs using reference-based metrics and a clearly
    disclosed judge rubric.
-   Measure latency and record token usage when the provider exposes it.
-   Inspect individual examples, including failures and cases where
    prompts differ.

------------------------------------------------------------------------

## 2. Benchmark and Experiment Design

### Dataset: SQuAD v1.1 subset

Use a fixed subset of **100--200 examples from SQuAD v1.1** (Stanford
Question Answering Dataset). SQuAD v1.1 is an extractive
question-answering dataset with answerable questions and reference
answer spans, making it a manageable starting point for a one-week
project.

Dataset: https://rajpurkar.github.io/SQuAD-explorer/

Keep the benchmark subset fixed across experiments so comparisons are
meaningful. Store the selected examples in the project's supported CSV
or JSON format. The app should also accept user-uploaded CSV/JSON files
that follow the same schema.

Each record should contain:
- `question`
- `context` (the passage the model should use)
- `reference_answer`
- Optional `id`

Do not spend project time building a dataset discovery or curation
system. Use a documented, reproducible subset.

### Small Mock Dataset for Initial Testing

Before using the SQuAD subset or connecting a real model, test your pipeline with a tiny synthetic dataset. This helps debug file loading, validation, prompt construction, persistence, and evaluation without waiting for API calls.

Download the ready-to-use file: [ModelBench_mock_dataset.csv](sandbox:/mnt/data/ModelBench_mock_dataset.csv)

It contains 8 simple question-answer examples with these columns: `id`, `question`, `context`, and `reference_answer`. Use it for local tests and manual debugging only. It is intentionally small and synthetic; **do not use it as your portfolio benchmark or report its scores as meaningful model performance**. Once your workflow is stable, switch to the fixed SQuAD v1.1 subset.

Sample row:

```csv
id,question,context,reference_answer
mock_001,What is the capital of France?,"France is a country in Western Europe. Its capital and largest city is Paris.",Paris
```


### Main Experiment: Same Model, Different Prompts

The primary comparison should hold the model and dataset constant and
vary only the prompt.

For example: 1. **Prompt A --- Basic:** Ask the model to answer the
question directly. 2. **Prompt B --- Structured:** Give a clear
instruction to answer using the supplied context and avoid unsupported
details. 3. **Prompt C --- Constrained (optional):** Use the same
structured instruction and ask for a concise answer.

Run all prompts against the same benchmark subset using the same model.
This makes it easier to attribute observed differences to the prompt
rather than to a change in provider or dataset.

Start with one hosted model provider (for example, Gemini). A second
provider or local Ollama adapter is optional if the core workflow is
finished early. Do not make a Gemini-versus-Ollama comparison the
central project claim.

**Keep the experiment controlled:** use the same examples, model
version, generation settings where configurable, and evaluation
methodology across prompt runs. Record the configuration used for each
run.

------------------------------------------------------------------------

## 3. Core User Workflow

1.  Load the bundled SQuAD v1.1 subset or upload a CSV/JSON dataset.
2.  Select the configured model.
3.  Choose or enter a prompt configuration.
4.  Run the same test cases.
5.  Store each generated answer, latency, provider usage metadata, and
    any error.
6.  Evaluate the answers.
7.  Compare two experiment runs.
8.  Inspect individual questions, reference answers, generated answers,
    and scores.

### MVP Features

#### Dataset handling

-   Load the bundled benchmark subset.
-   Support CSV and JSON upload.
-   Validate required fields and reject malformed or empty datasets.
-   Display the number of valid test cases.

#### Model execution

-   Implement one common model adapter interface.
-   Integrate one hosted model provider first.
-   Capture the model/provider identifier, generated answer, latency,
    errors, and token usage when available.
-   Add Ollama only as an optional local provider; it is not required
    for the hosted demo.

#### Prompt experiments

-   Allow users to enter and run different prompt configurations.
-   Store the prompt and model configuration with each experiment.
-   Compare two runs on the same dataset.
-   No full prompt version-management system is required.

#### Results dashboard

-   Show the number of completed and failed test cases.
-   Show aggregate evaluation metrics, average latency, and token usage
    where available.
-   Compare two experiment runs.
-   Allow inspection of individual outputs and scores.

------------------------------------------------------------------------

## 4. Evaluation Methodology

Evaluation is the central engineering component. Clearly explain what
each metric measures and what it cannot establish.

### 4.1 Exact Match (EM)

Use normalized Exact Match for short extractive answers. It checks
whether the generated answer matches a reference answer after the
standard SQuAD-style normalization (lowercasing, removing punctuation
and articles, and normalizing whitespace).

Report the proportion of examples whose normalized answer matches. Exact
Match is strict: a valid paraphrase can still receive zero.

Use the official SQuAD evaluation approach or implement its
normalization faithfully and test it against known examples. State which
implementation is used.

### 4.2 Token-level F1

Calculate token overlap between the generated answer and reference
answer using precision, recall, and F1. Use the standard SQuAD-style
token normalization.

Token F1 gives partial credit when an answer overlaps with the reference
but is not an exact match. It is still a lexical-overlap metric, not a
complete measure of factual correctness.

### 4.3 Semantic Similarity

Use an embedding model to encode the generated answer and reference
answer, then calculate cosine similarity.

This can help identify answers that express similar meaning with
different wording. Treat it as a separate similarity signal---not proof
that an answer is factually correct.

### 4.4 LLM-as-a-Judge

Use a fixed rubric to assess whether the generated answer addresses the
question and is supported by the reference answer. Ask the evaluator to
return structured output, such as: - A relevance/support score on a
defined scale. - A short explanation. - A parseable result.

Keep the judge prompt and rubric identical across experiment runs.
Record the judge model and version/configuration when available.

**Judge-bias precautions:** - Prefer a judge model different from the
generator when practical. - If the same model/provider is used for
generation and judging, disclose this clearly in the README and
results. - Do not treat judge scores as ground truth. LLM judges can be
inconsistent and may favor particular answer styles. - Keep
reference-based EM and token F1 visible alongside judge scores.

For the one-week MVP, the judge is a complementary evaluation signal,
not a reason to add a complex evaluation framework.

### 4.5 Performance Metrics

Measure: - Average response latency. - Input and output token counts
when the provider exposes them. - Successful and failed test-case
counts.

If token usage is unavailable, show it as unavailable. Do not estimate
or invent provider usage.

### 4.6 Reporting Results

For each experiment, report: - Exact Match. - Average token-level F1. -
Average semantic similarity. - Average judge score, if the judge ran
successfully. - Average latency. - Token totals, when available. -
Completed and failed case counts.

Show per-example results so aggregate scores can be inspected. Do not
combine all metrics into one opaque "overall accuracy" score.

### Evaluation Limitations

-   EM is strict and can penalize valid paraphrases.
-   Token F1 measures word overlap, not full factual correctness.
-   Semantic similarity is not a correctness guarantee.
-   LLM-as-a-judge can be inconsistent or biased.
-   Results depend on the benchmark subset, model version, prompt,
    generation settings, and evaluator.
-   Provider token metadata may not be available or comparable across
    providers.

Document these limitations rather than presenting scores as absolute
truth.

------------------------------------------------------------------------

## 5. Simplified System Architecture

``` text
                 Streamlit UI
                      |
                      v
                FastAPI Backend
                      |
        +-------------+-------------+
        |             |             |
        v             v             v
    Dataset       Experiment    Evaluation
    Handling      Execution      Engine
                      |
               Common Model
                 Interface
                      |
                      v
              Hosted LLM Provider
               (Gemini initially)
                      |
                      v
                Model Outputs
                      |
                      v
             Evaluation + Metrics
                      |
                      v
                  SQLite
                      |
                      v
              Results Dashboard
```

### Component Responsibilities

**Streamlit** - Dataset selection and upload. - Model and prompt
selection. - Starting experiments. - Viewing aggregate metrics and
comparisons. - Inspecting individual responses.

**FastAPI** - Dataset validation and storage. - Experiment creation and
retrieval. - Model execution orchestration. - Evaluation
orchestration. - Result persistence.

**Model adapter** - Hides provider-specific request/response formats. -
Returns a normalized answer and available usage metadata. - Keeps the
experiment code independent of provider details.

**Evaluation engine** - Calculates Exact Match and token F1. -
Calculates semantic similarity. - Runs the fixed LLM judge rubric. -
Aggregates metrics.

**Database** - Stores datasets, test cases, experiments, and experiment
results.

------------------------------------------------------------------------

## 6. Database Design

Use **SQLite** for the one-week MVP. Four tables are sufficient; do not
add infrastructure or tables without a concrete need.

### `datasets`

-   `id`
-   `name`
-   `file_name`
-   `created_at`

### `test_cases`

-   `id`
-   `dataset_id`
-   `question`
-   `reference_answer`

### `experiments`

-   `id`
-   `dataset_id`
-   `model_name`
-   `prompt`
-   `judge_model` (nullable)
-   `status`
-   `created_at`

### `experiment_results`

-   `id`
-   `experiment_id`
-   `test_case_id`
-   `generated_answer`
-   `exact_match`
-   `token_f1`
-   `similarity_score`
-   `judge_score` (nullable)
-   `judge_explanation` (nullable)
-   `latency`
-   `input_tokens` (nullable)
-   `output_tokens` (nullable)
-   `error_message` (nullable)

Keep the schema practical. SQLite is enough; PostgreSQL is not required
for this project.

------------------------------------------------------------------------

## 7. Minimal API Design

Keep the backend API small:

  Method   Endpoint                 Purpose
  -------- ------------------------ -----------------------------------------
  POST     `/datasets/upload`       Upload and validate a dataset
  GET      `/datasets`              List available datasets
  POST     `/experiments/run`       Create and execute an experiment
  GET      `/experiments/{id}`      Retrieve experiment details and results
  GET      `/experiments/compare`   Compare two experiment runs

These are the intended core operations, not a requirement to build a
large API framework. Do not create separate endpoints for every
dashboard interaction.

------------------------------------------------------------------------

## 8. Recommended Technology Stack

  -----------------------------------------------------------------------
  Layer                               Technology
  ----------------------------------- -----------------------------------
  Language                            Python

  Backend                             FastAPI

  UI                                  Streamlit

  Database                            SQLite

  ORM                                 SQLAlchemy

  Initial model provider              Gemini or another accessible hosted
                                      provider

  Optional local provider             Ollama

  Evaluation                          Custom Python evaluators

  Embeddings                          A suitable local or accessible
                                      embedding model

  Data handling                       Pandas

  Testing                             Pytest

  Containerization                    Docker (optional if time is short)
  -----------------------------------------------------------------------

### Keep the Stack Deliberately Small

Do not add LangGraph, Redis, Celery, Kubernetes, microservices,
Terraform, complex authentication, or distributed job infrastructure. A
simple sequential experiment runner is enough for this MVP.

Use a hosted model for a public demo. Ollama runs locally and should be
treated as a local development option, not as a dependency for a hosted
Streamlit deployment.

------------------------------------------------------------------------

## 9. One-Week Implementation Plan

### Day 1 --- Foundation and Benchmark

-   Set up the FastAPI and Streamlit projects.
-   Configure SQLite and the four database models.
-   Prepare a reproducible 100--200 example SQuAD v1.1 subset.
-   Finalize the dataset schema and validation rules.

**Deliverable:** Application skeleton, database connectivity, and fixed
benchmark data.

### Day 2 --- Model Adapter and Prompt Runs

-   Implement the common model adapter interface.
-   Integrate one hosted model provider.
-   Add the basic and structured prompt configurations.
-   Capture answers, latency, errors, and available token metadata.

**Deliverable:** The same question can be run through the selected model
with different prompts.

### Day 3 --- Dataset and Experiment Execution

-   Implement bundled dataset loading and CSV/JSON upload.
-   Validate dataset records.
-   Implement experiment creation and sequential execution.
-   Persist generated answers and execution information.

**Deliverable:** A complete benchmark run is stored and can be
retrieved.

### Day 4 --- Evaluation

-   Implement SQuAD-style Exact Match.
-   Implement SQuAD-style token F1.
-   Add semantic similarity.
-   Add the fixed LLM judge rubric if time and provider access allow.
-   Handle evaluator errors and missing scores.

**Deliverable:** Each experiment has per-example and aggregate
evaluation results.

### Day 5 --- Dashboard and Comparison

-   Display experiment metrics.
-   Compare two prompt runs on the same dataset.
-   Show latency and available token usage.
-   Add an individual-response inspection view.

**Deliverable:** A usable interface for running and comparing
experiments.

### Day 6 --- Testing and Reliability

-   Test valid and invalid datasets.
-   Test provider timeouts, rate limits, and errors.
-   Test evaluator failures and malformed judge output.
-   Verify persistence and comparison calculations.
-   Use mocked provider responses for automated tests.

**Deliverable:** A tested MVP with known limitations.

### Day 7 --- README, Evidence, and Demo

-   Write the project README.
-   Add a simple architecture diagram.
-   Include screenshots of the app.
-   Document the benchmark subset and evaluation methodology.
-   Run the benchmark and record the actual results.
-   Write a short findings section describing what changed between
    prompts, including any trade-offs.
-   Deploy the Streamlit demo with a hosted model only if time permits.

**Deliverable:** A portfolio-ready repository with reproducible
evidence.

**Important:** A live demo is useful but must not block completion. If
deployment is unreliable or takes too long, provide screenshots, setup
instructions, and reproducible benchmark results in the README. Do not
claim results until the benchmark has actually been run.

------------------------------------------------------------------------

## 10. Testing Strategy

### Dataset

-   Valid CSV and JSON.
-   Missing required fields.
-   Empty dataset.
-   Malformed file and invalid records.

### Model integration

-   Successful response.
-   Timeout.
-   Rate limit or provider error.
-   Missing token metadata.
-   Provider response parsing.

Use mocks for automated tests so the test suite does not require paid
API calls.

### Evaluation

-   Exact normalized match.
-   Valid answer with different casing or punctuation.
-   Partial token overlap.
-   No token overlap.
-   Semantically similar wording.
-   Empty generated answer.
-   Invalid or unavailable judge output.

### Experiment execution

-   Results are associated with the correct test cases.
-   Failed cases are recorded rather than silently dropped.
-   Aggregate metrics use the expected completed cases.
-   Comparisons use the same benchmark examples and clearly show missing
    results.

------------------------------------------------------------------------

## 11. README and Portfolio Evidence

The README is part of the project, not an afterthought. Include:

1.  **Problem and purpose:** what ModelBench evaluates.
2.  **Features:** dataset runs, prompt comparison, evaluation, latency,
    and result inspection.
3.  **Architecture:** one clear diagram.
4.  **Setup:** environment variables, installation, and run
    instructions.
5.  **Benchmark:** SQuAD v1.1 version, subset size, and how the subset
    was selected.
6.  **Methodology:** definitions of EM, token F1, semantic similarity,
    and the judge rubric.
7.  **Results:** an actual comparison table for the prompt runs,
    populated only after execution.
8.  **Findings:** what improved, what regressed, and any latency/token
    trade-offs.
9.  **Limitations:** metric limitations, judge bias, provider metadata
    gaps, and benchmark scope.
10. **Screenshots or demo:** show the run workflow, comparison, and
    individual result inspection.

A useful result is a measured finding, not a prewritten claim. For
example, after running the benchmark you might observe that one prompt
improves judge scores while increasing latency. Only report such a
finding if your own results support it.

------------------------------------------------------------------------

## 12. Explicitly Out of Scope

Do not build these for the one-week MVP:

-   Full prompt version management.
-   Dataset version management.
-   Multi-tenancy or user authentication.
-   Redis, Celery, or distributed workers.
-   Kubernetes or microservices.
-   RAG pipeline or RAG evaluation.
-   Human evaluation interface.
-   Automated regression detection.
-   Complex analytics dashboards.
-   Multiple judge models or a complex evaluator orchestration system.

Optional Ollama integration and cloud deployment are secondary. Finish
the core experiment and evaluation workflow first.

------------------------------------------------------------------------

## 13. Definition of Done

ModelBench is complete when:

-   A user can load the bundled benchmark or upload a valid dataset.
-   A user can run at least two prompt configurations against the same
    model and dataset.
-   Each run stores generated answers, latency, and available token
    metadata.
-   EM and token F1 are calculated and tested; semantic similarity is
    included if the selected embedding setup is working.
-   The judge score is included only if it can be run reliably, with its
    model and limitations disclosed.
-   A user can compare two runs and inspect individual examples.
-   The README contains actual benchmark results, methodology,
    screenshots, setup instructions, and limitations.

**Priority order:** repeatable experiment execution → reliable
reference-based metrics → comparison and inspection → semantic
similarity and judge scoring → deployment polish.

Do not expand the project once these requirements are met. The objective
is a small, well-engineered, explainable AI evaluation project that can
be completed and understood within one week.

---

## 14. Small Worked Example: One Test Case from Start to Finish

This example is deliberately tiny so you can understand and implement each step yourself. It is illustrative, **not a measured ModelBench result**.

### Input record

```json
{
  "id": "mock_006",
  "question": "What is the largest ocean on Earth?",
  "context": "The Pacific Ocean is the largest and deepest of Earth's five oceanic divisions.",
  "reference_answer": "The Pacific Ocean"
}
```

### Step 1 — Build the prompt

```text
Answer the question using only the context.
If the answer is not in the context, say you don't know.

Context:
The Pacific Ocean is the largest and deepest of Earth's five oceanic divisions.

Question:
What is the largest ocean on Earth?

Answer:
```

### Step 2 — Call the model

Imagine the model returns `The Pacific Ocean`. Your model adapter should return a normalized result containing at least the generated answer and measured latency. Token counts can be optional if the provider does not return them.

### Step 3 — Evaluate the answer

Reference answer: `The Pacific Ocean`

Generated answer: `The Pacific Ocean`

After SQuAD-style normalization, both have the same tokens: Exact Match = `1`, Token F1 = `1.0`.

For partial credit, suppose the reference is `Marie Curie` and the generated answer is `Curie`. The normalized reference has 2 tokens and the generated answer has 1 matching token:

- Precision = 1 / 1 = 1.0
- Recall = 1 / 2 = 0.5
- F1 = 2 × (1.0 × 0.5) / (1.0 + 0.5) = 0.667
- Exact Match = `0`

This shows why token F1 gives partial credit while Exact Match does not.

### Step 4 — Store the result

A simplified result object could look like this:

```json
{
  "experiment_id": 1,
  "test_case_id": "mock_006",
  "generated_answer": "The Pacific Ocean",
  "exact_match": 1,
  "token_f1": 1.0,
  "latency": 0.82,
  "input_tokens": null,
  "output_tokens": null,
  "error_message": null
}
```

The latency above is only an example. Store the actual measured latency in your application. Use `null` for token counts if unavailable; never make up usage values.

### Step 5 — Aggregate the run

For this single successful test case, EM average = `1.0`, token F1 average = `1.0`, completed cases = `1`, and failed cases = `0`. With a real dataset, calculate aggregates across eligible completed examples and show how many examples were included.

### Suggested learning sequence

1. Start with the mock CSV and write a small script that reads one row.
2. Build the prompt manually and print it.
3. Use a hardcoded generated answer first; implement and test EM and token F1.
4. Add one model call after the evaluation logic works.
5. Persist one result, then run all 8 mock examples.
6. Build the UI after the backend flow is understandable.
7. Once the MVP is stable, use OpenCode to help scale the same working design to the larger SQuAD subset. Review and understand each change rather than asking it to rewrite the whole project at once.

