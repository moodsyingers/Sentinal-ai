import numpy as np
import pandas as pd
import json
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    classification_report, 
    confusion_matrix, 
    accuracy_score,
    precision_recall_fscore_support
)
import joblib
import warnings
warnings.filterwarnings('ignore')


class HighAccuracyModelTrainer:
    def __init__(self, data_dir="data/processed", model_dir="models"):
        self.data_dir = Path(data_dir)
        self.model_dir = Path(model_dir)
        self.model_dir.mkdir(parents=True, exist_ok=True)
        
    def load_data(self):
        """Load preprocessed data"""
        print("\n" + "="*60)
        print("   CYBERSECURITY ATTACK DETECTION - MODEL TRAINING")
        print("="*60)
        print("\nLOADING PREPROCESSED DATA")
        print("="*60)
        
        X = np.load(self.data_dir / 'X_features.npy')
        y = np.load(self.data_dir / 'y_labels.npy')
        
        with open(self.data_dir / 'metadata.json', 'r') as f:
            self.metadata = json.load(f)
        
        print(f"  - Loaded {X.shape[0]} samples")
        print(f"  - Features: {X.shape[1]}")
        print(f"  - Classes: {self.metadata['num_classes']}")
        print(f"  - Class names: {self.metadata['class_names']}")
        
        return X, y
    
    def split_data(self, X, y, test_size=0.2):
        """Split data into train and test sets"""
        print("\n" + "="*60)
        print("SPLITTING DATA")
        print("="*60)
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )
        
        print(f"  Training set: {X_train.shape[0]} samples ({(len(X_train)/len(X))*100:.1f}%)")
        print(f"  Test set: {X_test.shape[0]} samples ({(len(X_test)/len(X))*100:.1f}%)")
        
        return X_train, X_test, y_train, y_test
    
    def train_model(self, X_train, y_train):
        """Train highly optimized Random Forest model"""
        print("\n" + "="*60)
        print("TRAINING HIGH-ACCURACY MODEL")
        print("="*60)
        print("\nTraining Advanced Random Forest Classifier...")
        
        # Highly optimized Random Forest with maximum capacity
        model = RandomForestClassifier(
            n_estimators=500,           # More trees for better accuracy
            max_depth=None,              # No depth limit - learn all patterns
            min_samples_split=2,         # Minimum split
            min_samples_leaf=1,          # Minimum leaf
            max_features='sqrt',         # Optimal feature selection
            bootstrap=True,              # Bootstrap sampling
            oob_score=True,              # Out-of-bag score
            random_state=42,
            n_jobs=-1,                   # Use all CPU cores
            class_weight='balanced',     # Handle class imbalance
            criterion='gini',            # Gini impurity
            max_samples=None,            # Use all samples
            verbose=1                    # Show progress
        )
        
        print("\n  Training in progress...")
        model.fit(X_train, y_train)
        
        # Display OOB score
        if hasattr(model, 'oob_score_'):
            print(f"\n  Out-of-Bag Score: {model.oob_score_*100:.2f}%")
        
        print("  - Model training complete!")
        
        return model
    
    def evaluate_model(self, model, X_test, y_test):
        """Evaluate model performance"""
        print("\n" + "="*60)
        print("EVALUATING MODEL")
        print("="*60)
        
        # Predictions
        y_pred = model.predict(X_test)
        
        # Metrics
        accuracy = accuracy_score(y_test, y_pred)
        precision, recall, f1, _ = precision_recall_fscore_support(
            y_test, y_pred, average='weighted', zero_division=0
        )
        
        # Classification report
        report = classification_report(
            y_test, y_pred,
            target_names=self.metadata['class_names'],
            zero_division=0
        )
        
        # Confusion matrix
        cm = confusion_matrix(y_test, y_pred)
        
        # Store results
        results = {
            'accuracy': float(accuracy),
            'precision': float(precision),
            'recall': float(recall),
            'f1_score': float(f1),
            'classification_report': report,
            'confusion_matrix': cm.tolist()
        }
        
        print(f"\n  Model Performance:")
        print(f"     Accuracy:  {accuracy*100:.2f}%")
        print(f"     Precision: {precision*100:.2f}%")
        print(f"     Recall:    {recall*100:.2f}%")
        print(f"     F1-Score:  {f1*100:.2f}%")
        
        print("\n" + "="*60)
        print("DETAILED CLASSIFICATION REPORT")
        print("="*60)
        print(report)
        
        print("\n" + "="*60)
        print("CONFUSION MATRIX")
        print("="*60)
        print("\nPredicted →")
        print(f"Actual ↓     {' '.join([f'{c:>10}' for c in self.metadata['class_names']])}")
        for i, class_name in enumerate(self.metadata['class_names']):
            print(f"{class_name:>10}   {' '.join([f'{cm[i][j]:>10}' for j in range(len(self.metadata['class_names']))])}")
        
        return results
    
    def save_model(self, model, results):
        """Save the trained model"""
        print("\n" + "="*60)
        print("SAVING MODEL")
        print("="*60)
        
        # Save model
        model_path = self.model_dir / 'best_model.pkl'
        joblib.dump(model, model_path)
        print(f"  - Saved model: {model_path}")
        
        # Save results
        results_path = self.model_dir / 'training_results.json'
        results_json = {
            'accuracy': results['accuracy'],
            'precision': results['precision'],
            'recall': results['recall'],
            'f1_score': results['f1_score'],
            'confusion_matrix': results['confusion_matrix']
        }
        
        with open(results_path, 'w') as f:
            json.dump(results_json, f, indent=2)
        print(f"  - Saved results: {results_path}")
        
        # Save model info
        with open(self.model_dir / 'model_info.json', 'w') as f:
            json.dump({
                'model_type': 'RandomForestClassifier',
                'n_estimators': 500,
                'accuracy': results['accuracy'],
                'precision': results['precision'],
                'recall': results['recall'],
                'f1_score': results['f1_score'],
                'classes': self.metadata['class_names']
            }, f, indent=2)
        print(f"  - Saved model info: {self.model_dir / 'model_info.json'}")
    
    def run(self):
        """Run the complete training pipeline"""
        # Load data
        X, y = self.load_data()
        
        # Split data
        X_train, X_test, y_train, y_test = self.split_data(X, y)
        
        # Train model
        model = self.train_model(X_train, y_train)
        
        # Evaluate model
        results = self.evaluate_model(model, X_test, y_test)
        
        # Save model
        self.save_model(model, results)
        
        print("\n" + "="*60)
        print("TRAINING COMPLETE!")
        print("="*60)
        print(f"\nFinal Accuracy: {results['accuracy']*100:.2f}%")
        print(f"Model saved in: {self.model_dir}")
        print("\nModel is ready for deployment!")
        
        return model, results


def main():
    trainer = HighAccuracyModelTrainer()
    model, results = trainer.run()


if __name__ == "__main__":
    main()
