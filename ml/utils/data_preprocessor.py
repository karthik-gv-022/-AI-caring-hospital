"""
Data preprocessing utilities for ML models
"""

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
import joblib


class DataPreprocessor:
    """Handles data cleaning, normalization, and encoding"""
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_names = None
        
    def preprocess_patient_data(self, df):
        """
        Preprocess patient data for risk prediction
        
        Expected columns: age, blood_pressure, glucose, heart_rate, 
                        cholesterol, bmi, smoking, diabetes, symptoms
        """
        df = df.copy()
        
        # Handle missing values
        df = df.dropna()
        
        # Convert blood_pressure to numeric if it's "120/80" format
        if 'blood_pressure' in df.columns:
            if df['blood_pressure'].dtype == 'object':
                df['systolic'] = df['blood_pressure'].str.split('/').str[0].astype(float)
                df['diastolic'] = df['blood_pressure'].str.split('/').str[1].astype(float)
                df = df.drop('blood_pressure', axis=1)
        
        # Encode categorical columns
        categorical_cols = ['smoking', 'diabetes']
        for col in categorical_cols:
            if col in df.columns:
                if df[col].dtype == 'object':
                    if col not in self.label_encoders:
                        self.label_encoders[col] = LabelEncoder()
                        df[col] = self.label_encoders[col].fit_transform(df[col])
                    else:
                        df[col] = self.label_encoders[col].transform(df[col])
        
        # Store feature names
        if self.feature_names is None:
            self.feature_names = df.columns.tolist()
        
        return df
    
    def normalize_features(self, X, fit=False):
        """Normalize features using StandardScaler"""
        if fit:
            return self.scaler.fit_transform(X)
        else:
            return self.scaler.transform(X)
    
    def split_data(self, X, y, test_size=0.2, random_state=42):
        """Split data into train and test sets"""
        return train_test_split(X, y, test_size=test_size, random_state=random_state)
    
    def save(self, filepath):
        """Save preprocessor state"""
        joblib.dump({
            'scaler': self.scaler,
            'label_encoders': self.label_encoders,
            'feature_names': self.feature_names
        }, filepath)
    
    def load(self, filepath):
        """Load preprocessor state"""
        data = joblib.load(filepath)
        self.scaler = data['scaler']
        self.label_encoders = data['label_encoders']
        self.feature_names = data['feature_names']


class PatientRiskScorer:
    """Calculate risk scores for patients"""
    
    @staticmethod
    def calculate_risk_score(age, bp_systolic, glucose, cholesterol, bmi):
        """
        Simple rule-based risk scoring
        Returns risk level: 0-30 (low), 31-60 (medium), 61-100 (high)
        """
        risk_score = 0
        
        # Age component (0-25)
        if age > 65:
            risk_score += 25
        elif age > 50:
            risk_score += 15
        elif age > 40:
            risk_score += 10
        
        # Blood pressure component (0-25)
        if bp_systolic > 160:
            risk_score += 25
        elif bp_systolic > 140:
            risk_score += 18
        elif bp_systolic > 120:
            risk_score += 10
        
        # Glucose component (0-25)
        if glucose > 200:
            risk_score += 25
        elif glucose > 150:
            risk_score += 18
        elif glucose > 120:
            risk_score += 10
        
        # Cholesterol component (0-15)
        if cholesterol > 240:
            risk_score += 15
        elif cholesterol > 200:
            risk_score += 10
        elif cholesterol > 160:
            risk_score += 5
        
        # BMI component (0-10)
        if bmi > 35:
            risk_score += 10
        elif bmi > 30:
            risk_score += 7
        elif bmi > 25:
            risk_score += 3
        
        return min(risk_score, 100)
    
    @staticmethod
    def get_risk_level(score):
        """Get risk level from score"""
        if score < 30:
            return "LOW"
        elif score < 60:
            return "MEDIUM"
        else:
            return "HIGH"
