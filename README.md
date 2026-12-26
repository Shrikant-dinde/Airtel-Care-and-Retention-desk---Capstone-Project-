# Airtel Care and Retention Desk - Capstone Project

This repository contains the end-to-end implementation and evaluations for the **Airtel Care and Retention Desk** capstone project.

---

## Part E: Production-Grade Implementation & Evaluation

This directory contains the production-grade source code, pipelines, test suites, and sequential evaluation artifacts representing a complete AI customer retention system.

### 📦 Code Implementations (`Part E/` root)
- **`contract.py`**: Pydantic schemas defining the rigorous, production-grade input and output contracts for customer data.
- **`part_e_extract.py`**: Extraction pipeline with schema validation and fallback logic to parse unstructured retention customer records.
- **`rag.py`**: Enterprise-level Retrieval-Augmented Generation (RAG) implementation with document indexing and retrieval logic.
- **`guards.py`**: Safety mechanisms featuring input validation, output safety guardrails, and API token bucket rate-limiting.
- **`app.py`**: Production FastAPI web application exposing the customer extraction, RAG, and safety endpoints.
- **`part_e_queue.py`**: Advanced customer priority routing queue featuring age-based latency progression.
- **`test_app.py`**: Extensive automated unit testing suite utilizing FastAPI's TestClient.

### 📊 Sequential Evaluation Artifacts (`Part E/output/`)

#### 📁 `E1`: Extraction & Quality Metrics
- **`extraction_results.csv`**: Raw parsed customer profiles, churn risk levels, and actions.
- **`extraction_tradeoff.csv`**: Metric performance versus throughput trade-offs across different prompt configurations.
- **`prompt_cleaning.json`**: Record of input cleaning steps and raw responses.
- **`extraction_quality.json`**: Accuracy, completeness, and schema adherence validation scores.

#### 📁 `E2`: Churn Prediction & Retention Strategy
- **`retention_output.json`**: Modeled retention offers, dynamic discount pricing logic, and simulated customer satisfaction metrics.

#### 📁 `E3`: Safety Guardrails & Rate Limits
- **`guard_results.csv`**: Log of passed/blocked requests, block reasons, and toxic sentiment detection.
- **`rate_limit_results.csv`**: Request latency, status codes, and throughput under concurrent user simulations.

#### 📁 `E4`: RAG Retrieval & Prompt Ablation
- **`retrieval_eval.csv`**: Relevance evaluation metrics (Hit Rate, MRR, Context Recall) across varying 'k' retrieval sizes.
- **`prompt_ablation.csv`**: Comparison of RAG generation quality across zero-shot, few-shot, and Chain-of-Thought prompts.
- **`rag_choice.json`**: Final architecture decisions, architectural tradeoffs, and choice justification.

#### 📁 `E5`: Priority Queue Scheduling
- **`priority_queue.csv`**: Simulation log of customer tickets processed according to tier priority and age-based priority boost.
- **`queue_evaluation.json`**: Metric summaries evaluating latency bounds, priority adherence, and maximum wait times.
