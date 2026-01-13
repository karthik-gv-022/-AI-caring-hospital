"""
Jupyter Notebook: Queue Wait Time Analysis
Run this in Jupyter to analyze and train queue prediction models
"""

# Cell 1: Imports
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import RandomForestRegressor
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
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
queue_path = os.path.join(data_dir, 'queue_data.csv')

df = pd.read_csv(queue_path)
print(f"Loaded {len(df)} queue records")
print(f"\nDataset shape: {df.shape}")
print(f"\nFirst few rows:")
print(df.head(10))

# Cell 3: Data Overview
print(f"\nData types:")
print(df.dtypes)
print(f"\nBasic statistics:")
print(df.describe())
print(f"\nWait time statistics:")
print(df['actual_wait_time_minutes'].describe())

# Cell 4: Wait Time Distribution
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Histogram
axes[0].hist(df['actual_wait_time_minutes'], bins=30, color='skyblue', edgecolor='black')
axes[0].set_xlabel('Wait Time (minutes)')
axes[0].set_ylabel('Frequency')
axes[0].set_title('Distribution of Queue Wait Times')
axes[0].axvline(df['actual_wait_time_minutes'].mean(), color='red', 
               linestyle='--', label=f'Mean: {df["actual_wait_time_minutes"].mean():.1f}')
axes[0].legend()

# Box plot
axes[1].boxplot(df['actual_wait_time_minutes'])
axes[1].set_ylabel('Wait Time (minutes)')
axes[1].set_title('Box Plot of Wait Times')

plt.tight_layout()
plt.show()

# Cell 5: Queue Length Impact
fig, ax = plt.subplots(figsize=(10, 6))

queue_impact = df.groupby('patients_in_queue')['actual_wait_time_minutes'].mean()
ax.scatter(queue_impact.index, queue_impact.values, s=100, alpha=0.6)
ax.plot(queue_impact.index, queue_impact.values, alpha=0.5)
ax.set_xlabel('Patients in Queue')
ax.set_ylabel('Average Wait Time (minutes)')
ax.set_title('Impact of Queue Length on Wait Time')
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.show()

# Cell 6: Service Time Impact
fig, ax = plt.subplots(figsize=(10, 6))

# Create service time bins
df['service_time_bin'] = pd.cut(df['avg_service_time_minutes'], bins=5)
service_impact = df.groupby('service_time_bin', observed=True)['actual_wait_time_minutes'].mean()

service_impact.plot(kind='bar', ax=ax, color='lightcoral')
ax.set_xlabel('Average Service Time (minutes)')
ax.set_ylabel('Average Wait Time (minutes)')
ax.set_title('Impact of Service Time on Total Wait Time')
ax.set_xticklabels(ax.get_xticklabels(), rotation=45)

plt.tight_layout()
plt.show()

# Cell 7: Time of Day Impact
fig, ax = plt.subplots(figsize=(10, 6))

time_impact = df.groupby('hour_of_day')['actual_wait_time_minutes'].mean()
ax.plot(time_impact.index, time_impact.values, marker='o', linewidth=2, markersize=8, color='green')
ax.fill_between(time_impact.index, time_impact.values, alpha=0.3, color='green')
ax.set_xlabel('Hour of Day')
ax.set_ylabel('Average Wait Time (minutes)')
ax.set_title('Wait Time by Hour of Day')
ax.set_xticks(range(8, 17))
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.show()

# Cell 8: Day of Week Impact
fig, ax = plt.subplots(figsize=(10, 6))

day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
day_impact = df.groupby('day_of_week')['actual_wait_time_minutes'].mean()

ax.bar(range(len(day_impact)), day_impact.values, color='lightblue', edgecolor='navy')
ax.set_xticks(range(len(day_impact)))
ax.set_xticklabels(day_names, rotation=45)
ax.set_ylabel('Average Wait Time (minutes)')
ax.set_title('Wait Time by Day of Week')

plt.tight_layout()
plt.show()

# Cell 9: Doctor Experience Impact
fig, ax = plt.subplots(figsize=(10, 6))

df['exp_group'] = pd.cut(df['doctor_experience_years'], bins=5)
exp_impact = df.groupby('exp_group', observed=True)['actual_wait_time_minutes'].mean()

exp_impact.plot(kind='bar', ax=ax, color='mediumpurple')
ax.set_xlabel('Doctor Experience (years)')
ax.set_ylabel('Average Wait Time (minutes)')
ax.set_title('Impact of Doctor Experience on Wait Time')
ax.set_xticklabels(ax.get_xticklabels(), rotation=45)

plt.tight_layout()
plt.show()

