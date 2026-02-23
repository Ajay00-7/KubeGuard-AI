from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
from k8s_client import K8sHealingClient

app = FastAPI(title="KubeGuard AI - Auto-Healing Engine", version="1.0.0")

# For local testing without a real cluster, we might see in_cluster=False failing if no kubeconfig exists.
k8s_client = K8sHealingClient(in_cluster=False)

class ScaleRequest(BaseModel):
    deployment_name: str
    namespace: str = "default"
    replicas: int

class RestartRequest(BaseModel):
    pod_name: str
    namespace: str = "default"

@app.post("/scale")
async def api_scale_deployment(req: ScaleRequest, background_tasks: BackgroundTasks):
    """Trigger a scale action on a Kubernetes deployment."""
    # Run K8s call in background or inline. Doing it inline for direct response API.
    result = k8s_client.scale_deployment(req.namespace, req.deployment_name, req.replicas)
    if result["status"] == "error":
        raise HTTPException(status_code=500, detail=result["message"])
    return result

@app.post("/restart")
async def api_restart_pod(req: RestartRequest):
    """Trigger a pod restart."""
    result = k8s_client.restart_pod(req.namespace, req.pod_name)
    if result["status"] == "error":
        raise HTTPException(status_code=500, detail=result["message"])
    return result

@app.get("/health")
async def health_check():
    return {
        "status": "healthy", 
        "k8s_connected": k8s_client.is_connected
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8002, reload=True)
