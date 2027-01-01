# 🎬 JalRakshak – Project Demonstration

### Intelligent Leak Detection in Intermittent Water Supply Networks

<p align="center">
  <img src="https://img.shields.io/badge/Project-JalRakshak-0A7B83?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Team-AStrix-7B61FF?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Track-SC--3%20Water-2196F3?style=for-the-badge" />
</p>

## 📌 About This Folder

This folder contains the demonstration video and related presentation material for **JalRakshak**, developed by Team AStrix for Incursion 2027.

The demonstration showcases the working software prototype, its major analytical modules, the interactive dashboard, and the process of identifying and investigating suspected pipeline leakage using virtual network scenarios.

## 🎥 Demo Video

**Project Demonstration:** JalRakshak – Intelligent Leak Detection in Intermittent Water Supply Networks

<pre>
Demo/
│
├── README.md
│
├── JalRakshak_Demo.mp4
│
└── Screenshots/
    ├── Dashboard.png
    ├── Supply_Cycle_Analysis.png
    ├── Tank_State_Estimation.png
    ├── Cause_Diagnosis.png
    └── Hydraulic_Localization.png
</pre>

**Note:** The filenames above are recommended. Keep only files that actually exist in the folder.

### Watch the Demonstration

- **Demo Video:** [https://drive.google.com/file/d/1R_aOhmdiU_1HPUTKUYzaXSonFvhwI70G/view?usp=drive_link](#)
- **Live Application:** [Open JalRakshak](https://jalrakshak-production.up.railway.app/)
- **GitHub Repository:** [View Source Code](https://github.com/AditiVishwase/JalRakshak)

## 🔍 What the Demo Covers

| No. | Demonstration Stage | Description |
|---|---|---|
| 01 | Project Introduction | Overview of the problem and proposed solution. |
| 02 | Dashboard Overview | Introduction to the JalRakshak web application. |
| 03 | Supply-Cycle Intelligence | Understanding OFF, Start, Active, and Shutdown phases. |
| 04 | Tank-State Estimation | Demonstration of estimated tank conditions and demand behaviour. |
| 05 | Abnormality Detection | Identifying unusual flow or pressure conditions. |
| 06 | Competing-Cause Diagnosis | Investigating leakage, tank filling, abnormal demand, valve conditions, and sensor faults. |
| 07 | Hydraulic Simulation | Demonstrating the role of WNTR and EPANET. |
| 08 | Leak Localization | Displaying ranked suspected pipeline sections. |
| 09 | Result Visualization | Reviewing diagnostic evidence and inspection priorities. |
| 10 | Conclusion | Summary of the prototype and its potential applications. |

## 🧠 Main Functionalities Demonstrated

### 1. Supply-Cycle Intelligence
Identifies the current water supply phase and considers expected behaviour during different phases.

### 2. Tank-State Estimation
Estimates tank conditions and considers filling-related water demand.

### 3. Competing-Cause Diagnosis
Investigates multiple possible explanations for abnormal network readings instead of immediately classifying them as leakage.

### 4. Hydraulic Localization
Uses hydraulic simulation to rank candidate pipeline sections that may require further inspection.

### 5. Interactive Dashboard
Presents network information, diagnostic results, and visual analysis in one interface.

## 🏗️ Technologies Demonstrated

- Python
- FastAPI
- React
- TypeScript / JavaScript
- WNTR
- EPANET
- Pandas
- NumPy
- NetworkX
- Plotly
- SQLite

## 🧪 Demonstration Environment

The current demonstration uses the JalRakshak software prototype and available virtual network scenarios.

The scenarios include:

- Normal water supply.
- Household tank filling.
- Simulated pipeline leakage.
- Abnormal pressure and flow.
- Sensor fault.
- Communication failure.
- Abnormal demand.

**Important:** The demonstration presents simulation-based analysis. It does not represent a field deployment or a live connection to municipal water sensors.

## 🎯 Purpose of the Demonstration

The demonstration is intended to show how JalRakshak:

1. Understands intermittent water supply behaviour.
2. Estimates tank-related demand conditions.
3. Investigates abnormal network readings.
4. Differentiates between possible causes.
5. Uses hydraulic simulation to rank suspected pipelines.
6. Presents useful diagnostic information through a web dashboard.

## 📂 Related Project Resources

| Resource | Link |
|---|---|
| Main README | [Project Overview](../README.md) |
| Source Code | [Source Code Folder](../Source_Code/) |
| Architecture | [Architecture Folder](../Architecture/) |
| Dataset | [Dataset Folder](../Dataset/) |
| Project Report | [Report Folder](../Report/) |
| Research | [Research and Literature](../Research_and_Literature/) |
| Presentation | [Presentation Folder](../Presentation/) |

## 👥 Project Information

| Field | Details |
|---|---|
| Project | JalRakshak |
| Team | AStrix |
| Competition | Incursion 2027 |
| Track | SC-3 – Water |
| Institution | Dnyaan Prasad Global University (StR), Pune |

---

<p align="center">
  <b>💧 JalRakshak – Making Every Drop Count.</b>
  <br/>
  <i>Understand the Supply. Investigate the Anomaly. Prioritize the Leak.</i>
</p>