# Cell 10: Appointment Type Impact
fig, ax = plt.subplots(figsize=(10, 6))

appt_impact = df.groupby('appointment_type')['actual_wait_time_minutes'].mean()
appt_impact.plot(kind='bar', ax=ax, color='gold', edgecolor='black')
ax.set_xlabel('Appointment Type')
ax.set_ylabel('Average Wait Time (minutes)')
ax.set_title('Wait Time by Appointment Type')
ax.set_xticklabels(ax.get_xticklabels(), rotation=45)

plt.tight_layout()
plt.show()

# Cell 11: Correlation Analysis
numeric_cols = ['patients_in_queue', 'avg_service_time_minutes', 'hour_of_day', 
                'doctor_experience_years', 'actual_wait_time_minutes']
correlation_matrix = df[numeric_cols].corr()

fig, ax = plt.subplots(figsize=(10, 8))
sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0, 
            square=True, fmt='.2f', ax=ax)
ax.set_title('Correlation Matrix - Queue Metrics')
plt.tight_layout()
plt.show()

# Cell 12: Model Training - Preprocessing
print("Preparing data for model training...")

feature_cols = ['patients_in_queue', 'avg_service_time_minutes', 'hour_of_day',
                'day_of_week', 'doctor_experience_years']

# Encode categorical
df_encoded = df.copy()
appt_type_map = {'Regular': 0, 'Urgent': 1, 'Follow-up': 2}
df_encoded['appointment_type'] = df_encoded['appointment_type'].map(appt_type_map)
feature_cols.append('appointment_type')

X = df_encoded[feature_cols].values
y = df_encoded['actual_wait_time_minutes'].values

print(f"Features shape: {X.shape}")
print(f"Target shape: {y.shape}")
print(f"Target statistics: mean={y.mean():.2f}, std={y.std():.2f}")

# Cell 13: Train-Test Split and Model Training
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

print(f"Training set size: {len(X_train)}")
print(f"Test set size: {len(X_test)}")

print("\nTraining XGBoost Regressor model...")
xgb_model = xgb.XGBRegressor(n_estimators=100, max_depth=5, learning_rate=0.1, 
                             random_state=42, n_jobs=-1)
xgb_model.fit(X_train, y_train)

y_pred = xgb_model.predict(X_test)

print("✅ Model training complete!")

# Cell 14: Model Evaluation
r2 = r2_score(y_test, y_pred)
rmse = np.sqrt(mean_squared_error(y_test, y_pred))
mae = mean_absolute_error(y_test, y_pred)

print(f"\nModel Performance:")
print(f"  R² Score: {r2:.4f}")
print(f"  RMSE: {rmse:.4f} minutes")
print(f"  MAE: {mae:.4f} minutes")

# Cell 15: Actual vs Predicted
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Scatter plot
axes[0].scatter(y_test, y_pred, alpha=0.5)
axes[0].plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 
            'r--', lw=2, label='Perfect Prediction')
axes[0].set_xlabel('Actual Wait Time (minutes)')
axes[0].set_ylabel('Predicted Wait Time (minutes)')
axes[0].set_title('Actual vs Predicted Wait Times')
axes[0].legend()
axes[0].grid(True, alpha=0.3)

# Residuals
residuals = y_test - y_pred
axes[1].scatter(y_pred, residuals, alpha=0.5)
axes[1].axhline(y=0, color='r', linestyle='--', lw=2)
axes[1].set_xlabel('Predicted Wait Time (minutes)')
axes[1].set_ylabel('Residuals (minutes)')
axes[1].set_title('Residual Plot')
axes[1].grid(True, alpha=0.3)

plt.tight_layout()
plt.show()

# Cell 16: Feature Importance
feature_names = feature_cols
importance = dict(zip(feature_names, xgb_model.feature_importances_))

fig, ax = plt.subplots(figsize=(10, 6))
features = list(importance.keys())
values = list(importance.values())
ax.barh(features, values)
ax.set_xlabel('Importance')
ax.set_title('Feature Importance in Queue Wait Time Model')
plt.tight_layout()
plt.show()

print("\nFeature Importance:")
for feature, imp in sorted(importance.items(), key=lambda x: x[1], reverse=True):
    print(f"  {feature}: {imp:.4f}")

# Cell 17: Save Model
import joblib

model_dir = os.path.join(os.path.dirname(__file__), '../models')
os.makedirs(model_dir, exist_ok=True)

joblib.dump(xgb_model, os.path.join(model_dir, 'queue_wait_model.pkl'))

print("✅ Model saved successfully!")

print("\n" + "="*60)
print("Notebook Execution Complete")
print("="*60)
