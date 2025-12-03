# SENTINEL AI - Advanced Threat Intelligence

Sentinel AI is a professional-grade cybersecurity threat detection system powered by machine learning.

---

##  Quick Start (Run These First)

If you are setting this up for the first time, you **MUST** run the data preprocessing and model training scripts to initialize the system.

**1. Install Backend Dependencies:**

```bash
cd backend
pip install -r requirements.txt
cd ..
```

**2. Run Data Preprocessing (Crucial Step):**
This command cleans the data and prepares it for the model.

```bash
python scripts/preprocess_data.py
```

**3. Train the Model:**
This command trains the AI model and saves it for use.

```bash
python scripts/train_model.py
```

---

## Prerequisites

Ensure you have the following installed:

1.  **Node.js & npm** (Download: https://nodejs.org/)
2.  **Python 3.8+** (Download: https://www.python.org/downloads/)

---

## Full Installation & Setup Guide

### 1. Backend Setup (Python)

The backend handles the machine learning logic.

1.  Open a terminal.
2.  Navigate to the `backend` folder:
    ```bash
    cd backend
    ```
3.  Install Python libraries:
    ```bash
    pip install -r requirements.txt
    ```

### 2. Initialize Data & Model

**You must run these commands from the root directory (sentinel-ai/) to make the app work:**

1.  **Preprocess Data:**
    ```bash
    python scripts/preprocess_data.py
    ```
2.  **Train Model:**
    ```bash
    python scripts/train_model.py
    ```

### 3. Frontend Setup (React)

1.  Open a **new** terminal window.
2.  Navigate to the `frontend` folder:
    ```bash
    cd frontend
    ```
3.  Install dependencies:
    ```bash
    npm install
    ```

---

## Running the Application

### Step 1: Start Backend Server

In your **backend** terminal:

```bash
python api.py
```

### Step 2: Start Frontend Dashboard

In your **frontend** terminal:

```bash
npm run dev
```

### Step 3: Open Dashboard

Go to the URL shown in the terminal (usually **http://localhost:5173**) to use Sentinel AI.

---

## Project Structure

- **scripts/preprocess_data.py**: Script to clean and prepare raw data.
- **scripts/train_model.py**: Script to train the Random Forest model.
- **backend/**: Flask API server.
- **frontend/**: React user interface.
- **models/**: Saved model files.
- **data/**: Dataset files.

---

**Developed for Advanced Cyber Defense Operations.**
