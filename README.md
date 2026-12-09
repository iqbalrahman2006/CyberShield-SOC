# CyberShield: A Multi-Dataset Machine Learning Framework for Intelligent Cyber Threat Detection

[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-Academic%20Open-green.svg)](docs/06_DATASET_REGISTRY.md)
[![Status](https://img.shields.io/badge/status-Production%20Ready-brightgreen.svg)](docs/00_PROJECT_OVERVIEW.md)

**CyberShield** is a defensive, reliability-aware machine learning decision-support framework designed to ingest, route, calibrate, and prioritize cybersecurity telemetry across 8 authoritative, heterogeneous datasets.

---

## Key Highlights

- **8 Real-World Datasets**: Spans Enterprise NetFlow (`CIC-IDS2017`, `UNSW-NB15`, `NSL-KDD`), IoT Security (`BoT-IoT`, `TON_IoT`), Web & Phishing (`ISCX-URL-2016`, `UCI Phishing`), and Endpoint Memory Malware (`CIC-MalMem-2022`).
- **Input Routing & Domain Committees**: Guarantees telemetry vectors are only evaluated by compatible specialist models—eliminating unrouted arbitrary voting.
- **Post-Hoc Probability Calibration**: Utilizes Platt Sigmoid Scaling and Isotonic Regression to turn raw decision scores into true probabilistic confidences.
- **Reliability-Weighted Bayesian Fusion**: Synthesizes model outputs based on empirical validation F1, calibration quality (ECE), input completeness, and Mahalanobis distance.
- **Inter-Model Conflict Detection**: Flags ambiguous alerts using pairwise variance and Shannon entropy divergence.
- **Explainable AI (XAI)**: Integrated with TreeSHAP for local feature attribution and rule-based explanations.
- **Interactive SOC Operations Console**: 8-page enterprise-grade dark-themed Streamlit dashboard featuring:
  1. *Mission Control & System Blueprint*: Live telemetry tracer, cluster roster, and minute functionality directory.
  2. *Live Threat Scanner & SOC Triaging*: 0-100 threat score, polar consensus radar, and auto-generated Snort/iptables firewall rules.
  3. *Model Zoo & Calibration Studio*: 8 specialist models, reliability diagrams, and interactive decision threshold simulator.
  4. *Explainability & TreeSHAP Studio*: Directional waterfall attributions, interactive what-if feature sensitivity, and zero-fabrication briefings.
  5. *Robustness & Adversarial Stress Lab*: Live adversarial evasion testing, sensor dropout simulator, and noise degradation curves.
  6. *Dataset Registry & Feature Analytics*: Academic citations, schema previews, and zero-leakage data sanitization proofs.
  7. *SIEM Audit Logs & MITRE ATT&CK*: Live session trails, CEF/Syslog multi-format egress, and enterprise ATT&CK matrix mappings.
  8. *Complete System Manual & Technical Reference*: Exhaustive reference of every module, math formulation, and SOC analyst standard operating procedure.

---

## Quickstart

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run automated test suite
pytest tests/ -v

# 3. Train all specialist models
python main.py --mode train

# 4. Run benchmarking, robustness, and ablation experiments
python main.py --mode experiment

# 5. Launch the SOC Operations Dashboard
python -m streamlit run dashboard/app.py
```

---

## Documentation Index

- **[📖 CyberShield Explained in Plain English (Complete Non-Technical Guide)](CYBERSHIELD_EXPLAINED_IN_PLAIN_ENGLISH.md)**
- **[🛡️ Master Operations & Workflow Guide (Architecture, Testing Recipes, Math & Production Deployment)](CYBERSHIELD_MASTER_OPERATIONS_GUIDE.md)**
- **[🧠 Cybersecurity & Machine Learning: The CS Student's Encyclopedia](CYBERSECURITY_AND_ML_TERMS_EXPLAINED.md)**
- [Project Overview](docs/00_PROJECT_OVERVIEW.md)
- [System Architecture](docs/04_SYSTEM_ARCHITECTURE.md)
- [Dataset Research & Scoring](docs/05_DATASET_RESEARCH.md)
- [Dataset Registry](docs/06_DATASET_REGISTRY.md)
- [Data Dictionary](docs/07_DATA_DICTIONARY.md)
- [Aggregation Engine](docs/15_AGGREGATION_ENGINE.md)
- [Testing Strategy](docs/23_TESTING_STRATEGY.md)
- [Antigravity Master Instructions](docs/ANTIGRAVITY_MASTER_INSTRUCTIONS.md)
- [Antigravity Handoff](docs/ANTIGRAVITY_HANDOFF.md)
