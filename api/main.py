from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any
from datetime import datetime

app = FastAPI(
    title="KubeGuard AI API",
    description="Intelligent Kubernetes Monitoring and Self-Healing API",
    version="1.0.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Models ---
class ScaleRequest(BaseModel):
    deployment_name: str
    namespace: str = "default"
    replicas: int

class RestartRequest(BaseModel):
    pod_name: str
    namespace: str = "default"

# --- Mock Data Stores ---
mock_metrics = {
    "cpu_usage_percent": 45.2,
    "memory_usage_percent": 60.1,
    "pod_restarts": 2,
    "error_rate": 0.05
}

mock_anomalies = [
    {
        "timestamp": datetime.utcnow().isoformat(),
        "service": "cart-service",
        "anomaly_score": 0.85,
        "metrics": {"cpu": 95.0, "memory": 80.0}
    }
]

mock_healing_history = [
    {
        "timestamp": datetime.utcnow().isoformat(),
        "action": "restart",
        "target": "cart-service-pod-xyz",
        "status": "success"
    }
]

# --- Endpoints ---

@app.get("/health", tags=["System"])
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

@app.get("/metrics", tags=["Monitoring"])
async def get_metrics():
    """Get current cluster metrics (Mocked for now)."""
    return {"status": "success", "data": mock_metrics}

@app.get("/anomalies", tags=["AI Engine"])
async def get_anomalies():
    """Get recent detected anomalies."""
    return {"status": "success", "data": mock_anomalies}

@app.get("/healing-history", tags=["Auto-Healing"])
async def get_healing_history():
    """Get history of automated healing actions."""
    return {"status": "success", "data": mock_healing_history}

@app.post("/scale", tags=["Auto-Healing"])
async def scale_deployment(req: ScaleRequest):
    """Trigger a manual or systematic scale action."""
    # Mocking K8s API call
    return {
        "status": "success", 
        "message": f"Successfully scaled {req.deployment_name} in namespace {req.namespace} to {req.replicas} replicas."
    }

@app.post("/restart", tags=["Auto-Healing"])
async def restart_pod(req: RestartRequest):
    """Trigger a manual or systematic pod restart."""
    # Mocking K8s API call
    return {
        "status": "success", 
        "message": f"Successfully restarted pod {req.pod_name} in namespace {req.namespace}."
    }

@app.post("/retrain-model", tags=["AI Engine"])
async def retrain_model():
    """Trigger retraining of the Anomaly Detection model."""
    # Mocking call to ML engine
    return {"status": "success", "message": "Model retraining initiated in the background."}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api.main:app", host="0.0.0.0", port=8000, reload=True)
