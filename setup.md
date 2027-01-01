# ⚙️ JalRakshak – Setup and Installation Guide

### Intelligent Leak Detection in Intermittent Water Supply Networks

This document explains how to install, configure and run the JalRakshak application locally.

---

## 📌 1. Project Overview

JalRakshak is a software-based prototype designed to identify and investigate suspected leaks in intermittent water supply networks.

The application combines hydraulic simulation, supply-cycle analysis, tank-state estimation, competing-cause diagnosis and hydraulic localization through an interactive web dashboard.

**Project Repository:**  
https://github.com/AditiVishwase/JalRakshak

**Live Application:**  
https://jalrakshak-production.up.railway.app/

---

## 💻 2. System Requirements

Install the following software before starting the project.

| Software | Purpose |
|---|---|
| Python 3.13 | Backend execution |
| Node.js | Frontend execution |
| npm | Frontend package management |
| Git | Repository cloning |
| Visual Studio Code | Development environment |
| Modern Web Browser | Accessing the dashboard |

### Verify Installations

Open a terminal and execute:

```bash
python --version
node --version
npm --version
git --version
```

Make sure the required software is installed and accessible from the terminal.

---

## 📥 3. Clone the Repository

Open a terminal and execute:

```bash
git clone https://github.com/AditiVishwase/JalRakshak.git
```

Navigate to the project directory:

```bash
cd JalRakshak
```

Open the project in Visual Studio Code:

```bash
code .
```

---

## 🐍 4. Backend Setup

The backend is developed using Python and FastAPI. It handles API requests, analytical processing and hydraulic simulation functionality.

### Step 1: Navigate to the Backend Folder

```bash
cd Backend
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 3: Activate the Virtual Environment

**Windows – Command Prompt:**

```bash
venv\Scripts\activate
```

**Windows – PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### Step 4: Install Dependencies

If `requirements.txt` is available:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If your backend uses a different dependency file, follow the instructions in the Backend folder's README.

### Step 5: Start the Backend Server

Use the actual FastAPI application module and entry-point path from your backend source code.

For example, if the application is exposed as `app` in `backend/main.py`, and you are running from the directory containing the `backend` package:

```bash
uvicorn backend.main:app --reload
```

If the entry point is directly `main.py`, use:

```bash
uvicorn main:app --reload
```

**Backend URL:**

```text
http://127.0.0.1:8000
```

**API Documentation:**

```text
http://127.0.0.1:8000/docs
```

The API documentation can be used to inspect available endpoints and test supported API requests.

---

## ⚛️ 5. Frontend Setup

The frontend provides the interactive JalRakshak dashboard.

### Step 1: Open a New Terminal

Keep the backend terminal running.

Open another terminal in Visual Studio Code.

### Step 2: Navigate to the Frontend Folder

From the project root:

```bash
cd Frontend
```

### Step 3: Install Dependencies

```bash
npm install
```

### Step 4: Configure Backend API Connection

If the frontend uses an environment variable for the backend URL, configure the appropriate environment file.

Example `.env`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

**Important:** The variable name must match the one used by your frontend source code. Do not create a new variable without updating the API configuration.

### Step 5: Start the Frontend

```bash
npm run dev
```

The Vite development server will display the local application URL in the terminal.

Typical local URL:

```text
http://localhost:5173
```

Open the displayed URL in your browser.

---

## 🔗 6. Running the Complete Application

The frontend and backend must run simultaneously.

| Component | Local Address |
|---|---|
| Frontend | http://localhost:5173 |
| Backend | http://127.0.0.1:8000 |
| API Documentation | http://127.0.0.1:8000/docs |

### Execution Order

1. Start the backend server.
2. Confirm that the backend is running.
3. Start the frontend development server in another terminal.
4. Open the frontend URL in your browser.
5. Verify that the dashboard loads.
6. Test the available analysis features.

---

## 🧪 7. Testing the Application

After starting both servers, perform the following basic checks.

| Test | Expected Behaviour |
|---|---|
| Open dashboard | Application loads successfully |
| Backend API access | API responds to supported requests |
| Supply-cycle analysis | Supply phase is displayed |
| Tank-state estimation | Tank condition is estimated |
| Competing-cause diagnosis | Possible abnormality causes are investigated |
| Hydraulic localization | Candidate pipelines are ranked |
| Result visualization | Analysis results are displayed |

For detailed test procedures and actual results, refer to:

`Documentation/TESTING.md`

---

## 🛠️ 8. Troubleshooting

### Problem 1: Python Command Not Found

**Possible Solution:**

Verify Python installation and PATH configuration.

Try:

```bash
py --version
```

### Problem 2: Virtual Environment Activation Error

In PowerShell, if script execution is restricted, use Command Prompt activation instead:

```bash
venv\Scripts\activate.bat
```

### Problem 3: Module Not Found

Install the backend dependencies inside the activated virtual environment:

```bash
pip install -r requirements.txt
```

### Problem 4: Port Already in Use

If port 8000 or 5173 is occupied, stop the process using it or configure an available port.

### Problem 5: Frontend Cannot Connect to Backend

Check:

- Whether the backend server is running.
- Whether the API base URL is correct.
- Whether the frontend environment variable matches the source code.
- Whether the backend CORS configuration allows the frontend origin.

### Problem 6: Frontend Dependencies Error

Try:

```bash
npm install
```

If the lockfile is present and you want a clean, reproducible installation, use:

```bash
npm ci
```

---

## 🌐 9. Access the Deployed Application

Users can also access the deployed version without installing the project locally.

**Live Application:**

https://jalrakshak-production.up.railway.app/

**GitHub Repository:**

https://github.com/AditiVishwase/JalRakshak

Note: Availability of the deployed application depends on the hosting service.

---

## 📁 10. Related Documentation

| Document | Description |
|---|---|
| `README.md` | Main project overview |
| `TESTING.md` | Testing procedures and results |
| `IMPLEMENTATION_STATUS.md` | Implemented and planned functionality |
| `DATASET_DOCUMENTATION.md` | Dataset and simulation information |
| `Architecture/` | System architecture diagrams |
| `Research/` | Research papers and literature survey |
| `Report/` | Complete project report |
| `Demo_videos/` | Project demonstration |

---

## ⚠️ 11. Important Notes

- JalRakshak is currently a software-based prototype.
- The current demonstration uses available data and virtual hydraulic simulation scenarios.
- Results from simulated scenarios should not be interpreted as field-validated measurements.
- Hydraulic localization ranks candidate pipeline sections and does not guarantee an exact physical leak location.
- Live municipal sensor integration is part of future development.

---

## 👥 12. Project Information

| Field | Details |
|---|---|
| Project Name | JalRakshak |
| Team | AStrix |
| Competition | Incursion 2027 |
| Track | SC-3 – Water |
| Institution | Dnyaan Prasad Global University (StR), Pune |

---

<p align="center">

**💧 JalRakshak – Making Every Drop Count.**

*Understand the Supply. Investigate the Anomaly. Prioritize the Leak.*

</p>
