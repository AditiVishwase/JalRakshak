# 💧 JalRakshak
### Intelligent Leak Detection in Intermittent Water Supply Networks

<p align="center">
  <img src="https://img.shields.io/badge/Project-JalRakshak-0A7B83?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Track-SC--3%20Water-2196F3?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Competition-Incursion%202027-7B61FF?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Status-Working%20Prototype-2E8B57?style=for-the-badge" />
</p>

<p align="center">
  <b>Smarter Water Monitoring. Explainable Leak Diagnosis. Simulation-Driven Localization.</b>
</p>

<p align="center">
  JalRakshak is a software-based water network intelligence platform that analyses intermittent supply cycles, estimates tank conditions, investigates abnormal network behaviour, and ranks suspected pipeline leaks using hydraulic simulation.
</p>

<p align="center">
  <a href="https://jalrakshak-production.up.railway.app/"><b>🌐 Live Application</b></a> •
  <a href="https://github.com/AditiVishwase/JalRakshak"><b>💻 GitHub Repository</b></a> •
  <a href="#demo-flow"><b>🎬 Demo Flow</b></a> •
  <a href="#system-architecture"><b>🏗️ Architecture</b></a> •
  <a href="#getting-started"><b>🚀 Get Started</b></a>
</p>

---

## 📑 Table of Contents

