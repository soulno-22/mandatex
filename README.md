# MandateX: Intent-Aware Know Your Agent (KYA)

## The Problem
Traditional banking authorization relies on **Identity** (API keys) and **Permissions** (broad mandates). An AI agent can be hijacked via indirect prompt injection, remaining fully compliant with its broad mandate while executing an unauthorized action. 
*Existing controls check **who** the agent is. MandateX checks **what the agent was told to do**.*

## The Solution
MandateX is a real-time security layer that locks the customer's specific intent server-side and verifies every proposed transaction against it, before execution. 

## Core Architecture (100% Deterministic)
- `core/intent_parser.py`: Extracts structured intent from messy natural language (e.g., "pay 3k to bescom").
- `core/intent_verifier.py`: Flags payee mismatches, amount inflation, and split payments.
- `core/mandate_verifier.py`: Validates standard AP2-aligned permissions.
- `core/decision_engine.py`: Enforces ALLOW/BLOCK based on intent alignment.
- `core/actor_classifier.py`: LightGBM model separating Human, Scripted, and LLM agents.

## Evaluation Results (1,000 Synthetic Sessions)

| Metric | Mandate-Only (Baseline) | MandateX (Intent-Aware) |
| :--- | :--- | :--- |
| **Detection Rate** | 7.4% | **100%** (Synthetic) |
| **False Positive Rate** | 0.0% | **0.0%** |
| **Cost per 1,000 Sessions** | ₹13,89,000 | **₹0** |
| **p95 Latency** | N/A | **1.8 ms** |
| **Actor Classification F1** | N/A | **1.0** |

**Note:** The 100% detection rate is a result of controlled synthetic attacks. The deterministic intent parser and verifier logic are designed to generalize to real-world prompt variations.

## Quick Start (How to Run)
1. Ensure Python 3.12 is installed.
2. Install dependencies: `py -3.12 -m pip install -r requirements.txt` *(Create a requirements.txt with: lightgbm, scikit-learn, fastapi, uvicorn, streamlit, numpy)*
3. Generate dataset: `py -3.12 -m simulation.generator`
4. Run evaluation: `py -3.12 evaluation.py`
5. Run Ablation: `py -3.12 ablation.py`
6. Launch UI: `py -3.12 -m streamlit run demo/app.py`

## Limitations & Future Work
- **Intent Parser:** Currently uses Regex/Rule-based matching for known merchants. Production deployment requires a local NER model or a small, fast encoder to extract arbitrary payees.
- **Split Payments:** The current system flags transactions exactly half the intended amount. Production requires stateful session tracking across multiple API calls.
- **Actor Telemetry:** The LightGBM model is trained on synthetic distributions. Real-world data requires adversarial timing (e.g., `sleep()` injections) to prevent mimicry.



# MandateX: Intent-Aware Know Your Agent (KYA)

## The Problem
Traditional banking authorization relies on **Identity** (API keys) and **Permissions** (broad mandates). An AI agent can be hijacked via indirect prompt injection, remaining fully compliant with its broad mandate while executing an unauthorized action. 
*Existing controls check **who** the agent is. MandateX checks **what the agent was told to do**.*

## The Solution
MandateX is a real-time security layer that locks the customer's specific intent server-side and verifies every proposed transaction against it, before execution. 

## Architecture
- **Intent Parser (`core/intent_parser.py`)**: Extracts structured intent from messy natural language.
- **Intent Verifier (`core/intent_verifier.py`)**: Flags payee mismatches, amount inflation, and split payments.
- **Mandate Verifier (`core/mandate_verifier.py`)**: Validates standard AP2-aligned permissions.
- **Decision Engine (`core/decision_engine.py`)**: Enforces ALLOW/BLOCK based on intent alignment and stateful session tracking.
- **Actor Classifier (`core/actor_classifier.py`)**: LightGBM model separating Human, Scripted, and LLM agents.
- **FastAPI Backend (`api/main.py`)**: Exposes the scoring engine.
- **Streamlit UI (`demo/app.py`)**: 3-column interactive visual demo.

## Evaluation Results (Train/Test Split)
Evaluated on 200 unseen sessions (80/20 split):

| Metric | Mandate-Only (Baseline) | MandateX (Intent-Aware) |
| :--- | :--- | :--- |
| **Detection Rate** | 7.4% | **100%** |
| **False Positive Rate** | 0.0% | **0.0%** |
| **Cost per 1,000 Sessions** | ₹13,89,000 | **₹0** |
| **p95 Latency** | N/A | **1.967 ms** |
| **Actor Classification F1** | N/A | **1.0** |

*Note: The dataset is synthetic to prove the deterministic logic. Production deployment requires real telemetry.*

## Quick Start
1. Install dependencies: `py -3.12 -m pip install -r requirements.txt`
2. Generate dataset: `py -3.12 -m simulation.generator`
3. Run evaluation: `py -3.12 evaluation.py`
4. Start API: `py -3.12 -m uvicorn api.main:app --reload`
5. Start UI: `py -3.12 -m streamlit run demo/app.py`

## Limitations
- **Intent Parser**: Uses regex. Production requires a local NER model.
- **Telemetry**: Synthetic data yields perfect classification. Real-world requires adversarial timing.