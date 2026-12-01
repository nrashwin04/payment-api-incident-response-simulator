from sklearn.ensemble import IsolationForest
from sklearn.metrics import confusion_matrix, precision_score, recall_score, f1_score

FEATURE_NAMES=[
    "cpu_usage",
    "memory_usage",
    "response_time_ms",
    "error_rate",
    "requests_per_minute",
    "active_db_connections",
]

def feature_rows(metric_rows):
    return[
        [row[name] for name in FEATURE_NAMES]
         for row in metric_rows
    ]
    
class IsolationForestDetector:
    def __init__(self,contamination= 0.05,random_state= 42):
        self.model = IsolationForest(
            contamination = contamination,
            random_state = random_state,
        )
        self.is_trained = False
        
    def fit(self,normal_rows):
        self.model.fit(feature_rows(normal_rows))
        self.is_trained = True
 
    def predict(self,metric_rows):
        if not self.is_trained:
            raise RuntimeError("Train the detector before using predict...")
        
        features = feature_rows(metric_rows)
        labels = self.model.predict(features)
        raw_scores = self.model.score_samples(features)
        
        return[
            {
                "is_anomaly": bool(label == -1),
                "anomaly_score": round(float(-score),5),
            }
            for label, score in zip(labels, raw_scores)
        ]      

def detect_with_thresholds(metric_rows):
    results = []
    
    for rows in metric_rows:
        reasons = []
        
        if rows["cpu_usage"]>80:
            reasons.append("CPU Usage above 80%")
        if rows["memory_usage"]>85:
            reasons.append("Memory Usage above 85%")
        if rows["response_time_ms"]>1000:
            reasons.append("Response Time above 1000ms")        
        if rows["error_rate"]>5:
            reasons.append("Error rate above 5%")
        if rows["requests_per_minute"]>1000:
            reasons.append("More than 1000 requests/minute")
        if rows["active_db_connections"]>85:
            reasons.append("More than 85 database connections")
            
        results.append({
            "is_anomaly" : bool(reasons),
            "reasons" : reasons,    
        })
    
    return results

def evaluate_predictions(expected, predicted):
    matrix=confusion_matrix(expected, predicted, labels=[False,True])
    true_normal, false_alarm, missed, detected = matrix.ravel()
    
    return{
        "precision":precision_score(expected,predicted, zero_division=0),
        "recall":recall_score(expected,predicted, zero_division=0),
        "f1":f1_score(expected,predicted, zero_division=0),
        "true_normal":int(true_normal),
        "false_alarm":int(false_alarm),
        "missed":int(missed),
        "detected":int(detected),
    }