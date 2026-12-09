# CyberShield: Comprehensive Experiment Plan

**Document**: `docs/24_EXPERIMENT_PLAN.md`  
**Status**: [DESIGN DECISION] Finalized  

---

## 1. Benchmarking Matrix

[DESIGN DECISION]  
To rigorously test the primary research question, CyberShield defines four formal benchmark conditions across all domain committees:

| Experiment ID | Condition / Strategy | Mathematical Rule |
| :--- | :--- | :--- |
| **EXP-BASE-A** | Best Standalone Specialist | $\mathcal{P}(x) = \hat{p}_{\text{best}}(x)$ |
| **EXP-BASE-B** | Hard Majority Voting | $\hat{y} = \text{mode}(\hat{y}_1, \dots, \hat{y}_K)$ |
| **EXP-BASE-C** | Unweighted Equal Average | $\mathcal{P}(x) = \frac{1}{K}\sum_{i=1}^K \hat{p}_i(x)$ |
| **EXP-PROPOSED**| CyberShield Reliability-Aware Fusion | $\mathcal{P}^*(x) = \frac{\sum w_i(x) \hat{p}_i(x)}{\sum w_i(x)}$ |

---

## 2. Cross-Dataset Generalization Protocol

[DESIGN DECISION]  
- **NetFlow Cross-Evaluation**: Model trained on CIC-IDS2017 evaluated on common flow feature subset of UNSW-NB15 to quantify domain shift and verify how reliability weights adapt to out-of-distribution shifts.
- **IoT Cross-Evaluation**: Model trained on BoT-IoT tested directly on TON_IoT network telemetry.
