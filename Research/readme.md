# Research and Literature – JalRakshak

## 1. Overview

This folder contains the research work, literature survey, technical references, and comparative analysis carried out for **JalRakshak – Intelligent Leak Detection in Intermittent Water Supply Networks**.

The purpose of this folder is to document existing research, understand current leakage detection methods, identify research gaps, and explain how JalRakshak addresses the identified challenges.

## 2. Objectives

- Study existing water leakage detection techniques.
- Understand the challenges of intermittent water supply networks.
- Review hydraulic modelling and simulation approaches.
- Explore pressure-based and flow-based leak detection methods.
- Study the use of EPANET and WNTR for water network analysis.
- Identify limitations in existing solutions.
- Document the research gap and innovation behind JalRakshak.
- Support the technical decisions made during project development.

## 3. Folder Structure

```text
Research_and_Literature/
│
├── README.md
│
├── 01_Literature_Survey.pdf
│
├── 02_Research_Gap_and_Innovation.pdf
│
├── 03_Research_Paper_Summaries.pdf
│
├── 04_Existing_System_Analysis.pdf
│
├── 05_Comparative_Study.pdf
│
├── 06_References_and_Bibliography.pdf
│
└── Research_Papers/
    ├── Research_Paper_01.pdf
    ├── Research_Paper_02.pdf
    ├── Research_Paper_03.pdf
    └── Additional_Papers/
```

## 4. Documents Included

| Document | Description |
|---|---|
| Literature Survey | Review of research related to water leakage detection and intermittent supply systems. |
| Research Gap and Innovation | Identifies limitations in existing approaches and explains JalRakshak's contributions. |
| Research Paper Summaries | Summaries of relevant academic papers, including their methods and findings. |
| Existing System Analysis | Study of existing tools, platforms, and leakage detection techniques. |
| Comparative Study | Comparison of existing approaches with the proposed JalRakshak system. |
| References and Bibliography | List of research papers, technical documentation, and other sources used. |
| Research Papers | Original research papers and technical publications collected for reference. |

## 5. Main Research Areas

The research focuses on the following areas:

1. Water leakage detection in distribution networks.
2. Intermittent water supply and supply-cycle analysis.
3. Pressure and flow-based anomaly detection.
4. Minimum Night Flow (MNF) analysis.
5. Hydraulic modelling and simulation.
6. EPANET and WNTR-based network analysis.
7. Machine learning and data-driven leakage detection.
8. Leak localization and inspection prioritization.
9. Tank-state estimation and competing-cause diagnosis.

## 6. Research Tools and References

The project research considers the following tools and systems:

- **EPANET:** Hydraulic modelling and simulation of water distribution networks.
- **WNTR:** Python-based toolkit for water network analysis and simulation.
- **LeakDB:** Research dataset for water distribution network leak detection.
- **TaKaDu:** Water network monitoring and event management platform.
- **Gutermann ZONESCAN AI:** Acoustic-based leakage monitoring solution.
- **HWM PermaNET+:** Permanent water network monitoring technology.

These tools and platforms are included for technical understanding and comparison. Their inclusion does not imply that JalRakshak directly integrates with them.

## 7. Research Contribution to JalRakshak

The research supports the development of four major modules:

- **Supply-Cycle Intelligence:** Understands supply phases such as OFF, Start, Active, and Shutdown.
- **Tank-State Estimation:** Estimates tank conditions using available inflow and consumption information.
- **Competing-Cause Diagnosis:** Evaluates possible causes such as leakage, abnormal demand, tank filling, valve conditions, and sensor faults.
- **Hydraulic Localization:** Uses hydraulic simulation to rank suspected pipeline sections for inspection.

## 8. Research Integrity

- Use authentic research papers and reliable technical documentation.
- Provide complete references for all external sources.
- Do not present assumptions or simulated results as real-world measurements.
- Clearly distinguish existing research from JalRakshak's proposed contribution.
- Verify publication details, author names, dates, and DOI links before final submission.
- Do not claim that a research paper proves a feature implemented in JalRakshak unless its findings support that claim.

## 9. Purpose of This Folder

This folder provides the research foundation for JalRakshak. It demonstrates the background study, existing-system analysis, identified research gap, and technical reasoning behind the proposed solution.

**Project:** JalRakshak – Intelligent Leak Detection in Intermittent Water Supply Networks  
**Team:** AStrix  
**Track:** SC-3 – Water
