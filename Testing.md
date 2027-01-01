# 🧪 JalRakshak – Testing and Results

### Intelligent Leak Detection in Intermittent Water Supply Networks

## 1. Overview

This document describes the testing approach, test scenarios, expected behaviour and verification process for JalRakshak.

Testing is performed to verify the functionality of the frontend, backend, analytical modules, hydraulic simulation and result visualization.

The current prototype uses available data and virtual hydraulic simulation scenarios.

## 2. Testing Objectives

The main objectives are:

- Verify that the application starts and operates correctly.
- Validate communication between frontend and backend.
- Check supply-cycle identification.
- Verify tank-state estimation.
- Evaluate competing-cause diagnosis.
- Test hydraulic localization functionality.
- Check the handling of abnormal network conditions.
- Verify that results are displayed correctly.

## 3. Testing Environment

| Component | Technology |
|---|---|
| Operating System | Windows |
| Programming Language | Python 3.13 |
| Backend Framework | FastAPI |
| Frontend Framework | React |
| Frontend Development Server | Vite |
| Hydraulic Simulation | WNTR / EPANET |
| Data Processing | Pandas, NumPy |
| Visualization | Plotly |
| Database | SQLite |
| Browser | Modern Web Browser |

## 4. Testing Methodology

The project follows a module-based testing approach.

### 4.1 Unit Testing

Individual functions and analytical components are tested independently to verify their expected behaviour.

### 4.2 Integration Testing

Frontend and backend communication is checked to verify that API requests and responses work correctly.

### 4.3 Functional Testing

The major functionalities of JalRakshak are tested using different water supply scenarios.

### 4.4 Simulation Testing

Virtual hydraulic network scenarios are used to examine system behaviour under normal and abnormal conditions.

### 4.5 User Interface Testing

The dashboard, visualizations, input controls and result displays are checked for usability and correct rendering.

## 5. Test Scenarios

The following scenarios define the testing coverage of the JalRakshak prototype.

| Test ID | Scenario | Purpose |
|---|---|---|
| TS01 | Normal Water Supply | Verify normal network behaviour |
| TS02 | Household Tank Filling | Examine tank-related demand behaviour |
| TS03 | Simulated Pipeline Leakage | Identify abnormal flow and pressure behaviour |
| TS04 | Abnormal Pressure | Examine pressure deviations |
| TS05 | Abnormal Flow | Examine unusual flow conditions |
| TS06 | Sensor Fault | Investigate abnormal sensor readings |
| TS07 | Communication Failure | Examine missing or unavailable readings |
| TS08 | Abnormal Demand | Investigate unexpected demand variations |

## 6. Functional Test Cases

| Test ID | Test Description | Expected Result |
|---|---|---|
| TC01 | Start backend application | Backend starts successfully |
| TC02 | Open frontend application | Dashboard loads successfully |
| TC03 | Access API documentation | API documentation is accessible |
| TC04 | Analyse supply-cycle data | Supply phase is identified |
| TC05 | Estimate tank condition | Tank state is estimated |
| TC06 | Analyse abnormal readings | Possible causes are investigated |
| TC07 | Run hydraulic simulation | Simulation produces available hydraulic results |
| TC08 | Perform hydraulic localization | Candidate pipeline sections are ranked |
| TC09 | Display analytical results | Results are displayed through the dashboard |
| TC10 | Provide invalid input | Application handles the input appropriately |

## 7. Test Execution Results

Record the actual results after executing each test.

| Test ID | Actual Result | Status | Evidence |
|---|---|---|---|
| TC01 | To be recorded | Pending verification | Backend log |
| TC02 | To be recorded | Pending verification | Dashboard screenshot |
| TC03 | To be recorded | Pending verification | API screenshot |
| TC04 | To be recorded | Pending verification | Supply-cycle output |
| TC05 | To be recorded | Pending verification | Tank-state output |
| TC06 | To be recorded | Pending verification | Diagnosis output |
| TC07 | To be recorded | Pending verification | Simulation output |
| TC08 | To be recorded | Pending verification | Localization output |
| TC09 | To be recorded | Pending verification | Dashboard screenshot |
| TC10 | To be recorded | Pending verification | Error response |

**Status definitions:**

- PASS – Test executed and expected behaviour observed.
- FAIL – Test executed but expected behaviour was not observed.
- PENDING – Test has not yet been verified.
- BLOCKED – Test could not be executed because of a dependency or environment issue.

## 8. Analytical Evaluation

JalRakshak evaluates network conditions using supply-cycle information, tank-state estimation, competing-cause diagnosis and hydraulic localization.

The analytical evaluation should include:

- Supply-cycle identification behaviour.
- Tank-state estimation behaviour.
- Detection of abnormal flow and pressure.
- Investigation of competing causes.
- Ranking of suspected pipeline sections.
- Consistency of results across different simulation scenarios.

Any numerical accuracy, F1-score, detection rate or localization performance reported in the final submission must be supported by the corresponding experiment, evaluation method and results.

## 9. Screenshots and Evidence

Add genuine screenshots of the executed tests in the following location:

```text
Documentation/
│
└── Testing_Evidence/
    ├── Backend_Startup.png
    ├── Frontend_Dashboard.png
    ├── API_Documentation.png
    ├── Supply_Cycle_Test.png
    ├── Tank_State_Test.png
    ├── Diagnosis_Test.png
    └── Hydraulic_Localization_Test.png
```

The filenames are suggested. Include only screenshots that actually exist.

## 10. Testing Limitations

- Testing currently focuses on software functionality and virtual simulation scenarios.
- Simulation results do not establish real-world municipal network performance.
- Hydraulic localization provides ranked candidate pipeline sections rather than guaranteed physical leak locations.
- Diagnostic scores should not be interpreted as calibrated probabilities.
- Field validation using real municipal sensor data remains future work.

## 11. Conclusion

The testing framework provides a structured method to verify the functionality and behaviour of JalRakshak.

Testing across normal supply, tank filling, simulated leakage and other abnormal conditions helps evaluate the prototype's ability to investigate unusual network behaviour and prioritize suspected pipeline sections.

Further testing with real-world water distribution data and field measurements will be necessary before practical deployment.

---

**Project:** JalRakshak  
**Team:** AStrix  
**Competition:** Incursion 2027  
**Track:** SC-3 – Water

*Understand the Supply. Investigate the Anomaly. Prioritize the Leak.*
