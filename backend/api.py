"""
Flask Backend API for Cyber Attack Detection
Serves the ML model predictions via REST API
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import numpy as np
import json
from pathlib import Path

app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# Load model and metadata (paths relative to project root)
BASE_DIR = Path(__file__).parent.parent  # Go up to project root
MODEL_PATH = BASE_DIR / "models" / "best_model.pkl"
METADATA_PATH = BASE_DIR / "data" / "processed" / "metadata.json"
MODEL_INFO_PATH = BASE_DIR / "models" / "model_info.json"

model = None
metadata = None
model_info = None

def load_model():
    """Load the trained model and metadata"""
    global model, metadata, model_info
    
    try:
        if MODEL_PATH.exists():
            model = joblib.load(MODEL_PATH)
            print("Model loaded successfully")
        else:
            print("Model file not found")
            
        if METADATA_PATH.exists():
            with open(METADATA_PATH) as f:
                metadata = json.load(f)
            print("Metadata loaded successfully")
            
        if MODEL_INFO_PATH.exists():
            with open(MODEL_INFO_PATH) as f:
                model_info = json.load(f)
            print("Model info loaded successfully")
            
        return True
    except Exception as e:
        print(f"Error loading model: {e}")
        return False

def prepare_features(data):
    """Convert user input to model features"""
    
    # Extract user inputs
    source_port = int(data.get('sourcePort', 12345))
    dest_port = int(data.get('destinationPort', 80))
    protocol = data.get('protocol', 'TCP')
    traffic_type = data.get('trafficType', 'HTTP')
    packet_type = data.get('packetType', 'Data')
    packet_length = int(data.get('packetLength', 500))
    anomaly_score = float(data.get('anomalyScore', 50))
    severity = data.get('severity', 'Medium')
    has_alert = data.get('hasAlert', True)
    has_ioc = data.get('hasIoC', False)
    sig_pattern_a = data.get('signaturePatternA', False)
    sig_pattern_b = data.get('signaturePatternB', False)
    
    # Calculate derived features
    is_well_known_dst = 1 if dest_port < 1024 else 0
    large_packet = 1 if packet_length > 1000 else 0
    anomaly_high = 1 if anomaly_score > 75 else 0
    anomaly_medium = 1 if 25 < anomaly_score <= 75 else 0
    
    # Encode categorical features
    protocol_encoded = {'TCP': 0, 'UDP': 1, 'ICMP': 2}.get(protocol, 0)
    traffic_type_encoded = {'DNS': 0, 'HTTP': 1, 'FTP': 2}.get(traffic_type, 1)
    packet_type_encoded = 0 if packet_type == 'Control' else 1
    severity_encoded = {'Low': 0, 'Medium': 1, 'High': 2}.get(severity, 1)
    
    # Convert booleans to integers
    has_alert_int = 1 if has_alert else 0
    has_ioc_int = 1 if has_ioc else 0
    sig_a_int = 1 if sig_pattern_a else 0
    sig_b_int = 1 if sig_pattern_b else 0
    
    # Create feature vector (22 features in correct order)
    features = [
        sig_a_int,                          # signature_pattern_a
        sig_b_int,                          # signature_pattern_b
        has_ioc_int,                        # has_ioc
        severity_encoded,                   # severity_encoded
        has_alert_int,                      # has_alert
        anomaly_high,                       # anomaly_high
        anomaly_medium,                     # anomaly_medium
        anomaly_score,                      # Anomaly Scores
        protocol_encoded,                   # protocol_encoded
        traffic_type_encoded,               # traffic_type_encoded
        packet_type_encoded,                # packet_type_encoded
        packet_length,                      # Packet Length
        large_packet,                       # large_packet
        is_well_known_dst,                  # is_well_known_dst_port
        source_port,                        # Source Port
        dest_port,                          # Destination Port
        sig_a_int * severity_encoded,       # sig_a_x_severity
        sig_b_int * severity_encoded,       # sig_b_x_severity
        sig_a_int * has_ioc_int,           # sig_a_x_ioc
        sig_b_int * has_ioc_int,           # sig_b_x_ioc
        sig_a_int * protocol_encoded,       # sig_a_x_protocol
        sig_b_int * protocol_encoded        # sig_b_x_protocol
    ]
    
    return features

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': model is not None,
        'metadata_loaded': metadata is not None
    })

@app.route('/api/model-info', methods=['GET'])
def get_model_info():
    """Get model information"""
    if model_info:
        return jsonify(model_info)
    return jsonify({'error': 'Model info not available'}), 404

@app.route('/api/predict', methods=['POST'])
def predict():
    """Predict attack type from network features"""
    try:
        if model is None:
            return jsonify({'error': 'Model not loaded'}), 500
        
        data = request.json
        
        # Prepare features
        features = prepare_features(data)
        
        # Make prediction
        prediction = model.predict([features])[0]
        probabilities = model.predict_proba([features])[0]
        
        # Get attack type name
        attack_type = metadata['class_names'][prediction]
        
        # Prepare response
        response = {
            'attackType': attack_type,
            'confidence': float(max(probabilities) * 100),
            'probabilities': {
                class_name: float(prob * 100)
                for class_name, prob in zip(metadata['class_names'], probabilities)
            },
            'prediction': int(prediction)
        }
        
        return jsonify(response)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/attack-info/<attack_type>', methods=['GET'])
def get_attack_info(attack_type):
    """Get detailed information about an attack type"""
    
    attack_details = {
        'DDoS': {
            'name': 'Distributed Denial of Service',
            'description': 'Overwhelms target systems with massive traffic from multiple sources, rendering services unavailable.',
            'indicators': [
                'High packet rates',
                'Small packet sizes (64-512 bytes)',
                'UDP/ICMP protocols',
                'Target common ports (80, 443, 53)'
            ],
            'severity': 'Critical',
            'mitigation': [
                'Implement rate limiting',
                'Deploy DDoS protection services',
                'Use CDN and load balancers',
                'Configure firewall rules'
            ]
        },
        'Intrusion': {
            'name': 'Network Intrusion Attempt',
            'description': 'Unauthorized access attempts to network resources through exploitation of vulnerabilities.',
            'indicators': [
                'Port scanning activity',
                'Unusual connection patterns',
                'TCP protocol dominance',
                'Privilege escalation attempts'
            ],
            'severity': 'High',
            'mitigation': [
                'Deploy IDS/IPS systems',
                'Implement strong access controls',
                'Network segmentation',
                'Regular security audits'
            ]
        },
        'Malware': {
            'name': 'Malicious Software Detection',
            'description': 'Software designed to damage, disrupt, or gain unauthorized access to computer systems.',
            'indicators': [
                'Suspicious file transfers',
                'C&C server communication',
                'Specific malware ports (445, 139, 3389)',
                'High IoC detection rate (85%+)'
            ],
            'severity': 'Critical',
            'mitigation': [
                'Deploy endpoint protection',
                'Regular antivirus updates',
                'Application whitelisting',
                'User security training'
            ]
        }
    }
    
    if attack_type in attack_details:
        return jsonify(attack_details[attack_type])
    return jsonify({'error': 'Attack type not found'}), 404

if __name__ == '__main__':
    print("Loading model...")
    if load_model():
        print("Starting Flask server...")
        app.run(debug=True, host='0.0.0.0', port=5000)
    else:
        print("Failed to load model. Please train the model first.")
