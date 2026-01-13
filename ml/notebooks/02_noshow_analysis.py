"""
Jupyter Notebook: Appointment No-Show Analysis
Run this in Jupyter to analyze and train no-show prediction models
"""

# Cell 1: Imports
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, roc_curve, auc
import os
import sys
import warnings
warnings.filterwarnings('ignore')

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)

print("✅ Imports successful")

# Cell 2: Load Data
data_dir = os.path.join(os.path.dirname(__file__), '../data')
appointments_path = os.path.join(data_dir, 'appointment_data.csv')

df = pd.read_csv(appointments_path)
print(f"Loaded {len(df)} appointment records")
print(f"\nDataset shape: {df.shape}")
print(f"\nFirst few rows:")
print(df.head(10))

# Cell 3: Data Overview
print(f"\nData types:")
print(df.dtypes)
print(f"\nNo-show distribution:")
print(df['no_show'].value_counts())
print(f"\nNo-show rate: {df['no_show'].mean()*100:.2f}%")

# Cell 4: No-Show vs Age
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Age distribution by show-up status
for show_status in [0, 1]:
    data = df[df['no_show'] == show_status]['age']
    label = 'No-Show' if show_status == 1 else 'Show Up'
    axes[0].hist(data, alpha=0.6, label=label, bins=20)

axes[0].set_xlabel('Age')
axes[0].set_ylabel('Count')
axes[0].set_title('Age Distribution by Show-up Status')
axes[0].legend()

# No-show rate by age groups
df['age_group'] = pd.cut(df['age'], bins=[0, 25, 35, 45, 55, 65, 100])
noshow_by_age = df.groupby('age_group')['no_show'].mean() * 100
noshow_by_age.plot(kind='bar', ax=axes[1], color='coral')
axes[1].set_title('No-Show Rate by Age Group')
axes[1].set_ylabel('No-Show Rate (%)')
axes[1].set_xlabel('Age Group')
axes[1].set_xticklabels(axes[1].get_xticklabels(), rotation=45)

plt.tight_layout()
plt.show()

# Cell 5: Appointment Type Impact
fig, ax = plt.subplots(figsize=(10, 6))

appt_type_noshow = pd.crosstab(df['appointment_type'], df['no_show'], normalize='index') * 100
appt_type_noshow.plot(kind='bar', ax=ax, color=['green', 'red'])
ax.set_title('No-Show Rate by Appointment Type')
ax.set_ylabel('Percentage')
ax.set_xlabel('Appointment Type')
ax.legend(['Show Up', 'No-Show'], title='Status')
ax.set_xticklabels(ax.get_xticklabels(), rotation=45)

plt.tight_layout()
plt.show()

# Cell 6: Distance Impact
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Distance distribution
for show_status in [0, 1]:
    data = df[df['no_show'] == show_status]['distance_km']
    label = 'No-Show' if show_status == 1 else 'Show Up'
    axes[0].hist(data, alpha=0.6, label=label, bins=20)

axes[0].set_xlabel('Distance (km)')
axes[0].set_ylabel('Count')
axes[0].set_title('Distance Distribution by Show-up Status')
axes[0].legend()

# No-show rate by distance
df['distance_group'] = pd.cut(df['distance_km'], bins=[0, 5, 10, 20, 50])
noshow_by_dist = df.groupby('distance_group')['no_show'].mean() * 100
noshow_by_dist.plot(kind='bar', ax=axes[1], color='skyblue')
axes[1].set_title('No-Show Rate by Distance')
axes[1].set_ylabel('No-Show Rate (%)')
axes[1].set_xlabel('Distance Group (km)')
axes[1].set_xticklabels(axes[1].get_xticklabels(), rotation=45)

plt.tight_layout()
plt.show()

# Cell 7: Previous No-Show Impact
fig, ax = plt.subplots(figsize=(10, 6))

prev_noshow_impact = pd.crosstab(df['previous_noshow'], df['no_show'], normalize='index') * 100
prev_noshow_impact.plot(kind='bar', ax=ax, color=['green', 'red'])
ax.set_title('Current No-Show Rate by Previous No-Show History')
ax.set_ylabel('Percentage')
ax.set_xlabel('Previous No-Show')
ax.set_xticklabels(['No Previous No-Show', 'Has Previous No-Show'], rotation=45)
ax.legend(['Show Up', 'No-Show'], title='Current Status')

