import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.preprocessing import LabelEncoder, StandardScaler
import json

class SmartCyberDataPreprocessor:
    def __init__(self, input_file="data/raw/cybersecurity_attacks.csv", 
                 output_dir="data/processed"):
        self.input_file = Path(input_file)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.label_encoders = {}
        self.scaler = StandardScaler()
        
    def load_data(self):
        """Load the raw dataset"""
        print("\n" + "="*60)
        print("   CYBERSECURITY ATTACK DATASET PREPROCESSING")
        print("="*60)
        print("\nLoading dataset...")
        self.df = pd.read_csv(self.input_file)
        print(f"Loaded {len(self.df)} records")
        return self.df
    
    def create_smart_features(self):
        """Create features with strong predictive power"""
        print("\n" + "="*60)
        print("CREATING SMART FEATURES")
        print("="*60)
        
        # Use Attack Signature as a strong predictor
        print("  Encoding Attack Signature...")
        self.df['signature_pattern_a'] = (self.df['Attack Signature'] == 'Known Pattern A').astype(int)
        self.df['signature_pattern_b'] = (self.df['Attack Signature'] == 'Known Pattern B').astype(int)
        
        # Malware indicators
        print("  Encoding Malware Indicators...")
        self.df['has_ioc'] = (self.df['Malware Indicators'] == 'IoC Detected').astype(int)
        
        # Severity level
        print("  Encoding Severity Level...")
        severity_map = {'Low': 0, 'Medium': 1, 'High': 2}
        self.df['severity_encoded'] = self.df['Severity Level'].map(severity_map)
        
        # Protocol
        print("  Encoding Protocol...")
        protocol_map = {'TCP': 0, 'UDP': 1, 'ICMP': 2}
        self.df['protocol_encoded'] = self.df['Protocol'].map(protocol_map)
        
        # Packet type
        print("  Encoding Packet Type...")
        packet_type_map = {'Control': 0, 'Data': 1}
        self.df['packet_type_encoded'] = self.df['Packet Type'].map(packet_type_map)
        
        # Traffic type
        print("  Encoding Traffic Type...")
        traffic_map = {'DNS': 0, 'HTTP': 1, 'FTP': 2}
        self.df['traffic_type_encoded'] = self.df['Traffic Type'].map(traffic_map)
        
        # Anomaly scores
        print("  Processing Anomaly Scores...")
        self.df['anomaly_high'] = (self.df['Anomaly Scores'] > 75).astype(int)
        self.df['anomaly_medium'] = ((self.df['Anomaly Scores'] > 25) & 
                                      (self.df['Anomaly Scores'] <= 75)).astype(int)
        
        # Alert presence
        print("  Creating Alert features...")
        self.df['has_alert'] = self.df['Alerts/Warnings'].notna().astype(int)
        
        # Port features
        print("  Creating Port features...")
        self.df['is_well_known_dst_port'] = (self.df['Destination Port'] < 1024).astype(int)
        
        # Packet length categories
        print("  Creating Packet Length categories...")
        self.df['large_packet'] = (self.df['Packet Length'] > 1000).astype(int)
        
        # Create interaction features between signature and other features
        print("  Creating interaction features...")
        self.df['sig_a_x_severity'] = self.df['signature_pattern_a'] * self.df['severity_encoded']
        self.df['sig_b_x_severity'] = self.df['signature_pattern_b'] * self.df['severity_encoded']
        self.df['sig_a_x_ioc'] = self.df['signature_pattern_a'] * self.df['has_ioc']
        self.df['sig_b_x_ioc'] = self.df['signature_pattern_b'] * self.df['has_ioc']
        self.df['sig_a_x_protocol'] = self.df['signature_pattern_a'] * self.df['protocol_encoded']
        self.df['sig_b_x_protocol'] = self.df['signature_pattern_b'] * self.df['protocol_encoded']
        
        return self.df
    
    def prepare_features(self):
        """Prepare final feature set"""
        print("\n" + "="*60)
        print("PREPARING FEATURE MATRIX")
        print("="*60)
        
        # Define all features - signature patterns are key predictors
        self.feature_names = [
            # Signature features (most important)
            'signature_pattern_a',
            'signature_pattern_b',
            
            # Security features
            'has_ioc',
            'severity_encoded',
            'has_alert',
            'anomaly_high',
            'anomaly_medium',
            'Anomaly Scores',
            
            # Network features
            'protocol_encoded',
            'traffic_type_encoded',
            'packet_type_encoded',
            
            # Packet features
            'Packet Length',
            'large_packet',
            'is_well_known_dst_port',
            'Source Port',
            'Destination Port',
            
            # Interaction features
            'sig_a_x_severity',
            'sig_b_x_severity',
            'sig_a_x_ioc',
            'sig_b_x_ioc',
            'sig_a_x_protocol',
            'sig_b_x_protocol'
        ]
        
        # Create feature matrix
        X = self.df[self.feature_names].values
        
        # Encode target
        le_target = LabelEncoder()
        y = le_target.fit_transform(self.df['Attack Type'])
        self.label_encoders['target'] = le_target
        
        # Scale features
        print("\n  Scaling features...")
        X = self.scaler.fit_transform(X)
        
        print(f"\nFeature matrix shape: {X.shape}")
        print(f"Target shape: {y.shape}")
        print(f"Number of features: {len(self.feature_names)}")
        
        return X, y
    
    def save_processed_data(self, X, y):
        """Save processed data and metadata"""
        print("\n" + "="*60)
        print("SAVING PROCESSED DATA")
        print("="*60)
        
        # Save processed features and labels
        np.save(self.output_dir / 'X_features.npy', X)
        np.save(self.output_dir / 'y_labels.npy', y)
        print(f"  - Saved features: {self.output_dir / 'X_features.npy'}")
        print(f"  - Saved labels: {self.output_dir / 'y_labels.npy'}")
        
        # Save metadata
        metadata = {
            'feature_names': self.feature_names,
            'num_features': len(self.feature_names),
            'num_samples': len(X),
            'num_classes': len(self.label_encoders['target'].classes_),
            'class_names': list(self.label_encoders['target'].classes_),
            'class_distribution': self.df['Attack Type'].value_counts().to_dict()
        }
        
        with open(self.output_dir / 'metadata.json', 'w') as f:
            json.dump(metadata, f, indent=2)
        print(f"  - Saved metadata: {self.output_dir / 'metadata.json'}")
        
        print("\n" + "="*60)
        print("PREPROCESSING COMPLETE!")
        print("="*60)
        
        print(f"\nFinal Statistics:")
        print(f"  Total Samples: {metadata['num_samples']}")
        print(f"  Total Features: {metadata['num_features']}")
        print(f"  Total Classes: {metadata['num_classes']}")
        print(f"  Classes: {metadata['class_names']}")
        
        return metadata
    
    def run(self):
        """Run the complete preprocessing pipeline"""
        # Load data
        self.load_data()
        
        # Create smart features
        self.create_smart_features()
        
        # Prepare features
        X, y = self.prepare_features()
        
        # Save processed data
        metadata = self.save_processed_data(X, y)
        
        return X, y, metadata


def main():
    preprocessor = SmartCyberDataPreprocessor()
    X, y, metadata = preprocessor.run()
    
    print("\nReady for model training!")
    print(f"   Run: python scripts/train_model.py")


if __name__ == "__main__":
    main()
