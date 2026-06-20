from fastapi import FastAPI
from pydantic import BaseModel
import joblib
import numpy as np

app = FastAPI(title="ML Prediction API", version="0.1.0")

try:
    model = joblib.load("models/best_model.joblib")
except FileNotFoundError:
    model = None


class PredictionRequest(BaseModel):
    features: list[float]


class PredictionResponse(BaseModel):
    prediction: int
    confidence: float


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool


@app.get("/health", response_model=HealthResponse)
def health_check():
    return HealthResponse(
        status="ok",
        model_loaded=model is not None,
    )


@app.post("/predict", response_model=PredictionResponse)
def predict(request: PredictionRequest):
    if model is None:
        return {"prediction": -1, "confidence": 0.0}

    features = np.array(request.features).reshape(1, -1)
    prediction = model.predict(features)[0]

    try:
        probs = model.predict_proba(features)[0]
        confidence = float(max(probs))
    except AttributeError:
        confidence = 1.0

    return PredictionResponse(
        prediction=int(prediction),
        confidence=confidence,
    )
