# 🚀 JalRakshak – Implementation Status

### Intelligent Leak Detection in Intermittent Water Supply Networks

## 1. Overview

JalRakshak is a software-based prototype developed to investigate suspected pipeline leakage in intermittent water supply networks.

The system combines supply-cycle intelligence, tank-state estimation, competing-cause diagnosis and hydraulic localization to analyse abnormal network behaviour.

This document describes the implementation status of the project's major components, current capabilities, limitations and future development plans.

## 2. Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, JavaScript, Vite |
| Backend | Python, FastAPI |
| Hydraulic Modelling | WNTR, EPANET |
| Data Processing | Pandas, NumPy |
| Network Analysis | NetworkX, SciPy |
| Visualization | Plotly |
| Database | SQLite |
| Development Tools | VS Code, Git, GitHub |

## 3. System Implementation

### 3.1 Frontend Implementation

**Purpose:** Provide an interactive dashboard for monitoring and investigating water network conditions.

Implemented functionality to verify:

- Dashboard interface.
- Display of network information.
- Analytical result visualization.
- User interaction and input handling.
- Communication with backend APIs.

### 3.2 Backend Implementation

**Purpose:** Process incoming data and execute the analytical operations of JalRakshak.

Implemented functionality to verify:

- FastAPI application.
- API endpoints.
- Data processing.
- Analytical module integration.
- Hydraulic simulation integration.
- Result generation.

## 4. Core Functional Modules

### Module 1: Supply-Cycle Intelligence

**Objective:** Identify the current phase of intermittent water supply.

Supply phases considered:

- OFF
- Startup
- Active
- Shutdown

**Implementation:** Analyses supply-related information to distinguish expected network behaviour across different supply phases.

**Expected contribution:** Reduces the possibility of confusing normal supply transitions with abnormal network conditions.

### Module 2: Tank-State Estimation

**Objective:** Estimate tank conditions and consider tank-filling behaviour during network analysis.

**Implementation:** Considers available network and demand-related information to investigate tank-related changes.

**Expected contribution:** Helps distinguish tank-filling demand from other possible causes of abnormal flow.

### Module 3: Competing-Cause Diagnosis

**Objective:** Investigate multiple possible explanations for abnormal network readings.

Possible causes include:

- Pipeline leakage.
- Tank filling.
- Abnormal demand.
- Valve-related conditions.
- Sensor faults.
- Communication failures.

**Implementation:** Uses available analytical and rule-based reasoning to investigate competing explanations.

**Expected contribution:** Avoids immediately classifying every abnormal reading as a pipeline leak.

### Module 4: Hydraulic Localization

**Objective:** Prioritize pipeline sections that may require further inspection.

**Implementation:** Uses hydraulic network modelling and simulation-based analysis to rank candidate pipeline sections.

**Expected contribution:** Provides an inspection-priority list based on available hydraulic evidence.

**Important:** Ranked candidate pipelines do not represent guaranteed physical leak locations.

## 5. Implementation Status Table

| Component | Status |
|---|---|
| Project frontend | Implemented |
| FastAPI backend | Implemented |
| Dashboard integration | Implemented |
| Supply-Cycle Intelligence | Implemented |
| Tank-State Estimation | Implemented |
| Competing-Cause Diagnosis | Implemented |
| Hydraulic Localization | Implemented |
| WNTR / EPANET integration | Implemented |
| Data processing | Implemented |
| Result visualization | Implemented |
| Local application execution | Implemented |
| Automated test coverage | Requires verification |
| Real municipal sensor integration | Future Scope |
| Field deployment | Future Scope |
| Real-world field validation | Future Scope |

**Verification note:** The status table is a project documentation starting point. Confirm each implemented item against the current source code and running application before final submission. Update the table if any feature is incomplete.

## 6. Dataset and Simulation Implementation

The project uses available data and virtual hydraulic simulation scenarios to investigate water network behaviour.

The simulation scenarios cover:

1. Normal water supply.
2. Household tank filling.
3. Simulated pipeline leakage.
4. Abnormal pressure.
5. Abnormal flow.
6. Sensor fault.
7. Communication failure.
8. Abnormal demand.

The virtual network provides an environment for evaluating the system under different operating conditions.

## 7. Application Workflow

The JalRakshak workflow is organized as follows:

1. Network data and available observations are provided.
2. Supply-cycle conditions are analysed.
3. Tank-related behaviour is estimated.
4. Abnormal network readings are investigated.
5. Competing causes are considered.
6. Hydraulic simulation supports pipeline prioritization.
7. Results are presented through the dashboard.

## 8. Technical Implementation Evidence

The following resources can be used to verify the implementation:

| Evidence | Location |
|---|---|
| Frontend source code | `Frontend/` |
| Backend source code | `Backend/` |
| Dataset and simulation resources | `Dataset/` |
| System architecture | `Architecture/` |
| Testing records | `Documentation/TESTING.md` |
| Installation instructions | `Documentation/SETUP.md` |
| Project demonstration | `Demo_videos/` |
| Complete project report | `Report/Report.pdf` |
| Research documentation | `Research/` |

## 9. Current Limitations

The current implementation has the following limitations:

- The prototype uses available data and virtual hydraulic simulation scenarios.
- The modelled network is illustrative rather than a surveyed municipal network.
- Real-time municipal sensor integration is not currently demonstrated.
- Hydraulic localization ranks suspected pipeline sections and cannot guarantee exact physical leak positions.
- Diagnostic scores are not calibrated probabilities.
- Field validation is required before operational deployment.

## 10. Future Scope

Future development can include:

- Integration with real pressure and flow sensors.
- Real-time municipal network monitoring.
- Validation using field-collected datasets.
- Improved leak detection and localization methods.
- Expansion to larger water distribution networks.
- Automated alerts for water network operators.
- Advanced analytics and predictive maintenance.
- Integration with GIS-based network mapping.

## 11. Conclusion

JalRakshak brings together multiple analytical components to investigate leakage in intermittent water supply networks.

Its modular implementation supports supply-cycle analysis, tank-state estimation, competing-cause diagnosis and hydraulic localization.

The current software prototype demonstrates a simulation-based approach to investigating abnormal network behaviour and prioritizing suspected pipeline sections.

Future development will focus on real-world validation, sensor integration and deployment across larger water distribution systems.

---

**Project:** JalRakshak  
**Team:** AStrix  
**Competition:** Incursion 2027  
**Track:** SC-3 – Water  
**Institution:** Dnyaan Prasad Global University (StR), Pune

*💧 JalRakshak – Making Every Drop Count.*
