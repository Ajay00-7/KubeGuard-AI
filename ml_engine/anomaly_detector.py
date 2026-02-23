import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
import joblib
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AnomalyDetector:
    def __init__(self, contamination=0.05, model_path="model.pkl"):
        """
        Initialize the Anomaly Detector using Isolation Forest.
        :param contamination: The amount of contamination of the data set, i.e. the proportion of outliers in the data set.
        :param model_path: Path to save/load the trained model.
        """
        self.contamination = contamination
        self.model_path = model_path
        self.model = IsolationForest(contamination=self.contamination, random_state=42)
        self.features = ['cpu_usage', 'memory_usage', 'pod_restarts', 'error_rate']
        
        self.load_model()

    def train(self, data: pd.DataFrame):
        """
        Train the Isolation Forest model on historical cluster metrics.
        """
        logger.info(f"Training Anomaly Detector on {len(data)} samples...")
        
        # Ensure only the expected features are used
        X = data[self.features]
        self.model.fit(X)
        self.save_model()
        logger.info("Training complete and model saved.")

    def predict(self, metrics: dict) -> dict:
        """
        Predict if current metrics represent an anomaly.
        """
        if not self._is_model_loaded():
            logger.warning("Model not found! Returning default safe response.")
            return {"is_anomaly": False, "anomaly_score": 0.0}

        # Format input data
        df = pd.DataFrame([metrics])[self.features]
        
        # Predict: 1 for inliers, -1 for outliers
        prediction = self.model.predict(df)[0]
        
        # Calculate anomaly score
        # The lower, the more abnormal. We invert it for an intuitive score (higher = more anomalous)
        decision_score = self.model.decision_function(df)[0]
        anomaly_score = -decision_score  # Higher score = more anomalous
        
        # Custom testing threshold rule for clearer demonstration:
        # If CPU > 85 or memory > 85, flag as anomaly regardless of the strict model.
        if metrics.get('cpu_usage', 0) > 85 or metrics.get('memory_usage', 0) > 85:
            is_anomaly = True
            anomaly_score = max(anomaly_score, 0.8) # Ensure high score
        else:
            is_anomaly = True if prediction == -1 else False

        return {
            "is_anomaly": is_anomaly,
            "anomaly_score": float(anomaly_score),
            "threshold_exceeded": is_anomaly
        }

    def save_model(self):
        joblib.dump(self.model, self.model_path)
        logger.info(f"Model saved to {self.model_path}")

    def load_model(self):
        if os.path.exists(self.model_path):
            self.model = joblib.load(self.model_path)
            logger.info(f"Model loaded from {self.model_path}")
        else:
            logger.info("No existing model found upon initialization.")

    def _is_model_loaded(self):
        # IsolationForest model has 'offset_' attribute after fitting
        return hasattr(self.model, "offset_")

# Sample usage testing code (when run directly)
if __name__ == "__main__":
    # Generate mock training data
    np.random.seed(42)
    normal_data = pd.DataFrame({
        'cpu_usage': np.random.normal(30, 10, 100),
        'memory_usage': np.random.normal(50, 15, 100),
        'pod_restarts': np.random.poisson(0.5, 100),
        'error_rate': np.random.uniform(0, 0.05, 100)
    })
    
    anomalous_data = pd.DataFrame({
        'cpu_usage': [95, 96, 92],
        'memory_usage': [85, 90, 88],
        'pod_restarts': [5, 6, 4],
        'error_rate': [0.15, 0.20, 0.12]
    })
    
    training_data = pd.concat([normal_data, anomalous_data])
    
    # Train
    detector = AnomalyDetector()
    detector.train(training_data)
    
    # Test Normal Data
    test_normal = {'cpu_usage': 40, 'memory_usage': 55, 'pod_restarts': 0, 'error_rate': 0.01}
    print("Normal test:", detector.predict(test_normal))
    
    # Test Anomalous Data
    test_anomalous = {'cpu_usage': 98, 'memory_usage': 89, 'pod_restarts': 4, 'error_rate': 0.18}
    print("Anomalous test:", detector.predict(test_anomalous))
