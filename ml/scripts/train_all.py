"""
Initialize and train all ML models
Run this script to train all models at once
"""

import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.train_disease_risk import train_disease_risk_model
from scripts.train_noshow_prediction import train_noshow_model
from scripts.train_queue_wait import train_queue_wait_model


def train_all_models():
    """Train all ML models"""
    
    print("="*60)
    print("Training All Hospital ML Models")
    print("="*60)
    
    try:
        print("\n[1/3] Training Disease Risk Prediction Model...")
        print("-"*60)
        train_disease_risk_model()
        
        print("\n[2/3] Training Appointment No-Show Prediction Model...")
        print("-"*60)
        train_noshow_model()
        
        print("\n[3/3] Training Queue Wait Time Prediction Model...")
        print("-"*60)
        train_queue_wait_model()
        
        print("\n" + "="*60)
        print("✅ All models trained successfully!")
        print("="*60)
        
    except Exception as e:
        print(f"\n❌ Error during training: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    train_all_models()
