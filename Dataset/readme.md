# JalRakshak – Dataset Documentation

## 1. Overview

This folder contains the datasets and hydraulic network model used in the JalRakshak project.

JalRakshak uses simulation-based data to analyse intermittent water supply conditions, identify abnormal pressure and flow behaviour, estimate tank conditions, diagnose possible causes and rank suspected pipeline locations.

## 2. Dataset Information

| Parameter | Details |
|---|---|
| Project | JalRakshak |
| Dataset Type | Simulation-based |
| Simulation Framework | WNTR and EPANET |
| Generated Scenarios | 500 |
| Total Records | 19,500 |
| Simulation Time Step | 300 seconds |
| Network Model | Illustrative water distribution network |
| Physical Sensor Data | Not included |

## 3. Dataset Categories

The project covers the following demonstration scenarios:

1. Normal Supply
2. Tank Filling
3. Abnormal Pressure
4. Abnormal Flow
5. Simulated Leakage
6. Sensor Fault
7. Communication Failure
8. Abnormal Demand

These scenarios help demonstrate system behaviour under different operating conditions.

## 4. Dataset Structure

```text
Dataset/
│
├── README.md
├── raw_data/
├── processed_data/
├── network_model/
├── scenarios/
└── documentation/
```

### Folder Description

- **raw_data/** – Original generated simulation dataset.
- **processed_data/** – Processed or transformed dataset, if applicable.
- **network_model/** – EPANET hydraulic network model files.
- **scenarios/** – Scenario-specific datasets, if available.
- **documentation/** – Dataset documentation and data dictionary.

## 5. Network Model

The illustrative hydraulic network used in the project consists of:

- 1 Reservoir
- 1 Tank
- 6 Junctions
- 9 Pipelines

The network model is used to simulate hydraulic behaviour under different operating conditions.

## 6. Data Usage

The dataset supports the following JalRakshak modules:

- Supply-Cycle Intelligence
- Tank-State Estimation
- Pressure and Flow Analysis
- Competing-Cause Diagnosis
- Hydraulic Localization

## 7. Data Generation Methodology

The dataset is generated through controlled hydraulic simulations.

1. Define the water distribution network.
2. Configure network parameters.
3. Set supply and demand conditions.
4. Run hydraulic simulations.
5. Introduce controlled abnormal scenarios.
6. Collect simulation observations.
7. Organize and prepare the dataset for analysis.

## 8. Limitations

- Dataset values are simulation-generated.
- The network is illustrative, not a surveyed municipal network.
- No live physical sensor readings are included.
- Simulated conditions may differ from actual pipeline behaviour.
- Suspected pipeline locations require field verification.

## 9. Future Improvements

- Integration of real pressure and flow sensor data.
- Addition of more network configurations.
- Inclusion of real-world leakage observations.
- Improved sensor fault and noise modelling.
- Validation using actual water distribution networks.

## 10. Conclusion

The JalRakshak dataset provides a controlled simulation environment for developing and demonstrating an intelligent approach to leakage-related analysis in intermittent water supply networks.

---

**JalRakshak – Intelligent Leak Detection for Intermittent Water Supply Networks**
