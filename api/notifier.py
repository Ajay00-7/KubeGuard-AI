import os
import requests
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL", "")

def send_slack_alert(service: str, metric_value: str, action: str, severity: str = "HIGH"):
    """
    Send an alert to a Slack webhook.
    
    :param service: Service name affected
    :param metric_value: The metric value that caused the anomaly
    :param action: Action performed (e.g., scale, restart)
    :param severity: Severity level (INFO, WARNING, HIGH, CRITICAL)
    """
    if not SLACK_WEBHOOK_URL:
        logger.warning("Slack webhook URL not configured. Skipping alert.")
        return

    payload = {
        "text": f"🚨 *KubeGuard AI Alert* 🚨\n"
                f"*Severity*: {severity}\n"
                f"*Service*: {service}\n"
                f"*Metric Trigger*: {metric_value}\n"
                f"*Automated Action*: {action}"
    }

    try:
        response = requests.post(SLACK_WEBHOOK_URL, json=payload)
        response.raise_for_status()
        logger.info(f"Successfully sent Slack alert for {service}.")
    except Exception as e:
        logger.error(f"Failed to send Slack alert: {e}")

# Sample usage
if __name__ == "__main__":
    # Test alert (requires SLACK_WEBHOOK_URL environment variable)
    send_slack_alert(
        service="cart-service", 
        metric_value="CPU 95%", 
        action="Pod Restarted", 
        severity="CRITICAL"
    )