plt.tight_layout()
plt.show()

# Cell 8: Days Until Appointment Impact
fig, ax = plt.subplots(figsize=(10, 6))

df['days_group'] = pd.cut(df['days_until_appointment'], bins=[0, 7, 14, 30, 60])
noshow_by_days = df.groupby('days_group')['no_show'].mean() * 100
noshow_by_days.plot(kind='bar', ax=ax, color='lightcoral')
ax.set_title('No-Show Rate by Days Until Appointment')
ax.set_ylabel('No-Show Rate (%)')
ax.set_xlabel('Days Until Appointment')
ax.set_xticklabels(ax.get_xticklabels(), rotation=45)

plt.tight_layout()
plt.show()

# Cell 9: Model Training - Preprocessing
print("Preparing data for model training...")

# Encode categorical variables
df_encoded = df.copy()
appt_type_map = {'Follow-up': 0, 'Check-up': 1, 'Specialist': 2}
df_encoded['appointment_type'] = df_encoded['appointment_type'].map(appt_type_map)

feature_cols = ['age', 'appointment_hour', 'days_until_appointment', 
                'previous_noshow', 'distance_km', 'appointment_type']
X = df_encoded[feature_cols].values
y = df_encoded['no_show'].values

print(f"Features shape: {X.shape}")
print(f"Target shape: {y.shape}")
print(f"Class distribution: {np.bincount(y)}")

# Cell 10: Train-Test Split and Model Training
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, 
                                                      random_state=42, stratify=y)

print(f"Training set size: {len(X_train)}")
print(f"Test set size: {len(X_test)}")

print("\nTraining Random Forest model...")
rf_model = RandomForestClassifier(n_estimators=100, max_depth=10, 
                                  random_state=42, n_jobs=-1)
rf_model.fit(X_train, y_train)

y_pred = rf_model.predict(X_test)
y_pred_proba = rf_model.predict_proba(X_test)[:, 1]

print("✅ Model training complete!")

# Cell 11: Model Evaluation
accuracy = (y_pred == y_test).mean()
print(f"\nAccuracy: {accuracy:.4f}")

print("\nClassification Report:")
print(classification_report(y_test, y_pred, target_names=['Show Up', 'No-Show']))

print("\nConfusion Matrix:")
cm = confusion_matrix(y_test, y_pred)
print(cm)

# Cell 12: ROC Curve
from sklearn.metrics import roc_auc_score

fig, ax = plt.subplots(figsize=(10, 6))

fpr, tpr, thresholds = roc_curve(y_test, y_pred_proba)
roc_auc = auc(fpr, tpr)

ax.plot(fpr, tpr, color='darkorange', lw=2, label=f'ROC curve (AUC = {roc_auc:.4f})')
ax.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--', label='Random Classifier')
ax.set_xlim([0.0, 1.0])
ax.set_ylim([0.0, 1.05])
ax.set_xlabel('False Positive Rate')
ax.set_ylabel('True Positive Rate')
ax.set_title('ROC Curve - No-Show Prediction')
ax.legend(loc="lower right")

plt.tight_layout()
plt.show()

# Cell 13: Feature Importance
feature_names = feature_cols
importance = dict(zip(feature_names, rf_model.feature_importances_))

fig, ax = plt.subplots(figsize=(10, 6))
features = list(importance.keys())
values = list(importance.values())
ax.barh(features, values)
ax.set_xlabel('Importance')
ax.set_title('Feature Importance in No-Show Prediction Model')
plt.tight_layout()
plt.show()

print("\nFeature Importance:")
for feature, imp in sorted(importance.items(), key=lambda x: x[1], reverse=True):
    print(f"  {feature}: {imp:.4f}")

# Cell 14: Save Model
import joblib

model_dir = os.path.join(os.path.dirname(__file__), '../models')
os.makedirs(model_dir, exist_ok=True)

joblib.dump(rf_model, os.path.join(model_dir, 'noshow_prediction_model.pkl'))

print("✅ Model saved successfully!")

print("\n" + "="*60)
print("Notebook Execution Complete")
print("="*60)
