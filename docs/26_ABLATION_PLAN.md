# CyberShield: Systematic Ablation Study Plan

**Document**: `docs/26_ABLATION_PLAN.md`  
**Status**: [DESIGN DECISION] Finalized  

---

## 1. Component Ablation Matrix

[DESIGN DECISION]  
To isolate and measure the exact contribution of each architectural component, CyberShield executes 5 systematic ablation configurations:

| Ablation ID | Configuration Description | Purpose |
| :--- | :--- | :--- |
| **ABL-01** | **Full CyberShield** (All components active: $\alpha=0.5, \beta=0.3, \gamma=0.2$ + Calibration + Conflict) | Proposed complete system reference. |
| **ABL-02** | **CyberShield w/o Probability Calibration** (Raw decision scores $\hat{s}_i$ used in place of $\hat{p}_i$) | Measures specific value of Platt/Isotonic calibration. |
| **ABL-03** | **CyberShield w/o Input Quality Factor** ($\beta = 0.0, \alpha = 0.7, \gamma = 0.3$) | Measures impact of Mahalanobis distance & missingness penalty under noise. |
| **ABL-04** | **CyberShield w/o Historical Performance** ($\alpha = 0.0, \beta = 0.6, \gamma = 0.4$) | Measures importance of empirical validation $F1$ weighting. |
| **ABL-05** | **CyberShield w/o Conflict Detection** (Disagreement metrics disabled) | Measures sensitivity of human escalation workflows. |
