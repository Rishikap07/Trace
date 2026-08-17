# TRACE Setup & Configuration Guide

Follow this guide to successfully deploy the TRACE platform on your local machine or server.

## 📋 Prerequisites
- Python 3.10+
- Node.js 18+

## 🔧 Installation Steps

### Dependency Installation
TRACE uses a decentralized dependency structure. You must navigate to each sub-module and install the local `requirements.txt`.

#### Root Dependencies
```powershell
pip install -r requirements.txt
```

#### Application Modules
```powershell
# Navigate to the app directory
cd app
pip install -r requirements.txt

# Navigate to ML modules
cd ml
pip install -r requirements.txt

# Navigate to ML models (Saved artifacts kernel)
cd models
pip install -r requirements.txt

# Navigate to Parser modules
cd ../../parser
pip install -r requirements.txt

# Return to root
cd ../..
```

### 3. Frontend Setup
```powershell
cd frontend
npm install
npm run dev
```


## ⚙️ Configuration
The backend runs by default on port `8000`. You can configure the host and port in `app/main.py` or via CLI arguments during startup.


