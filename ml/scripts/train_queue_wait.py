"""
Train queue wait time prediction model
Predicts how long patients will wait
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import xgboost as xgb
import joblib
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.data_preprocessor import DataPreprocessor


def train_queue_wait_model():
    """Train model to predict queue wait times"""
    
    print("Loading data...")
    np.random.seed(42)
    n_samples = 500
    
    data = {
        'patients_in_queue': np.random.randint(1, 20, n_samples),
        'avg_service_time': np.random.uniform(10, 60, n_samples),  # minutes
        'time_of_day': np.random.randint(8, 17, n_samples),
        'day_of_week': np.random.randint(0, 5, n_samples),  # 0=Mon, 4=Fri
        'doctor_experience': np.random.randint(1, 30, n_samples),  # years
        'appointment_type': np.random.choice([0, 1, 2], n_samples),  # 0=regular, 1=urgent, 2=follow_up
    }
    
    # Wait time = (patients * avg_service_time) + random noise
    wait_time = (
        data['patients_in_queue'] * data['avg_service_time'] / 10 +
        data['avg_service_time'] * 0.5 -
        data['doctor_experience'] * 0.3 +
        np.random.normal(0, 10, n_samples)
    )
    wait_time = np.maximum(wait_time, 0)  # Ensure non-negative
    
    df = pd.DataFrame(data)
    y = wait_time
    
    print(f"Loaded {len(df)} queue records")
    print(f"Average wait time: {y.mean():.2f} minutes")
    
    # Split data
    print("Splitting data...")
    X_train, X_test, y_train, y_test = train_test_split(
        df.values, y, test_size=0.2, random_state=42
    )
    
    feature_names = df.columns.tolist()
    
    # Train XGBoost Regressor
    print("Training XGBoost Regressor model...")
    xgb_model = xgb.XGBRegressor(
        n_estimators=100,
        max_depth=5,
        learning_rate=0.1,
        random_state=42,
        n_jobs=-1
    )
    
    xgb_model.fit(X_train, y_train)
    
    # Evaluate
    print("\nEvaluating model...")
    y_pred = xgb_model.predict(X_test)
    
    r2 = r2_score(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    mae = mean_absolute_error(y_test, y_pred)
    
    print(f"R² Score: {r2:.4f}")
    print(f"RMSE: {rmse:.4f} minutes")
    print(f"MAE: {mae:.4f} minutes")
    
    # Feature importance
    print("\nFeature Importance:")
    importance = dict(zip(feature_names, xgb_model.feature_importances_))
    for feature, imp in sorted(importance.items(), key=lambda x: x[1], reverse=True):
        print(f"  {feature}: {imp:.4f}")
    
    # Save model
    print("\nSaving model...")
    model_path = os.path.join(os.path.dirname(__file__), 
                             '../models/queue_wait_model.pkl')
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    joblib.dump(xgb_model, model_path)
    
    # Save metadata
    metadata = {
        'model_type': 'XGBRegressor',
        'task': 'queue_wait_time_prediction',
        'features': feature_names,
        'r2_score': float(r2),
        'rmse': float(rmse),
    }
    
    metadata_path = os.path.join(os.path.dirname(__file__), 
                                '../models/queue_wait_metadata.pkl')
    joblib.dump(metadata, metadata_path)
    
    print(f"\n✅ Model saved to {model_path}")
    print(f"✅ Metadata saved to {metadata_path}")
    
    return xgb_model


if __name__ == "__main__":
    train_queue_wait_model()
