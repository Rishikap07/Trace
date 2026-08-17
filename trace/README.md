# TRACE: Enterprise CI/CD Observability & Failure Intelligence

TRACE is a state-of-the-art observability platform designed to ingest, parse, and classify CI/CD logs from Jenkins and GitHub. It leverages a density-based spatial intelligence engine to identify anomalies and provide root-cause analysis for complex build failures.

## 🏗 Project Architecture

The project is organized into a highly modular structure to ensure scalability and isolation of concerns:

- `app/`: Core FastAPI Backend
  - `api/`: REST endpoints (Jenkins, GitHub, Logs, Health)
  - `ml/`: Density-based intelligence engine (DBSCAN-only)
  - `parser/`: High-performance log pre-processing and extraction
  - `storage/`: Database and persistence layer
- `frontend/`: Modern React dashboard with Glassmorphism aesthetics
- `.jenkins/`: Jenkins home simulation environment
- `data/`: Persistent storage for logs and metadata

## 🚀 Quick Start

### Step 1: Environment Preparation


```powershell
# Root dependencies
pip install -r requirements.txt

# Module-specific dependencies
cd app; pip install -r requirements.txt
cd ml; pip install -r requirements.txt
cd models; pip install -r requirements.txt
cd ../../parser; pip install -r requirements.txt
cd ../..
```

### Step 2: Backend Execution
Start the FastAPI server from the root:
```powershell
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Step 3: Frontend Deployment
```powershell
cd frontend
npm install
npm run dev
```

## 🧠 Intelligence Engine
TRACE uses a proprietary DBSCAN implementation for density-based spatial clustering. It identifies failure patterns by mapping log high-dimensionality vectors into a spatial grid, allowing for the detection of "Noise" vs. "Cluster" anomalies without the need for traditional neural network overhead.

## 🛠 Features
- **Real-time Ingestion**: Automated Jenkins log capture via webhooks.
- **DBSCAN Clustering**: Automated anomaly detection for CI/CD failures.
- **Recursive Parsing**: Deep-reconstruction of log stack traces.

---
© 2026 TRACE Systems. All Rights Reserved.
