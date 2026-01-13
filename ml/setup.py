"""
ML Setup and Configuration Guide
Follow these steps to set up the ML module
"""

import os
import sys
import subprocess


def install_dependencies():
    """Install ML dependencies"""
    print("Installing ML dependencies...")
    
    ml_dir = os.path.dirname(__file__)
    requirements_path = os.path.join(ml_dir, 'requirements.txt')
    
    try:
        subprocess.check_call([
            sys.executable, '-m', 'pip', 'install', '-r', requirements_path
        ])
        print("✅ Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        return False


def generate_sample_datasets():
    """Generate sample datasets for training"""
    print("\nGenerating sample datasets...")
    
    try:
        from scripts.generate_datasets import save_datasets
        save_datasets()
        print("✅ Sample datasets generated successfully!")
        return True
    except Exception as e:
        print(f"❌ Error generating datasets: {e}")
        return False


def train_all_models():
    """Train all ML models"""
    print("\nTraining ML models...")
    
    try:
        from scripts.train_all import train_all_models
        train_all_models()
        print("✅ All models trained successfully!")
        return True
    except Exception as e:
        print(f"❌ Error training models: {e}")
        return False


def verify_setup():
    """Verify ML setup is complete"""
    print("\nVerifying setup...")
    
    ml_dir = os.path.dirname(__file__)
    models_dir = os.path.join(ml_dir, 'models')
    data_dir = os.path.join(ml_dir, 'data')
    
    checks = {
        'ML directory': os.path.exists(ml_dir),
        'Models directory': os.path.exists(models_dir),
        'Data directory': os.path.exists(data_dir),
        'Disease risk model': os.path.exists(os.path.join(models_dir, 'disease_risk_model.pkl')),
        'No-show model': os.path.exists(os.path.join(models_dir, 'noshow_prediction_model.pkl')),
        'Queue wait model': os.path.exists(os.path.join(models_dir, 'queue_wait_model.pkl')),
        'Patient health data': os.path.exists(os.path.join(data_dir, 'patient_health_data.csv')),
        'Appointment data': os.path.exists(os.path.join(data_dir, 'appointment_data.csv')),
        'Queue data': os.path.exists(os.path.join(data_dir, 'queue_data.csv')),
    }
    
    print("\nSetup Status:")
    print("="*50)
    
    all_good = True
    for check_name, passed in checks.items():
        status = "✅" if passed else "❌"
        print(f"{status} {check_name}")
        if not passed:
            all_good = False
    
    print("="*50)
    
    if all_good:
        print("\n✅ ML module is ready to use!")
        return True
    else:
        print("\n⚠️  Some components are missing. Run setup() to complete.")
        return False


def setup():
    """Complete ML setup"""
    print("\n" + "="*60)
    print("ML Module Setup")
    print("="*60)
    
    # Step 1: Install dependencies
    if not install_dependencies():
        print("❌ Setup failed at dependency installation")
        return False
    
    # Step 2: Generate datasets
    if not generate_sample_datasets():
        print("⚠️  Warning: Could not generate datasets")
    
    # Step 3: Train models
    if not train_all_models():
        print("❌ Setup failed at model training")
        return False
    
    # Step 4: Verify
    print()
    return verify_setup()


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == 'setup':
            setup()
        elif command == 'verify':
            verify_setup()
        elif command == 'train':
            train_all_models()
        elif command == 'data':
            generate_sample_datasets()
        else:
            print(f"Unknown command: {command}")
            print("Usage: python setup.py [setup|verify|train|data]")
    else:
        print("ML Module Setup")
        print("-" * 60)
        print("\nUsage: python setup.py [command]")
        print("\nCommands:")
        print("  setup     - Complete ML setup (install, generate data, train)")
        print("  verify    - Verify setup status")
        print("  train     - Train models")
        print("  data      - Generate sample datasets")
        print("\nExample: python ml/setup.py setup")
