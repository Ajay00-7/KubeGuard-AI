from kubernetes import client, config
from kubernetes.client.rest import ApiException
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class K8sHealingClient:
    def __init__(self, in_cluster=False):
        """
        Initialize the Kubernetes client.
        :param in_cluster: Set to True if running inside a K8s pod.
        """
        try:
            if in_cluster:
                config.load_incluster_config()
                logger.info("Loaded in-cluster Kubernetes configuration.")
            else:
                config.load_kube_config()
                logger.info("Loaded local kubeconfig.")
            
            self.core_api = client.CoreV1Api()
            self.apps_api = client.AppsV1Api()
            self.is_connected = True
        except Exception as e:
            logger.error(f"Failed to load Kubernetes configuration: {e}")
            self.is_connected = False

    def restart_pod(self, namespace: str, pod_name: str) -> dict:
        """
        Delete a pod to trigger a restart by the ReplicaSet/Deployment.
        """
        if not self.is_connected:
            return {"status": "error", "message": "Kubernetes client not connected."}
        
        try:
            logger.info(f"Attempting to restart pod {pod_name} in namespace {namespace}")
            # Deleting the pod gracefully
            self.core_api.delete_namespaced_pod(
                name=pod_name,
                namespace=namespace,
                body=client.V1DeleteOptions(grace_period_seconds=0)
            )
            logger.info(f"Successfully deleted (restarted) pod {pod_name}.")
            return {"status": "success", "message": f"Pod {pod_name} restarted."}
        except ApiException as e:
            logger.error(f"Exception when restarting pod: {e}")
            return {"status": "error", "message": str(e)}

    def scale_deployment(self, namespace: str, deployment_name: str, replicas: int) -> dict:
        """
        Scale a Kubernetes deployment to the specified number of replicas.
        """
        if not self.is_connected:
            return {"status": "error", "message": "Kubernetes client not connected."}
        
        try:
            logger.info(f"Attempting to scale deployment {deployment_name} in namespace {namespace} to {replicas} replicas")
            # Fetch the current deployment
            deployment = self.apps_api.read_namespaced_deployment(
                name=deployment_name, 
                namespace=namespace
            )
            
            # Update replicas
            deployment.spec.replicas = replicas
            
            # Patch the deployment
            self.apps_api.patch_namespaced_deployment(
                name=deployment_name,
                namespace=namespace,
                body=deployment
            )
            logger.info(f"Successfully scaled {deployment_name} to {replicas} replicas.")
            return {"status": "success", "message": f"Deployment {deployment_name} scaled to {replicas}."}
        except ApiException as e:
            logger.error(f"Exception when scaling deployment: {e}")
            return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    # Test execution (requires local kubeconfig with proper context)
    k8s_client = K8sHealingClient(in_cluster=False)
    # k8s_client.scale_deployment("default", "nginx-deployment", 3)
