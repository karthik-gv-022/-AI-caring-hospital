"""
Train disease risk prediction model
Predicts disease risk based on patient health metrics
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import xgboost as xgb
import joblib
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.data_preprocessor import DataPreprocessor
from utils.model_utils import ModelTrainer, ModelPersistence


def train_disease_risk_model():
    """Train XGBoost model for disease risk prediction"""
    
    print("Loading data...")
    # For demonstration, create synthetic data
    np.random.seed(42)
    n_samples = 1000
    
    data = {
        'age': np.random.randint(20, 80, n_samples),
        'blood_pressure': [f"{np.random.randint(100, 180)}/{np.random.randint(60, 110)}" 
                          for _ in range(n_samples)],
        'glucose': np.random.randint(70, 300, n_samples),
        'cholesterol': np.random.randint(130, 300, n_samples),
        'bmi': np.random.uniform(18, 40, n_samples),
        'heart_rate': np.random.randint(60, 120, n_samples),
        'smoking': np.random.choice(['yes', 'no'], n_samples),
        'diabetes': np.random.choice(['yes', 'no'], n_samples),
    }
    
    # Create labels (disease risk: 0=low, 1=medium, 2=high)
    labels = np.random.randint(0, 3, n_samples)
    
    df = pd.DataFrame(data)
    y = labels
    
    print(f"Loaded {len(df)} samples")
    
    # Preprocess
    print("Preprocessing data...")
    preprocessor = DataPreprocessor()
    X = preprocessor.preprocess_patient_data(df)
    X = preprocessor.normalize_features(X, fit=True)
    
    # Split data
    print("Splitting data...")
    X_train, X_test, y_train, y_test = preprocessor.split_data(X, y, test_size=0.2)
    
    # Train XGBoost
    print("Training XGBoost model...")
    xgb_model = xgb.XGBClassifier(
        n_estimators=100,
        max_depth=6,
        learning_rate=0.1,
        random_state=42,
        n_jobs=-1
    )
    
    xgb_model.fit(X_train, y_train)
    
    # Evaluate
    print("\nEvaluating model...")
    y_pred = xgb_model.predict(X_test)
    
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, 
                              target_names=['Low Risk', 'Medium Risk', 'High Risk']))
    
    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, y_pred))
    
    # Feature importance
    feature_names = preprocessor.feature_names
    importance = dict(zip(feature_names, xgb_model.feature_importances_))
    print("\nFeature Importance:")
    for feature, imp in sorted(importance.items(), key=lambda x: x[1], reverse=True):
        print(f"  {feature}: {imp:.4f}")
    
    # Save model and preprocessor
    print("\nSaving model...")
    model_path = os.path.join(os.path.dirname(__file__), 
                             '../models/disease_risk_model.pkl')
    preprocessor_path = os.path.join(os.path.dirname(__file__), 
                                    '../models/disease_risk_preprocessor.pkl')
    
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    
    joblib.dump(xgb_model, model_path)
    preprocessor.save(preprocessor_path)
    
    # Save metadata
    metadata = {
        'model_type': 'XGBoost',
        'task': 'disease_risk_classification',
        'features': feature_names,
        'classes': ['Low Risk', 'Medium Risk', 'High Risk'],
        'accuracy': (y_pred == y_test).mean(),
    }
    
    metadata_path = os.path.join(os.path.dirname(__file__), 
                                 '../models/disease_risk_metadata.pkl')
    joblib.dump(metadata, metadata_path)
    
    print(f"\n✅ Model saved to {model_path}")
    print(f"✅ Preprocessor saved to {preprocessor_path}")
    print(f"✅ Metadata saved to {metadata_path}")
    
    return xgb_model, preprocessor


if __name__ == "__main__":
    train_disease_risk_model()
