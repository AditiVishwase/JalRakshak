# JALRAKSHAK – SYSTEM ARCHITECTURE

## 1. About This Folder

This folder contains the system architecture documentation of the JALRAKSHAK project.

It explains the overall software architecture, individual system components, communication between frontend and backend, hydraulic modelling, data flow and the working process of the application.

The architecture documentation provides a technical overview of how different components work together to analyse intermittent water supply networks and identify suspected pipeline leakage.

## 2. Folder Structure

```text
Architecture/
│
├── README.md
│
└── JalRakshak_System_Architecture
```

## 3. Architecture Overview

JALRAKSHAK follows a modular software architecture consisting of three major layers:

### 3.1 Presentation Layer
- Developed using React.js.
- Provides the interactive web dashboard.
- Displays network monitoring information.
- Presents alerts, analytics and analysis results.

### 3.2 Application Layer
- Developed using Python and FastAPI.
- Handles frontend API requests.
- Processes network and scenario data.
- Performs supply-cycle analysis.
- Estimates tank conditions.
- Analyses abnormal pressure and flow.
- Performs competing-cause diagnosis.
- Ranks suspected pipeline locations.

### 3.3 Data and Hydraulic Modelling Layer
- Uses WNTR and EPANET for hydraulic network modelling.
- Uses scenario-based datasets for demonstration and analysis.
- Uses SQLite for application data storage.

## 4. Technologies Used

| Component | Technology |
|---|---|
| Frontend | React.js |
| Backend | Python, FastAPI |
| API Communication | REST APIs |
| Hydraulic Modelling | WNTR, EPANET |
| Data Processing | Pandas, NumPy |
| Database | SQLite |
| Visualization | Recharts |

## 5. Main Architecture Components

The architecture documentation covers:

- Frontend dashboard architecture
- Backend processing architecture
- Hydraulic network modelling
- Scenario-based data processing
- Supply-cycle analysis
- Tank-state estimation
- Abnormality detection
- Competing-cause diagnosis
- Hydraulic leak localization
- Database and API communication

## 6. System Working Flow

The system follows the process below:

1. User interacts with the web dashboard.
2. Frontend sends requests to the backend.
3. Backend processes the selected scenario or analysis request.
4. Hydraulic model and datasets provide the required information.
5. Supply-cycle and tank-state conditions are analysed.
6. Abnormal pressure and flow conditions are examined.
7. Possible causes are evaluated.
8. Suspected pipeline locations are ranked.
9. Results are returned through backend APIs.
10. Dashboard displays the analysis results.

## 7. Purpose of Architecture Documentation

This document is maintained to:

- Explain the overall system design.
- Show interactions between software components.
- Describe frontend and backend communication.
- Explain hydraulic modelling integration.
- Support technical evaluation and project understanding.
- Provide a foundation for future system development.

## 8. Current Architecture Limitations

The current architecture represents a software prototype using an illustrative hydraulic network and scenario-based datasets.

Live physical sensor integration, real municipal network deployment, field-verified leak localization and multi-zone cloud expansion are future development areas.

## 9. Future Enhancements

Potential architectural improvements include:

- Real-time IoT sensor integration.
- GIS-based network visualization.
- Multi-zone monitoring.
- Cloud-based deployment.
- Advanced analytics and machine learning.
- Integration with municipal water infrastructure.

## 10. Project Information

**Project Name:** JALRAKSHAK

**Domain:** Smart Water Management

**Problem Area:** Leak Detection in Intermittent Water Supply Networks

**Architecture Type:** Modular, Layered Web Application Architecture

**Frontend:** React.js

**Backend:** Python – FastAPI

**Hydraulic Modelling:** WNTR / EPANET

**Database:** SQLite

---

*JALRAKSHAK – Making Every Drop Count Through Intelligent Water Network Monitoring.*
