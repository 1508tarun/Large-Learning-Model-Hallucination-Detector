import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Dict

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.config import DEFAULT_MODEL_PATH
from src.logger import setup_logger
from src.pipeline import HallucinationDetectorPipeline

logger = setup_logger("api", Path("logs/api.log"))


class PredictRequest(BaseModel):
    context: str = Field(..., min_length=1)
    answer: str = Field(..., min_length=1)


class PredictResponse(BaseModel):
    label: str
    confidence: float
    similarity: float
    nli_result: Dict[str, float]


pipeline = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global pipeline
    try:
        embedding_device = os.getenv("EMBEDDING_DEVICE", None)
        nli_device = int(os.getenv("NLI_DEVICE", "-1"))
        pipeline = HallucinationDetectorPipeline(
            model_path=str(DEFAULT_MODEL_PATH),
            embedding_device=embedding_device,
            nli_device=nli_device,
        )
        logger.info("Loaded model from %s", DEFAULT_MODEL_PATH)
    except Exception as exc:
        logger.exception("Failed to load model on startup: %s", exc)
        pipeline = None
    yield


app = FastAPI(title="LLM Hallucination Detector API", version="1.0.0", lifespan=lifespan)


@app.get("/health")
def health() -> Dict[str, str]:
    status = "ok" if pipeline is not None else "model_not_loaded"
    return {"status": status}


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest) -> PredictResponse:
    if pipeline is None:
        raise HTTPException(status_code=503, detail="Model is not loaded. Train model first.")
    try:
        result = pipeline.predict(request.context, request.answer)
        return PredictResponse(
            label=result.label,
            confidence=result.confidence,
            similarity=result.similarity,
            nli_result=result.nli_result,
        )
    except Exception as exc:
        logger.exception("Prediction failed: %s", exc)
        raise HTTPException(status_code=500, detail="Prediction failed")
