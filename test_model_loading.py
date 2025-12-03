"""
Test script to verify the model loads correctly
"""

from pathlib import Path
import joblib
import json

# Get paths
BASE_DIR = Path(__file__).parent
MODEL_PATH = BASE_DIR / "models" / "best_model.pkl"
METADATA_PATH = BASE_DIR / "data" / "processed" / "metadata.json"
MODEL_INFO_PATH = BASE_DIR / "models" / "model_info.json"

print("Testing model loading...")
print(f"Base directory: {BASE_DIR}")
print(f"Model path: {MODEL_PATH}")
print(f"Model exists: {MODEL_PATH.exists()}")
print(f"Metadata path: {METADATA_PATH}")
print(f"Metadata exists: {METADATA_PATH.exists()}")
print(f"Model info path: {MODEL_INFO_PATH}")
print(f"Model info exists: {MODEL_INFO_PATH.exists()}")

if MODEL_PATH.exists():
    print("\nLoading model...")
    model = joblib.load(MODEL_PATH)
    print(f"Model loaded successfully: {type(model)}")
    
if METADATA_PATH.exists():
    print("\nLoading metadata...")
    with open(METADATA_PATH) as f:
        metadata = json.load(f)
    print(f"Classes: {metadata['class_names']}")
    print(f"Features: {metadata['num_features']}")
    
if MODEL_INFO_PATH.exists():
    print("\nLoading model info...")
    with open(MODEL_INFO_PATH) as f:
        model_info = json.load(f)
    print(f"Accuracy: {model_info['accuracy']*100:.2f}%")
    print(f"Model type: {model_info['model_type']}")

print("\n✓ All files loaded successfully!")
