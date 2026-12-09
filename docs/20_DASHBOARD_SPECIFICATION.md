# CyberShield: SOC Dashboard Specification

**Document**: `docs/20_DASHBOARD_SPECIFICATION.md`  
**Status**: [DESIGN DECISION] Finalized  

---

## 1. Streamlit Multi-Page UI Architecture

[DESIGN DECISION]  
CyberShield provides a clean, modern, dark-themed Streamlit web interface (`dashboard/app.py`) for security analysts and researchers.

### Core Dashboard Pages:
1. **Overview & Architecture**: Live telemetry stream metrics, system health, active specialist committee status.
2. **Interactive Threat Scanner**: Live sample scanner where analysts can paste JSON telemetry, select domain presets (NetFlow, IoT, URL, Memory), inspect committee votes, view Threat Scores ($0-100$), and view conflict flags.
3. **Model Performance & Benchmarks**: Confusion matrices, ROC/PR curves, Brier scores, and calibration reliability diagrams across all 8 datasets.
4. **Explainability & SHAP Studio**: Interactive waterfall and bar charts displaying feature importance and local sample attributions.
5. **Robustness & Domain Shift Studio**: Real-time noise injection sliders ($\sigma$) and cross-dataset evaluation visualizers.
6. **Dataset Catalog & Provenance**: Searchable registry of all 8 datasets, licenses, DOIs, and feature schemas.
7. **Experiment & Audit Logs**: Machine-readable JSON logs of all inference events with UUID traceability.
