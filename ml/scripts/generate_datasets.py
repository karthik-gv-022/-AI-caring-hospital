"""
Generate sample datasets for training ML models
"""

import pandas as pd
import numpy as np
from faker import Faker
import csv
import os
from datetime import datetime, timedelta


def generate_patient_health_data(n_samples=1000):
    """Generate patient health data for disease risk prediction"""
    
    fake = Faker()
    np.random.seed(42)
    
    data = []
    
    for i in range(n_samples):
        age = np.random.randint(20, 85)
        
        # Blood pressure
        systolic = np.random.randint(100, 180)
        diastolic = np.random.randint(60, 110)
        bp = f"{systolic}/{diastolic}"
        
        # Health metrics
        glucose = np.random.randint(70, 300)
        cholesterol = np.random.randint(130, 300)
        bmi = np.random.uniform(18, 40)
        heart_rate = np.random.randint(60, 120)
        
        # Risk factors
        smoking = np.random.choice(['Yes', 'No'], p=[0.3, 0.7])
        diabetes = np.random.choice(['Yes', 'No'], p=[0.2, 0.8])
        
        # Disease risk (label)
        risk_factors = 0
        if age > 60:
            risk_factors += 1
        if glucose > 150:
            risk_factors += 1
        if cholesterol > 200:
            risk_factors += 1
        if bmi > 30:
            risk_factors += 1
        if systolic > 140:
            risk_factors += 1
        if smoking == 'Yes':
            risk_factors += 1
        
        if risk_factors >= 4:
            disease_risk = 'High'
        elif risk_factors >= 2:
            disease_risk = 'Medium'
        else:
            disease_risk = 'Low'
        
        data.append({
            'patient_id': f'P{1000+i}',
            'age': age,
            'blood_pressure': bp,
            'glucose': glucose,
            'cholesterol': cholesterol,
            'bmi': round(bmi, 2),
            'heart_rate': heart_rate,
            'smoking': smoking,
            'diabetes': diabetes,
            'disease_risk': disease_risk,
            'created_at': (datetime.now() - timedelta(days=np.random.randint(1, 365))).isoformat()
        })
    
    return pd.DataFrame(data)


def generate_appointment_data(n_samples=800):
    """Generate appointment data for no-show prediction"""
    
    fake = Faker()
    np.random.seed(42)
    
    data = []
    
    for i in range(n_samples):
        age = np.random.randint(18, 85)
        
        # Appointment details
        appointment_date = datetime.now() + timedelta(days=np.random.randint(1, 60))
        appointment_hour = np.random.randint(8, 17)
        days_until = (appointment_date.date() - datetime.now().date()).days
        
        # Distance
        distance_km = np.random.uniform(0.5, 50)
        
        # Type
        appointment_type = np.random.choice(['Follow-up', 'Check-up', 'Specialist'], p=[0.3, 0.5, 0.2])
        
        # No-show prediction (patients with previous no-shows are more likely to miss)
        previous_noshow = np.random.choice([0, 1], p=[0.8, 0.2])
        
        if previous_noshow == 1:
            no_show = np.random.choice([0, 1], p=[0.3, 0.7])
        else:
            no_show = np.random.choice([0, 1], p=[0.9, 0.1])
        
        data.append({
            'appointment_id': f'A{10000+i}',
            'patient_id': f'P{1000+i}',
            'age': age,
            'appointment_date': appointment_date.isoformat(),
            'appointment_hour': appointment_hour,
            'days_until_appointment': days_until,
            'distance_km': round(distance_km, 2),
            'appointment_type': appointment_type,
            'previous_noshow': previous_noshow,
            'no_show': no_show,
        })
    
    return pd.DataFrame(data)


def generate_queue_data(n_samples=500):
    """Generate queue data for wait time prediction"""
    
    np.random.seed(42)
    
    data = []
    
    for i in range(n_samples):
        patients_in_queue = np.random.randint(1, 20)
        avg_service_time = np.random.uniform(10, 60)
        
        hour = np.random.randint(8, 17)
        day_of_week = np.random.randint(0, 5)  # 0=Mon, 4=Fri
        
        doctor_experience = np.random.randint(1, 30)
        
        appointment_type = np.random.choice(['Regular', 'Urgent', 'Follow-up'])
        
        # Wait time calculation
        wait_time = (
            patients_in_queue * avg_service_time / 10 +
            avg_service_time * 0.5 -
            doctor_experience * 0.3 +
            np.random.normal(0, 10)
        )
        wait_time = max(wait_time, 0)
        
        data.append({
            'queue_id': f'Q{10000+i}',
            'timestamp': (datetime.now() - timedelta(hours=np.random.randint(1, 720))).isoformat(),
            'patients_in_queue': patients_in_queue,
            'avg_service_time_minutes': round(avg_service_time, 2),
            'hour_of_day': hour,
            'day_of_week': day_of_week,
            'doctor_id': f'D{np.random.randint(1, 20)}',
            'doctor_experience_years': doctor_experience,
            'appointment_type': appointment_type,
            'actual_wait_time_minutes': round(wait_time, 2),
        })
    
    return pd.DataFrame(data)


def save_datasets():
    """Save all datasets to CSV files"""
    
    data_dir = os.path.join(os.path.dirname(__file__), '../data')
    os.makedirs(data_dir, exist_ok=True)
    
    print("Generating datasets...")
    
    # Patient health data
    print("  - Generating patient health data...")
    patient_health = generate_patient_health_data(1000)
    patient_health_path = os.path.join(data_dir, 'patient_health_data.csv')
    patient_health.to_csv(patient_health_path, index=False)
    print(f"    ✅ Saved to {patient_health_path}")
    
    # Appointment data
    print("  - Generating appointment data...")
    appointments = generate_appointment_data(800)
    appointments_path = os.path.join(data_dir, 'appointment_data.csv')
    appointments.to_csv(appointments_path, index=False)
    print(f"    ✅ Saved to {appointments_path}")
    
    # Queue data
    print("  - Generating queue data...")
    queue = generate_queue_data(500)
    queue_path = os.path.join(data_dir, 'queue_data.csv')
    queue.to_csv(queue_path, index=False)
    print(f"    ✅ Saved to {queue_path}")
    
    print("\n✅ All datasets generated successfully!")
    print(f"\nDatasets saved to: {data_dir}")
    
    # Print sample statistics
    print("\n" + "="*60)
    print("Dataset Statistics")
    print("="*60)
    
    print("\nPatient Health Data:")
    print(f"  - Records: {len(patient_health)}")
    print(f"  - Disease Risk Distribution:")
    print(patient_health['disease_risk'].value_counts().to_string())
    
    print("\nAppointment Data:")
    print(f"  - Records: {len(appointments)}")
    print(f"  - No-show Rate: {appointments['no_show'].mean()*100:.2f}%")
    
    print("\nQueue Data:")
    print(f"  - Records: {len(queue)}")
    print(f"  - Average Wait Time: {queue['actual_wait_time_minutes'].mean():.2f} minutes")
    
    return patient_health_path, appointments_path, queue_path


if __name__ == "__main__":
    save_datasets()
