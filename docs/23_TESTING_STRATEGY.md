# CyberShield: Automated Testing & QA Strategy

**Document**: `docs/23_TESTING_STRATEGY.md`  
**Status**: [DESIGN DECISION] Finalized  

---

## 1. Test Suite Architecture

[DESIGN DECISION]  
CyberShield implements a rigorous `pytest` test suite covering 5 testing levels:

```
tests/
├── test_schemas.py          -> Validates Pydantic/JSON model output schemas.
├── test_routing.py          -> Tests schema inspector, domain classification, and error raising on malformed input.
├── test_preprocessing.py    -> Asserts zero data leakage, scaling bounds, and imputation integrity.
├── test_calibration.py      -> Validates Platt scaling bounds (probabilities strictly in [0, 1]).
├── test_aggregation.py      -> Verifies reliability weighting math, normalized sums, and conflict detection triggers.
└── test_dashboard_smoke.py  -> Smoke tests Streamlit components and rendering without crashes.
```

---

## 2. Mandatory Test Assertions

1. **Leakage Prevention Assertion**: Verifies that preprocessing scalers fitted on `X_train` have $\mu, \sigma$ distinct from whole dataset metrics.
2. **Probability Bounds Assertion**: Asserts that all calibrated specialist outputs $\hat{p}_i(x)$ satisfy $0.0 \le \hat{p}_i(x) \le 1.0$.
3. **Weight Normalization Assertion**: Asserts that dynamic reliability weights $\sum_{i=1}^K w_i(x) = 1.0 \pm 10^{-6}$.
4. **Extreme Edge Cases**: Verifies that empty inputs, inputs with $100\%$ missing values, and corrupted data types raise clean, typed exceptions (`IncompatibleSchemaError`, `DataQualityError`) without unhandled stack traces.
