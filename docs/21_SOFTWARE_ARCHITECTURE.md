# CyberShield: Software Architecture & Codebase Layout

**Document**: `docs/21_SOFTWARE_ARCHITECTURE.md`  
**Status**: [DESIGN DECISION] Finalized  

---

## 1. Modular Python Package Repository Layout

```
cybershield/
│
├── configs/                          <- Centralized YAML configuration files
│   ├── config.yaml                   <- System-wide defaults & logging levels
│   ├── datasets.yaml                 <- 8 dataset paths, splits, and schemas
│   ├── models.yaml                   <- Model zoo hyperparameters & seeds
│   └── routing.yaml                  <- Router schema signatures & committee maps
│
├── data/                             <- Raw and processed data partitions (gitignored)
│   ├── raw/
│   └── processed/
│
├── docs/                             <- Exhaustive 34-document architecture package
│
├── models/                           <- Serialized model binaries & calibrators
│   ├── spec_net_cic17/
│   ├── spec_net_unsw15/
│   ├── spec_net_nslkdd/
│   ├── spec_iot_bot/
│   ├── spec_iot_ton/
│   ├── spec_web_url/
│   ├── spec_web_phish/
│   └── spec_mem_mal/
│
├── src/                              <- Core CyberShield Python package
│   ├── __init__.py
│   ├── data/                         <- Dataset adapters, validators, downloaders
│   │   ├── __init__.py
│   │   ├── adapter_base.py
│   │   ├── adapters.py
│   │   └── validator.py
│   ├── preprocessing/                <- Leak-free scalers, imputers, encoders
│   │   ├── __init__.py
│   │   └── pipeline.py
│   ├── features/                     <- Feature engineering & selection
│   │   ├── __init__.py
│   │   └── engineer.py
│   ├── models/                       <- Specialist models, baselines, calibrators
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── calibrator.py
│   │   └── specialists.py
│   ├── routing/                      <- Domain classifier & schema inspector
│   │   ├── __init__.py
│   │   └── router.py
│   ├── aggregation/                  <- Reliability engine, conflict detector, fusion
│   │   ├── __init__.py
│   │   ├── reliability.py
│   │   ├── conflict.py
│   │   └── engine.py
│   ├── scoring/                      <- Threat score & severity tier calculation
│   │   ├── __init__.py
│   │   └── threat_scorer.py
│   ├── explainability/               <- TreeSHAP & feature attribution
│   │   ├── __init__.py
│   │   └── explainer.py
│   ├── inference/                    <- End-to-end operational pipeline
│   │   ├── __init__.py
│   │   └── pipeline.py
│   ├── evaluation/                   <- Metrics, calibration, cross-dataset evaluators
│   │   ├── __init__.py
│   │   └── evaluator.py
│   └── utils/                        <- Logging, schema validation, hashing
│       ├── __init__.py
│       ├── logger.py
│       └── schema.py
│
├── dashboard/                        <- Streamlit SOC web dashboard
│   ├── app.py
│   └── components/
│
├── tests/                            <- Pytest test suite
│   ├── test_routing.py
│   ├── test_aggregation.py
│   ├── test_preprocessing.py
│   ├── test_schemas.py
│   └── test_calibration.py
│
├── scripts/                          <- Automation and CLI runner scripts
│   ├── download_datasets.py
│   ├── train_specialists.py
│   ├── evaluate_all.py
│   └── run_experiments.py
│
├── requirements.txt                  <- Frozen Python dependencies
├── README.md                         <- Project overview & quickstart
└── main.py                           <- Unified CLI entrypoint
```
