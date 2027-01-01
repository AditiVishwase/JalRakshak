# JALRAKSHAK – BACKEND

## 1. Overview

The JALRAKSHAK backend is developed using Python and FastAPI. It handles the application's data processing, hydraulic network analysis, scenario management, leak diagnosis, suspected leak localization, sensor monitoring and communication with the frontend dashboard.

The backend exposes REST API endpoints that allow the React frontend to retrieve network information and interact with the system.

## 2. Technologies Used

- Python
- FastAPI
- Uvicorn
- WNTR
- EPANET
- NumPy
- Pandas
- SQLite
- Pydantic

## 3. Backend Folder Structure

```text
backend/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── engine.py
│   ├── db.py
│   └── dataset_validation.py
│
├── scripts/
│   └── generate_datasets.py
│
├── tests/
│   ├── test_engine.py
│   └── test_dataset_management.py
│
├── requirements.txt
└── README.md
```

## 4. File Description

| File | Purpose |
|---|---|
| `main.py` | Creates the FastAPI application and defines API endpoints. |
| `engine.py` | Contains the core network analysis, scenario processing, diagnosis and leak-localization logic. |
| `db.py` | Handles SQLite database initialization, dataset records, active dataset information and alert acknowledgements. |
| `dataset_validation.py` | Validates uploaded CSV datasets and their data structure. |
| `generate_datasets.py` | Generates hydraulic scenario datasets using the EPANET network model and WNTR. |
| `test_engine.py` | Tests the backend analysis engine. |
| `test_dataset_management.py` | Tests dataset management functionality. |
| `requirements.txt` | Contains the Python dependencies required by the backend. |

## 5. Main Backend Responsibilities

### 5.1 API Management
The FastAPI application provides endpoints for frontend-backend communication and returns structured data in JSON format.

### 5.2 Water Network Analysis
The analysis engine processes water network readings and evaluates pressure, flow, demand and tank-level information.

### 5.3 Supply Cycle Analysis
The system analyses intermittent water supply conditions and identifies supply phases and tank states.

### 5.4 Leak Detection and Diagnosis
The backend examines abnormal pressure and flow conditions and evaluates possible causes using explainable diagnosis rules.

### 5.5 Leak Localization
The engine ranks suspected pipeline locations based on the available network evidence. These are investigation candidates, not field-confirmed leak locations.

### 5.6 Sensor Monitoring
The backend provides sensor status, fault information and sensor history for dashboard monitoring.

### 5.7 Dataset Management
The system supports dataset listing, CSV upload, validation, preview, activation and related dataset operations.

### 5.8 Alert Management
Alert information is provided to the frontend, and alert acknowledgements are stored in SQLite.

## 6. API Endpoints

The backend includes the following main API routes:

| Endpoint | Method | Purpose |
|---|---|---|
| `/api/health` | GET | Checks backend health. |
| `/api/scenarios` | GET | Returns available scenarios and variants. |
| `/api/dashboard` | GET | Returns dashboard information. |
| `/api/network` | GET | Returns network information. |
| `/api/diagnosis` | GET | Returns diagnosis results. |
| `/api/leaks` | GET | Returns suspected leak information. |
| `/api/leaks/evaluation` | GET | Returns leak localization evaluation. |
| `/api/leaks/performance` | GET | Returns performance evaluation. |
| `/api/analytics` | GET | Returns network analytics. |
| `/api/sensors` | GET | Returns sensor information. |
| `/api/alerts` | GET | Returns alert information. |
| `/api/datasets` | GET | Lists available datasets. |

Additional routes support sensor history, supply-phase intelligence, tank-state intelligence, alert acknowledgement, dataset activation and dataset operations.

## 7. Installation and Setup

### Requirements

- Python 3.10 or later
- pip
- Virtual environment support

### Step 1: Open the project root directory

```powershell
cd C:\JalRakshak
```

### Step 2: Create a virtual environment

```powershell
python -m venv .venv
```

### Step 3: Activate the environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```powershell
python -m pip install -r backend\requirements.txt
```

### Step 5: Start the backend

```powershell
python -m uvicorn app.main:app --app-dir backend --reload
```

The backend will run at:

`http://localhost:8000`

Interactive API documentation:

`http://localhost:8000/docs`

## 8. Dataset Generation

The project includes a dataset-generation script that uses the sample EPANET network model.

Run it from the project root:

```powershell
python backend\scripts\generate_datasets.py
```

The generator supports these eight scenarios:

1. Normal Supply
2. Tank Filling
3. Abnormal Pressure
4. Abnormal Flow
5. Simulated Leakage
6. Sensor Fault
7. Communication Failure
8. Abnormal Demand

Each scenario includes three simulation variants.

Restart the backend after generating datasets so the application can refresh its dataset information.

## 9. Database

The backend uses SQLite to store application metadata and acknowledged alerts.

Default database location:

`data/jalrakshak.sqlite3`

The mutable data directory can be changed using the `JALRAKSHAK_DATA_DIR` environment variable.

## 10. Environment Configuration

The backend supports:

- `JALRAKSHAK_DATA_DIR` – changes the directory used for mutable data and the SQLite database.
- `JALRAKSHAK_CORS_ORIGINS` – configures allowed frontend origins as a comma-separated list.

Do not commit passwords, private credentials or other secrets.

## 11. Testing

Run backend unit tests from the project root:

```powershell
python -m unittest discover -s backend\tests -v
```

Check the API using:

`http://localhost:8000/docs`

## 12. Important Limitations

- The current application is a software prototype.
- Demonstration and simulation datasets are used; live physical sensor telemetry is not connected.
- Diagnosis weights are rule-based and are not calibrated probabilities.
- Leak localization ranks suspected pipeline locations and does not guarantee the exact physical location of a leak.
- Real-world deployment requires field validation, utility network data and sensor integration.

## 13. Conclusion

The JALRAKSHAK backend provides the processing and API layer of the application. It connects the network analysis engine, dataset management, database and frontend dashboard to support monitoring and investigation of abnormal conditions in intermittent water supply networks.
