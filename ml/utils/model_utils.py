"""
Model training and evaluation utilities
"""

import joblib
import numpy as np
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report, mean_squared_error, r2_score
)


class ModelTrainer:
    """Helper class for training and evaluating models"""
    
    @staticmethod
    def train_and_evaluate(model, X_train, y_train, X_test, y_test, task_type='classification'):
        """
        Train model and return evaluation metrics
        
        Args:
            model: sklearn model object
            X_train, y_train: training data
            X_test, y_test: test data
            task_type: 'classification' or 'regression'
        
        Returns:
            dict: evaluation metrics
        """
        # Train
        model.fit(X_train, y_train)
        
        # Predict
        y_pred_train = model.predict(X_train)
        y_pred_test = model.predict(X_test)
        
        # Evaluate
        metrics = {
            'task_type': task_type,
            'train_samples': len(X_train),
            'test_samples': len(X_test),
        }
        
        if task_type == 'classification':
            metrics.update({
                'train_accuracy': accuracy_score(y_train, y_pred_train),
                'test_accuracy': accuracy_score(y_test, y_pred_test),
                'precision': precision_score(y_test, y_pred_test, average='weighted', zero_division=0),
                'recall': recall_score(y_test, y_pred_test, average='weighted', zero_division=0),
                'f1': f1_score(y_test, y_pred_test, average='weighted', zero_division=0),
                'confusion_matrix': confusion_matrix(y_test, y_pred_test).tolist(),
            })
        else:  # regression
            metrics.update({
                'train_r2': r2_score(y_train, y_pred_train),
                'test_r2': r2_score(y_test, y_pred_test),
                'test_mse': mean_squared_error(y_test, y_pred_test),
                'test_rmse': np.sqrt(mean_squared_error(y_test, y_pred_test)),
                'test_mae': np.mean(np.abs(y_test - y_pred_test)),
            })
        
        return model, metrics
    
    @staticmethod
    def get_feature_importance(model, feature_names):
        """Extract feature importance from model"""
        try:
            if hasattr(model, 'feature_importances_'):
                importances = model.feature_importances_
                return dict(zip(feature_names, importances))
            elif hasattr(model, 'coef_'):
                coef = model.coef_
                if len(coef.shape) > 1:
                    coef = coef[0]
                return dict(zip(feature_names, np.abs(coef)))
            else:
                return {}
        except:
            return {}
    
    @staticmethod
    def print_metrics(metrics):
        """Pretty print metrics"""
        print(f"\n{'='*50}")
        print(f"Model Evaluation Metrics")
        print(f"{'='*50}")
        
        for key, value in metrics.items():
            if key not in ['confusion_matrix', 'task_type']:
                if isinstance(value, float):
                    print(f"{key}: {value:.4f}")
                else:
                    print(f"{key}: {value}")
        
        if 'confusion_matrix' in metrics:
            print(f"\nConfusion Matrix:\n{metrics['confusion_matrix']}")
        print(f"{'='*50}\n")


class ModelPersistence:
    """Handle model saving and loading"""
    
    @staticmethod
    def save_model(model, filepath):
        """Save trained model"""
        joblib.dump(model, filepath)
        print(f"Model saved to {filepath}")
    
    @staticmethod
    def load_model(filepath):
        """Load trained model"""
        model = joblib.load(filepath)
        print(f"Model loaded from {filepath}")
        return model
    
    @staticmethod
    def save_metadata(metadata, filepath):
        """Save model metadata"""
        joblib.dump(metadata, filepath)
    
    @staticmethod
    def load_metadata(filepath):
        """Load model metadata"""
        return joblib.load(filepath)
