from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from anomaly_detector import AnomalyDetector
from typing import List

app = FastAPI(title="KubeGuard AI - ML Engine", version="1.0.0")

detector = AnomalyDetector()

class MetricsInput(BaseModel):
    cpu_usage: float
    memory_usage: float
    pod_restarts: int
    error_rate: float

class TrainingDataParams(BaseModel):
    data: List[MetricsInput]

@app.post("/predict")
async def predict_anomaly(metrics: MetricsInput):
    """Evaluate current metrics via the loaded AI model."""
    result = detector.predict(metrics.model_dump())
    return result

@app.post("/retrain")
async def retrain_model(training_data: TrainingDataParams):
    """Retrain the model using new data."""
    import pandas as pd
    df = pd.DataFrame([item.model_dump() for item in training_data.data])
    detector.train(df)
    return {"status": "success", "message": f"Successfully trained on {len(df)} records."}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "model_loaded": detector._is_model_loaded()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)
