"""
Jupyter Notebook: Disease Risk Analysis and Model Training
Run this in Jupyter to explore and train disease risk prediction models
"""

# Cell 1: Imports
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import RandomForestClassifier
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
import os
import sys

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)

print("✅ Imports successful")

# Cell 2: Load Data
data_dir = os.path.join(os.path.dirname(__file__), '../data')
patient_health_path = os.path.join(data_dir, 'patient_health_data.csv')

df = pd.read_csv(patient_health_path)
print(f"Loaded {len(df)} patient records")
print(f"\nDataset shape: {df.shape}")
print(f"\nFirst few rows:")
print(df.head())

# Cell 3: Data Overview
print(f"\nData types:")
print(df.dtypes)
print(f"\nMissing values:")
print(df.isnull().sum())
print(f"\nBasic statistics:")
print(df.describe())

# Cell 4: Disease Risk Distribution
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Risk distribution
risk_counts = df['disease_risk'].value_counts()
axes[0].bar(risk_counts.index, risk_counts.values, color=['green', 'orange', 'red'])
axes[0].set_title('Disease Risk Distribution')
axes[0].set_ylabel('Count')
axes[0].set_xlabel('Risk Level')

# Percentage
risk_pct = df['disease_risk'].value_counts(normalize=True) * 100
axes[1].pie(risk_pct.values, labels=risk_pct.index, autopct='%1.1f%%', 
            colors=['green', 'orange', 'red'])
axes[1].set_title('Disease Risk Percentage')

plt.tight_layout()
plt.show()

# Cell 5: Age vs Disease Risk
fig, ax = plt.subplots(figsize=(12, 6))

for risk_level in ['Low', 'Medium', 'High']:
    data = df[df['disease_risk'] == risk_level]['age']
    ax.hist(data, alpha=0.6, label=risk_level, bins=20)

ax.set_xlabel('Age')
ax.set_ylabel('Count')
ax.set_title('Age Distribution by Disease Risk')
ax.legend()
plt.show()

# Cell 6: Health Metrics by Risk Level
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

metrics = [('age', 'Age'), ('glucose', 'Glucose Level'), 
           ('cholesterol', 'Cholesterol'), ('bmi', 'BMI')]

for idx, (metric, title) in enumerate(metrics):
    ax = axes[idx // 2, idx % 2]
    df.boxplot(column=metric, by='disease_risk', ax=ax)
    ax.set_title(f'{title} by Disease Risk')
    ax.set_xlabel('Disease Risk')
    ax.set_ylabel(title)

plt.suptitle('')
plt.tight_layout()
plt.show()

# Cell 7: Smoking and Diabetes Impact
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Smoking
smoking_risk = pd.crosstab(df['smoking'], df['disease_risk'], normalize='index') * 100
smoking_risk.plot(kind='bar', ax=axes[0], color=['green', 'orange', 'red'])
axes[0].set_title('Disease Risk by Smoking Status')
axes[0].set_ylabel('Percentage')
axes[0].set_xlabel('Smoking')
axes[0].legend(title='Disease Risk')

# Diabetes
diabetes_risk = pd.crosstab(df['diabetes'], df['disease_risk'], normalize='index') * 100
diabetes_risk.plot(kind='bar', ax=axes[1], color=['green', 'orange', 'red'])
axes[1].set_title('Disease Risk by Diabetes Status')
axes[1].set_ylabel('Percentage')
axes[1].set_xlabel('Diabetes')
axes[1].legend(title='Disease Risk')

plt.tight_layout()
plt.show()

# Cell 8: Correlation Analysis
numeric_cols = ['age', 'glucose', 'cholesterol', 'bmi', 'heart_rate']
correlation_matrix = df[numeric_cols].corr()

plt.figure(figsize=(10, 8))
sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0, 
            square=True, fmt='.2f')
plt.title('Correlation Matrix of Health Metrics')
plt.tight_layout()
plt.show()

# Cell 9: Model Training - Preprocessing
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.data_preprocessor import DataPreprocessor
from utils.model_utils import ModelTrainer

print("Preprocessing data...")
preprocessor = DataPreprocessor()
X = preprocessor.preprocess_patient_data(df)

# Encode target
y = pd.factorize(df['disease_risk'])[0]

# Normalize
X_normalized = preprocessor.normalize_features(X, fit=True)

print(f"Features shape: {X_normalized.shape}")
print(f"Target shape: {y.shape}")

# Cell 10: Model Training - Split and Train
X_train, X_test, y_train, y_test = preprocessor.split_data(X_normalized, y, test_size=0.2)

print("Training XGBoost model...")
xgb_model = xgb.XGBClassifier(n_estimators=100, max_depth=6, learning_rate=0.1, random_state=42)
xgb_model.fit(X_train, y_train)

y_pred = xgb_model.predict(X_test)

print("\n✅ Model Training Complete")
print(f"\nAccuracy: {(y_pred == y_test).mean():.4f}")

# Cell 11: Model Evaluation
print("\nClassification Report:")
print(classification_report(y_test, y_pred, target_names=['Low', 'Medium', 'High']))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

# Cell 12: Feature Importance
feature_names = preprocessor.feature_names
importance = dict(zip(feature_names, xgb_model.feature_importances_))

fig, ax = plt.subplots(figsize=(10, 6))
features = list(importance.keys())
values = list(importance.values())
ax.barh(features, values)
ax.set_xlabel('Importance')
ax.set_title('Feature Importance in Disease Risk Model')
plt.tight_layout()
plt.show()

print("\nFeature Importance:")
for feature, imp in sorted(importance.items(), key=lambda x: x[1], reverse=True):
    print(f"  {feature}: {imp:.4f}")

# Cell 13: Save Model
import joblib

model_dir = os.path.join(os.path.dirname(__file__), '../models')
os.makedirs(model_dir, exist_ok=True)

joblib.dump(xgb_model, os.path.join(model_dir, 'disease_risk_model.pkl'))
preprocessor.save(os.path.join(model_dir, 'disease_risk_preprocessor.pkl'))

print("✅ Model saved successfully!")

print("\n" + "="*60)
print("Notebook Execution Complete")
print("="*60)
