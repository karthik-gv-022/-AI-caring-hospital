"""
Train appointment no-show prediction model
Predicts whether patient will miss appointment
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import joblib
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.data_preprocessor import DataPreprocessor
from utils.model_utils import ModelTrainer, ModelPersistence


def train_noshow_model():
    """Train model to predict appointment no-shows"""
    
    print("Loading data...")
    np.random.seed(42)
    n_samples = 800
    
    data = {
        'age': np.random.randint(18, 85, n_samples),
        'appointment_hour': np.random.randint(8, 17, n_samples),
        'days_until_appointment': np.random.randint(1, 60, n_samples),
        'previous_noshow': np.random.choice([0, 1], n_samples, p=[0.8, 0.2]),
        'distance_km': np.random.uniform(0.5, 50, n_samples),
        'appointment_type': np.random.choice(['follow_up', 'checkup', 'specialist'], n_samples),
    }
    
    # Patients with previous no-shows are more likely to no-show
    labels = np.random.choice([0, 1], n_samples)
    labels = np.where(data['previous_noshow'] == 1, 
                     np.random.choice([0, 1], n_samples, p=[0.3, 0.7]), 
                     labels)
    
    df = pd.DataFrame(data)
    y = labels
    
    print(f"Loaded {len(df)} appointment records")
    print(f"No-show rate: {y.mean()*100:.2f}%")
    
    # Encode categorical
    print("Preprocessing data...")
    df_encoded = df.copy()
    appointment_type_map = {'follow_up': 0, 'checkup': 1, 'specialist': 2}
    df_encoded['appointment_type'] = df_encoded['appointment_type'].map(appointment_type_map)
    
    X = df_encoded.values
    feature_names = df_encoded.columns.tolist()
    
    # Split data
    print("Splitting data...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Train Random Forest
    print("Training Random Forest model...")
    rf_model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        random_state=42,
        n_jobs=-1
    )
    
    rf_model.fit(X_train, y_train)
    
    # Evaluate
    print("\nEvaluating model...")
    y_pred = rf_model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"\nAccuracy: {accuracy:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, 
                              target_names=['Show Up', 'No-Show']))
    
    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, y_pred))
    
    # Feature importance
    print("\nFeature Importance:")
    importance = dict(zip(feature_names, rf_model.feature_importances_))
    for feature, imp in sorted(importance.items(), key=lambda x: x[1], reverse=True):
        print(f"  {feature}: {imp:.4f}")
    
    # Save model
    print("\nSaving model...")
    model_path = os.path.join(os.path.dirname(__file__), 
                             '../models/noshow_prediction_model.pkl')
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    joblib.dump(rf_model, model_path)
    
    # Save metadata
    metadata = {
        'model_type': 'RandomForest',
        'task': 'appointment_noshow_prediction',
        'features': feature_names,
        'accuracy': float(accuracy),
    }
    
    metadata_path = os.path.join(os.path.dirname(__file__), 
                                '../models/noshow_prediction_metadata.pkl')
    joblib.dump(metadata, metadata_path)
    
    print(f"\n✅ Model saved to {model_path}")
    print(f"✅ Metadata saved to {metadata_path}")
    
    return rf_model


if __name__ == "__main__":
    train_noshow_model()