| # | Section | Quick Navigation |
|---|---|---|
| 01 | About JalRakshak | [Explore →](#-about-jalrakshak) |
| 02 | The Problem | [Explore →](#-the-problem) |
| 03 | Our Solution | [Explore →](#-our-solution) |
| 04 | Key Features | [Explore →](#-key-features) |
| 05 | Four Intelligence Modules | [Explore →](#-four-intelligence-modules) |
| 06 | System Architecture | [Explore →](#-system-architecture) |
| 07 | Technical Workflow | [Explore →](#-how-jalrakshak-works) |
| 08 | Technology Stack | [Explore →](#-technology-stack) |
| 09 | Repository Structure | [Explore →](#-folder-structure) |
| 10 | Web Application | [Explore →](#-web-application) |
| 11 | Dataset and Simulation | [Explore →](#-dataset-and-simulation) |
| 12 | Diagnosis and Localization | [Explore →](#-diagnosis-and-leak-localization) |
| 13 | Implementation Status | [Explore →](#-implementation-status) |
| 14 | Getting Started | [Explore →](#-getting-started) |
| 15 | Demo Flow | [Explore →](#-demo-flow) |
| 16 | Technical Feasibility | [Explore →](#-technical-feasibility) |
| 17 | Innovation and USP | [Explore →](#-innovation-and-usp) |
| 18 | Limitations | [Explore →](#-limitations) |
| 19 | Future Roadmap | [Explore →](#-roadmap) |
| 20 | Research and References | [Explore →](#-research-and-references) |
| 21 | Team | [Explore →](#-team-astrix) |

---

# 💧 About JalRakshak

**JalRakshak** is an intelligent software platform designed to support leak detection in intermittent water supply networks.

In many water distribution systems, water is supplied according to scheduled cycles rather than continuously. This makes leak identification challenging because pressure and flow naturally change during different supply phases.

JalRakshak analyses these changing conditions instead of treating every unusual reading as a pipeline leak.

It combines:

- Supply-cycle intelligence.
- Household demand and tank-state estimation.
- Explainable competing-cause diagnosis.
- Hydraulic simulation-based leak localization.
- An interactive monitoring and visualization dashboard.

The system aims to help water network operators understand unusual behaviour and prioritize pipeline sections that may require inspection.

### Project Information

| Field | Details |
|---|---|
| Project Name | JalRakshak |
| Project Domain | Water Management / Smart Infrastructure |
| Problem Statement | Leak Detection in Intermittent Water Supply Networks |
| Track | SC-3 – Water |
| Competition | Incursion 2027 |
| Team | AStrix |
| Institution | Dnyaan Prasad Global University (StR), Pune |
| Application Type | Web-based Software Prototype |

---

# 🚨 The Problem

Traditional leakage detection becomes difficult in intermittent water supply systems because network conditions change throughout the supply cycle.

### Major challenges

**1. Changing Supply Conditions**

Pressure and flow fluctuate during supply startup, active supply, shutdown, and non-supply periods.

**2. Tank Filling Behaviour**

Household tanks create additional demand during filling. This can sometimes look similar to leakage-related flow changes.

**3. Multiple Possible Causes**

An abnormal reading may result from:

- Pipeline leakage.
- Household demand variation.
- Tank filling.
- Valve-related conditions.
- Sensor faults.
- Communication failures.

**4. Difficult Leak Localization**

Detecting an abnormal condition does not automatically identify which pipeline section should be inspected.

**5. Limited Explainability**

A simple alert may tell an operator that something is wrong without explaining why the system generated that alert.

### Our objective

To develop a system that understands supply behaviour, investigates abnormal readings, and provides explainable evidence with a ranked list of suspected pipeline sections.

---

# 💡 Our Solution

JalRakshak follows a multi-stage intelligence approach.

Instead of immediately declaring a leak when pressure or flow changes, the platform investigates the operating condition first.

<pre>
        WATER NETWORK DATA
                 │
                 ▼
       SUPPLY-CYCLE INTELLIGENCE
                 │
                 ▼
        TANK-STATE ESTIMATION
                 │
                 ▼
       COMPETING-CAUSE DIAGNOSIS
                 │
          ┌──────┴──────┐
          │             │
      Leak likely   Other cause
          │             │
          ▼             ▼
   HYDRAULIC         Alternative
   LOCALIZATION      Cause Report
          │
          ▼
   SUSPECTED PIPE RANKING
          │
          ▼
     JALRAKSHAK DASHBOARD
</pre>

**Core idea:** Understand the supply cycle first, investigate the abnormal condition next, and then use hydraulic simulation to prioritize suspected pipeline sections.

---

# ✨ Key Features

| Feature | Description |
|---|---|
| 🔄 Supply-Cycle Intelligence | Analyses OFF, Start, Active, and Shutdown supply phases. |
| 🏠 Tank-State Estimation | Estimates tank conditions using available inflow, consumption, and capacity information. |
| 🔍 Competing-Cause Diagnosis | Investigates multiple possible explanations for abnormal readings. |
| 💧 Leak Detection | Identifies conditions that may indicate pipeline leakage. |
| 🗺️ Hydraulic Localization | Uses WNTR and EPANET simulation to rank suspected pipeline sections. |
| 📊 Interactive Dashboard | Displays network conditions, alerts, analysis results, and visualizations. |
| 📉 MNF Comparison | Provides a comparison with Minimum Night Flow analysis as a reference approach. |
| 📋 Inspection Prioritization | Helps prioritize suspicious network sections for further investigation. |
| 📈 Evidence-Based Reporting | Presents supporting readings and diagnostic explanations. |
| 🧪 Scenario Simulation | Supports testing using different virtual network conditions. |

---

# 🧠 Four Intelligence Modules

JalRakshak is organized around four major analytical modules.

## 1. Supply-Cycle Intelligence

**Purpose:** Understand the current operating phase of the water distribution network.

Supply conditions are divided into four phases:

| Phase | Meaning |
|---|---|
| OFF | Water supply is not active. |
| Start | Water supply is beginning. |
| Active | Water is being supplied. |
| Shutdown | Water supply is stopping. |

**Technologies:** Python, Pandas, NumPy.

**Output:** Identified supply phase and expected operating behaviour.

## 2. Tank-State Estimation

**Purpose:** Estimate household tank conditions and understand additional water demand caused by tank filling.

The module considers:

- Available inflow.
- Estimated household consumption.
- Remaining tank capacity.
- Filling behaviour.
- Changes in water demand.

Where direct tank-level sensor readings are unavailable, tank conditions are estimated from available information.

**Technologies:** Python, Pandas, NumPy.

**Output:** Estimated tank condition and demand-related information.

## 3. Competing-Cause Diagnosis

**Purpose:** Investigate abnormal network readings before classifying them as a possible leak.

The diagnosis process considers five major explanations:

1. Pipeline leakage.
2. Tank filling.
3. Abnormal household demand.
4. Valve-related conditions.
5. Sensor or communication faults.

The module compares observed behaviour with expected network behaviour and produces a diagnostic result.

**Technologies:** Python, rule-based analysis, optional Scikit-learn components.

**Output:** Most likely suspected cause, supporting evidence, and diagnostic confidence or score.

## 4. Hydraulic Localization

**Purpose:** Identify and rank pipeline sections that may be associated with a suspected leak.

The module uses a hydraulic network model to investigate how abnormal conditions may affect different parts of the network.

It considers:

- Network topology.
- Pipe and junction relationships.
- Pressure behaviour.
- Flow behaviour.
- Hydraulic simulation results.
- Differences between expected and observed conditions.

**Technologies:** WNTR, EPANET, NetworkX, SciPy.

**Output:** Ranked candidate pipeline sections for inspection.

*Important: The output is a suspected-pipe ranking, not a guarantee of the exact physical leak location.*

---

# 🏗️ System Architecture

JalRakshak uses a modular architecture in which the frontend, backend, analytical engines, hydraulic simulation, and data storage have separate responsibilities.

## Architecture Overview

<pre>
┌─────────────────────────────────────────────┐
│               DATA INPUT                    │
│                                             │
│  Organizer Dataset | WNTR Scenarios         │
│  Flow | Pressure | Supply Schedule          │
│  Network Topology | Tank Behaviour          │
└──────────────────────┬──────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────┐
│              PYTHON BACKEND                 │
│                 FastAPI                     │
│                                             │
│  Request Handling | Validation | Processing │
└──────────────────────┬──────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────┐
│           INTELLIGENCE ENGINE               │
│                                             │
│  1. Supply-Cycle Intelligence               │
│  2. Tank-State Estimation                   │
│  3. Competing-Cause Diagnosis               │
│  4. Hydraulic Localization                  │
└──────────────────────┬──────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────┐
│            HYDRAULIC ENGINE                 │
│                                             │
│           WNTR + EPANET                     │
│       NetworkX + SciPy                      │
└──────────────────────┬──────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────┐
│             DATA AND RESULTS                │
│                                             │
│         SQLite | CSV | JSON                 │
└──────────────────────┬──────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────┐
│              WEB DASHBOARD                  │
│                                             │
│  React | TypeScript | Vite | Tailwind       │
│  React Flow | Plotly                        │
└─────────────────────────────────────────────┘
</pre>

### Architectural Principles

- **Modularity:** Each analytical module has a separate responsibility.
- **Separation of concerns:** The frontend handles presentation, while the backend manages processing and orchestration.
- **Simulation-driven analysis:** Hydraulic calculations are performed through the Python simulation layer.
- **Explainability:** Diagnostic results are supported by evidence and alternative-cause analysis.
- **Extensibility:** Additional scenarios, sensors, and analytical methods can be incorporated later.

---

# 🔄 How JalRakshak Works

The system follows a structured analysis process.

| Step | Operation | Result |
|---|---|---|
| 01 | Load network and supply data | Data becomes available for analysis. |
| 02 | Identify supply phase | OFF, Start, Active, or Shutdown. |
| 03 | Estimate tank condition | Understand possible filling demand. |
| 04 | Detect abnormal readings | Identify unusual flow or pressure behaviour. |
| 05 | Investigate competing causes | Compare leakage with other possible explanations. |
| 06 | Run hydraulic analysis | Examine network response using WNTR and EPANET. |
| 07 | Rank suspected pipelines | Generate candidate pipeline sections. |
| 08 | Display diagnostic results | Show evidence and inspection priorities. |

### Example Scenario

Consider a network in which water supply starts at 6:00 AM.

At a later observation, an unusual flow or pressure reading is detected.

JalRakshak:

1. Identifies the current supply phase.
2. Checks whether tank filling or demand variation may explain the reading.
3. Investigates other possible causes.
4. If leakage remains a likely explanation, performs hydraulic analysis.
5. Ranks candidate pipeline sections.
6. Presents the diagnostic result on the dashboard.

The system can also report an alternative suspected cause instead of forcing every abnormal condition into a leak classification.

---

# 🛠️ Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Frontend | React | User interface |
| Language | TypeScript / JavaScript | Frontend development |
| Build Tool | Vite | Development and production builds |
| Styling | Tailwind CSS | Responsive interface |
| Network Visualization | React Flow | Network-oriented visual elements |
| Charts | Plotly | Data visualization |
| Backend | Python | Processing and analytical logic |
| API Framework | FastAPI | REST API development |
| Data Validation | Pydantic | Request and response validation |
| Data Processing | Pandas, NumPy | Data preparation and analysis |
| Hydraulic Modelling | WNTR, EPANET | Water network simulation |
| Network Analysis | NetworkX | Network topology analysis |
| Scientific Computing | SciPy | Numerical analysis |
| Machine Learning | Scikit-learn | Optional analytical components |
| Database | SQLite | Prototype data storage |
| Data Formats | CSV, JSON | Data exchange and storage |
| Development | VS Code, Git, GitHub | Development and version control |
| Testing | Pytest, Postman | Backend testing and API validation |

---

# 📂 Folder Structure

The repository is organized to separate application code, datasets, research, architecture, and submission documentation.

```text
JalRakshak/
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── ...
│
├── backend/
│   ├── main.py
│   ├── ...
│   └── ...
│
├── Dataset/
│   ├── README.md
│   ├── raw_data/
│   ├── processed_data/
│   ├── network_model/
│   ├── scenarios/
│   └── documentation/
│
├── Architecture/
│   ├── README.md
│   └── ...
│
├── Documentation/
│   ├── README.md
│   └── ...
│
├── Report/
│   ├── README.md
│   └── JalRakshak_Project_Report.pdf
│
├── Research_and_Literature/
│   ├── README.md
│   ├── 01_Literature_Survey.pdf
│   ├── 02_Research_Gap_and_Innovation.pdf
│   ├── 03_Research_Paper_Summaries.pdf
│   └── Research_Papers/
│
├── Presentation/
│   ├── README.md
│   └── ...
│
├── Source_Code/
│   ├── README.md
│   └── ...
│
├── Demo/
│   ├── README.md
│   └── ...
│
└── README.md
```

*Note: This is the documentation-level folder layout. Individual code and document filenames may differ in the working repository.*

### Quick Folder Navigation

- [Frontend](./frontend/)
- [Backend](./backend/)
- [Dataset](./Dataset/)
- [Architecture](./Architecture/)
- [Documentation](./Documentation/)
- [Project Report](./Report/)
- [Research and Literature](./Research_and_Literature/)
- [Presentation](./Presentation/)
- [Source Code Documentation](./Source_Code/)
- [Demo](./Demo/)

---

# 🖥️ Web Application

The JalRakshak dashboard acts as the main interaction point for viewing network behaviour and analysis results.

### Dashboard Objectives

- Present network operating conditions.
- Display supply-cycle information.
- Show tank-state estimates.
- Display detected abnormal conditions.
- Present competing-cause diagnostic results.
- Visualize suspected pipeline sections.
- Display hydraulic analysis outputs.
- Support inspection prioritization.

### Application Access

🌐 **Live Website:** [Open JalRakshak](https://jalrakshak-production.up.railway.app/)

💻 **Source Repository:** [View GitHub Repository](https://github.com/AditiVishwase/JalRakshak)

---

# 📊 Dataset and Simulation

JalRakshak uses available organizer-provided data and WNTR-generated simulation scenarios to support development and testing.

### Data Categories

| Data Category | Description |
|---|---|
| Flow Readings | Water flow observations across the network. |
| Pressure Readings | Pressure observations at network locations. |
| Supply Schedule | Scheduled ON/OFF supply information. |
| Network Topology | Pipe, junction, and zone relationships. |
| Tank Behaviour | Tank capacity and filling-related information. |
| Leak Labels | Available simulated leak time, pipe, and size information. |

### Virtual Network Scenarios

The project uses a three-zone virtual network concept:

| Zone | Scenario | Purpose |
|---|---|---|
| Zone A | Household Tank Filling | Understand tank-related demand. |
| Zone B | Known Simulated Leak | Evaluate leakage diagnosis and localization. |
| Zone C | Normal Water Supply | Establish normal operating behaviour. |

### Additional Testing Conditions

- Normal supply.
- Tank filling.
- Abnormal pressure.
- Abnormal flow.
- Simulated leakage.
- Sensor fault.
- Communication failure.
- Abnormal demand.

### Research and Simulation Tools

- [EPANET](https://www.epa.gov/water-research/epanet)
- [WNTR](https://github.com/USEPA/WNTR)
- [NetworkX](https://networkx.org/)
- [Pandas](https://pandas.pydata.org/)
- [NumPy](https://numpy.org/)

**Data integrity note:** Simulation outputs and generated scenarios are not real-world field measurements. Dataset sizes, performance figures, and evaluation results should be taken from the final verified project files.

---

# 🔍 Diagnosis and Leak Localization

One of the main design ideas behind JalRakshak is to avoid treating every abnormal reading as a confirmed pipeline leak.

### Competing-Cause Investigation

When unusual network behaviour is detected, the system considers multiple explanations.

| Possible Cause | What the System Investigates |
|---|---|
| Pipeline Leakage | Unusual flow and pressure behaviour. |
| Tank Filling | Additional demand caused by tank filling. |
| Abnormal Demand | Changes in expected water consumption. |
| Valve Conditions | Changes that may affect network flow. |
| Sensor / Communication Fault | Unreliable or missing readings. |

### Hydraulic Localization

If a leak remains a likely explanation, hydraulic simulation helps investigate candidate pipeline sections.

The output is designed to support:

- Candidate pipe ranking.
- Supporting hydraulic evidence.
- Diagnostic scores or confidence indicators.
- Inspection priority.
- Estimated water-loss information where supported by the available data.

**Important distinction:** A high diagnostic score represents stronger suspicion within the prototype's analysis. It is not a statistically calibrated probability or proof of a physical leak.

---

# 📈 Evaluation Approach

The system can be evaluated using scenario-based testing and suitable performance measures.

| Evaluation Area | What It Measures |
|---|---|
| Supply-Phase Identification | Correct identification of supply phases. |
| Fault / Leak Detection | Ability to distinguish abnormal and normal scenarios. |
| Precision | Proportion of predicted positive cases that are correct. |
| Recall | Proportion of actual positive cases identified. |
| F1-score | Balance between precision and recall. |
| Localization Performance | Ability to rank or identify the known simulated leak pipe. |
| Water-Loss Estimation Error | Difference between estimated and reference simulated water loss. |
| Diagnostic Explainability | Availability of evidence supporting the reported cause. |

Evaluation should use clearly identified test data and report the test conditions alongside every metric.

---

# 🚀 Getting Started

Follow the steps below to run the project locally.

## Prerequisites

Install the following:

| Requirement | Purpose |
|---|---|
| Python 3.13 | Backend and analysis |
| Node.js | Frontend runtime |
| npm | Frontend dependencies |
| Git | Repository management |
| VS Code | Development environment |

## 1. Clone the Repository

```bash
git clone https://github.com/AditiVishwase/JalRakshak.git
cd JalRakshak
```

## 2. Backend Setup

Create and activate a Python virtual environment.

**Windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

Install the backend dependencies using the dependency file available in the backend project.

```bash
cd backend
pip install -r requirements.txt
```

Start the FastAPI application:

```bash
uvicorn backend.main:app --reload
```

If running from the repository root, use the backend import path configured by the project. If running from inside `backend/`, use the corresponding local module path.

Backend address:

```text
http://127.0.0.1:8000
```

API documentation, when enabled:

```text
http://127.0.0.1:8000/docs
```

## 3. Frontend Setup

Open a separate terminal.

```bash
cd frontend
npm install
npm run dev
```

The Vite development server will display the local frontend address in the terminal, commonly:

```text
http://localhost:5173
```

## 4. Run the Application

1. Start the backend.
2. Start the frontend.
3. Open the frontend development URL.
4. Access the available dashboard modules.
5. Run the available network scenarios.
6. Review the resulting analysis and visualizations.

*Use the actual dependency files and scripts present in the repository. The commands above assume the conventional FastAPI and Vite setup.*

---

# 🎬 Demo Flow

The recommended JalRakshak demonstration follows this sequence:

| Stage | Demonstration | What to Explain |
|---|---|---|
| 01 | Open Dashboard | Introduce the JalRakshak platform. |
| 02 | Load Network Scenario | Explain the selected virtual network. |
| 03 | Show Supply Phase | Demonstrate supply-cycle intelligence. |
| 04 | Show Tank Condition | Explain estimated tank behaviour. |
| 05 | Introduce Abnormal Reading | Show why the condition needs investigation. |
| 06 | Run Diagnosis | Explain competing possible causes. |
| 07 | Show Hydraulic Analysis | Explain the WNTR and EPANET role. |
| 08 | View Candidate Pipes | Demonstrate suspected-pipe ranking. |
| 09 | Review Results | Explain evidence and inspection priority. |

### Suggested Demo Message

"JalRakshak does not simply detect an abnormal reading and call it a leak. It first understands the water supply cycle, checks other possible causes, and then uses hydraulic simulation to rank pipeline sections that may require inspection."

---

# ⚙️ Technical Feasibility

### Software Feasibility

The prototype uses widely available software technologies and open-source libraries, including Python, FastAPI, React, WNTR, and EPANET.

### Infrastructure Feasibility

The current prototype can run in a standard development environment without requiring a physical sensor network or a custom hardware installation.

### Scalability Potential

The modular design provides a foundation for future integration with:

- Additional water distribution zones.
- Real-time pressure sensors.
- Flow meters.
- Tank-level sensors.
- IoT communication systems.
- Larger hydraulic network models.
- Centralized water monitoring platforms.

### Risk and Mitigation

| Challenge | Proposed Approach |
|---|---|
| Missing tank-level readings | Use estimation and clearly label estimated conditions. |
| Poor hydraulic calibration | Calibrate the virtual model before applying it to real networks. |
| Limited sensor coverage | Use zone-level analysis and communicate uncertainty. |
| Similar hydraulic responses | Present alternative candidate pipes. |
| Limited leak examples | Generate additional simulation scenarios for evaluation. |

---

# 🌟 Innovation and USP

JalRakshak focuses on four connected ideas:

### 1. Supply-Aware Leak Detection

The system considers the supply phase before interpreting unusual pressure and flow readings.

### 2. Household Demand Intelligence

Tank filling and estimated household demand are considered so that normal consumption behaviour is less likely to be confused with leakage.

### 3. Explainable Competing-Cause Diagnosis

Instead of producing only a leak alert, the system investigates different possible causes and presents supporting evidence.

### 4. Simulation-Driven Leak Localization

Hydraulic simulation helps rank suspected pipeline sections, giving operators a more useful starting point for inspection.

### What Makes the Approach Different?

The central design contribution is the combination of supply-cycle understanding, tank-state estimation, competing-cause diagnosis, and hydraulic localization in one analysis workflow for intermittent water supply conditions.

---

# ⚠️ Limitations

JalRakshak is currently a software prototype evaluated using available data and virtual network scenarios.

The following limitations are important:

- The prototype does not establish a live connection to municipal water sensors.
- The virtual network is not a surveyed real-world municipal network.
- Tank conditions may be estimated rather than measured directly.
- Hydraulic localization produces candidate rankings, not guaranteed exact leak coordinates.
- Diagnostic scores are not necessarily calibrated probabilities.
- Simulation results require field validation before operational use.
- Performance on virtual scenarios does not guarantee the same performance in real distribution networks.

These limitations define the current scope and the areas requiring further development.

---

# 🛣️ Roadmap

| Development Stage | Planned Improvement |
|---|---|
| Current Prototype | Supply-cycle analysis, tank estimation, competing-cause diagnosis, and hydraulic simulation. |
| Phase 2 | Integration of real pressure and flow sensor readings. |
| Phase 3 | Improved hydraulic calibration using field network data. |
| Phase 4 | More advanced leak classification and localization methods. |
| Phase 5 | Multi-zone monitoring and centralized network management. |
| Phase 6 | Pilot testing with a real water distribution network. |

---

# 📚 Research and References

The development of JalRakshak is supported by research and technical resources related to hydraulic modelling, intermittent water supply, leakage detection, and data-driven network monitoring.

### Technical Documentation

- [EPANET – US Environmental Protection Agency](https://www.epa.gov/water-research/epanet)
- [WNTR – Water Network Tool for Resilience](https://github.com/USEPA/WNTR)
- [LeakDB – Water Network Leakage Dataset](https://github.com/KIOS-Research/LeakDB)
- [Pandas Documentation](https://pandas.pydata.org/docs/)
- [NetworkX Documentation](https://networkx.org/documentation/stable/)

### Research and Industry References

- [Minimum Night Flow research – MDPI Water](https://www.mdpi.com/2073-4441/11/1/48)
- [Hydraulic model-based leakage detection research – Frontiers in Water](https://doi.org/10.3389/frwa.2021.648622)
- [Intermittent water supply research – Frontiers in Water](https://doi.org/10.3389/frwa.2021.696630)
- [TaKaDu – Water Network Monitoring](https://www.takadu.com/)
- [Gutermann – Water Network Monitoring](https://www.gutermann-water.com/)

*Refer to the Research_and_Literature folder for the team's literature survey, paper summaries, research gap analysis, and collected publications. Verify full publication metadata before using references in formal submissions.*

---

# 👥 Team AStrix

**Project:** JalRakshak – Intelligent Leak Detection in Intermittent Water Supply Networks

**Competition:** Incursion 2027

**Track:** SC-3 – Water

**Institution:** Dnyaan Prasad Global University (StR), Pune

We are Team AStrix, working on a software-driven approach to improve understanding and investigation of water leakage in intermittent supply networks.

---

# 📜 License and Acknowledgements

JalRakshak is an academic project developed for the Incursion competition.

The project uses open-source technologies and research tools, including Python, FastAPI, React, WNTR, and EPANET.

Please refer to the individual licenses and usage terms of the external libraries, datasets, and research resources used in this repository.

A project-level license should be added before public redistribution.

---

<p align="center">
  <b>💧 JalRakshak — Making Every Drop Count.</b>
  <br/>
  <i>Understand the supply. Investigate the anomaly. Prioritize the leak.</i>
  <br/><br/>
  <a href="https://jalrakshak-production.up.railway.app/">🌐 Open Live Application</a>
  &nbsp; | &nbsp;
  <a href="https://github.com/AditiVishwase/JalRakshak">💻 Explore GitHub</a>
</p>
