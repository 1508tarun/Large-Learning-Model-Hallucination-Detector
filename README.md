# LLM Hallucination Detector

End-to-end NLP system to detect whether an LLM-generated answer is hallucinated, using:
- Semantic similarity (`all-MiniLM-L6-v2`)
- NLI probabilities (`facebook/bart-large-mnli`)
- Logistic Regression classifier

## Project Structure

```text
data/        # processed CSV dataset
models/      # trained model artifacts
src/         # reusable modules (preprocess, features, nli, pipeline)
training/    # model training entrypoint
api/         # FastAPI backend
frontend/    # Streamlit UI
scripts/     # Windows launcher .bat files
logs/        # runtime logs (auto-created)
```

## Python Version

- Python `3.10+`

## Setup

1. Create virtual environment:

```bat
py -3.10 -m venv .venv
```

2. Activate it:

```bat
.venv\Scripts\activate
```

3. Install dependencies:

```bat
pip install -r requirements.txt
```

Or run one command:

```bat
scripts\setup.bat
```

## Dataset Handling

The training script automatically downloads and preprocesses **TruthfulQA** from Hugging Face and saves:

- `data/truthfulqa_hallucination.csv`
- format: `{context, answer, label}`
  - `label=0` -> non-hallucination (correct answer)
  - `label=1` -> hallucination (incorrect answer)

## Train the Model

Option 1:

```bat
scripts\train.bat
```

Option 2:

```bat
python -m training.train --dataset_csv data\truthfulqa_hallucination.csv --model_path models\model.pkl
```

Optional compute flags:

```bat
python -m training.train --embedding_device cpu --nli_device -1
```

GPU example:

```bat
python -m training.train --embedding_device cuda --nli_device 0
```

Artifacts:
- model: `models/model.pkl`
- metrics: `models/model.metrics.json`
- logs: `logs/train.log`

## Run Backend API (FastAPI)

```bat
scripts\api.bat
```

To run API on GPU, set env vars before start:

```bat
set EMBEDDING_DEVICE=cuda
set NLI_DEVICE=0
scripts\api.bat
```

API endpoints:
- `GET /health`
- `POST /predict`

Example payload:

```json
{
  "context": "The Earth revolves around the Sun.",
  "answer": "The Earth revolves around the Sun once per year."
}
```

Example response:

```json
{
  "label": "non-hallucination",
  "confidence": 0.91,
  "similarity": 0.86,
  "nli_result": {
    "contradiction": 0.02,
    "neutral": 0.09,
    "entailment": 0.89
  }
}
```

## Run Frontend (Streamlit)

```bat
scripts\ui.bat
```

The UI provides:
- context input
- answer input
- "Check Hallucination" button
- output label, confidence, similarity, and NLI metrics

## One-Click Run (Train + API + UI)

Use:

```bat
scripts\super_run.bat
```

This command will:
- run training
- start FastAPI backend
- launch Streamlit frontend automatically

Optional (skip retraining):

```bat
.venv\Scripts\python scripts\super_run.py --skip_train
```

## End-to-End Pipeline

`input -> preprocess -> embed -> similarity -> NLI -> feature fusion -> classify -> output`

Implemented in `src/pipeline.py`.

## Basic Tests

Run:

```bat
pytest tests -q
```

## Notes

- Download and model initialization may take time on first run.
- Keep backend running before opening Streamlit UI.
- Logs are written for dataset preparation, training, and API inference errors.

