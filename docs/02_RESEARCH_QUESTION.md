# CyberShield: Formal Research Question & Experimental Methodology

**Document**: `docs/02_RESEARCH_QUESTION.md`  
**Status**: [DESIGN DECISION] Finalized  

---

## 1. Primary Research Question

[DESIGN DECISION]  
**Core Research Question**:  
> *"Can a reliability-aware, calibration-enforced multi-model aggregation framework trained across heterogeneous cybersecurity datasets provide more robust, well-calibrated, and interpretable threat assessment than individual specialist classifiers, naive majority voting, and static equal-weight aggregation under conditions of input noise and domain shift?"*

---

## 2. Formal Hypotheses

### Primary Hypothesis ($H_1$)
[EXPERIMENTAL]  
A dynamic reliability-weighted aggregation engine that computes weights as a joint function of model calibration quality ($1 - \text{ECE}$), historical validation $F1_{\text{macro}}$, input data completeness, and out-of-distribution distance will achieve a statistically significant improvement in:
1. **Expected Calibration Error (ECE)** (reduction of $\ge 25\%$ compared to uncalibrated ensembles),
2. **Brier Score** (reduction of $\ge 15\%$), and
3. **PR-AUC and Macro-F1** under synthetic feature noise and cross-dataset evaluation, compared to standalone single models, majority voting, and equal-weight averaging.

### Null Hypothesis ($H_0$)
[EXPERIMENTAL]  
Dynamic reliability-weighted aggregation produces no statistically significant difference ($p > 0.05$ under a two-tailed paired Wilcoxon signed-rank test or 5x2 cross-validation paired $t$-test) in calibration error, Brier score, or detection $F1$ compared to standard equal-weight averaging or the single best specialist model.

---

## 3. Variables Definition

### Independent Variables (IVs):
1. **Aggregation Strategy**:
   - Baseline 1: Single Best Individual Specialist Model.
   - Baseline 2: Hard Majority Voting ($1 \text{ model} = 1 \text{ vote}$).
   - Baseline 3: Equal-Weight Soft Voting ($\frac{1}{K}\sum \hat{p}_i$).
   - Proposed Method: CyberShield Reliability-Aware Weighted Aggregation ($\frac{\sum w_i \hat{p}_i}{\sum w_i}$).
2. **Calibration Method**: None (Raw Output) vs. Platt Sigmoid Scaling vs. Isotonic Regression.
3. **Input Perturbation Level**: Clean test sets vs. Gaussian noise ($\sigma \in \{0.05, 0.1, 0.2\}$) vs. Random Feature Dropout ($p_{\text{drop}} \in \{0.1, 0.25\}$).
4. **Dataset Domain Shift**: In-distribution evaluation vs. Cross-dataset evaluation (e.g., CIC-IDS2017 trained model tested on UNSW-NB15 mapped flow semantics).

### Dependent Variables (DVs):
1. **Calibration Quality**: Expected Calibration Error ($\text{ECE}$), Maximum Calibration Error ($\text{MCE}$), Brier Score ($\text{BS}$).
2. **Discriminative Performance**: Precision-Recall Area Under Curve ($\text{PR-AUC}$), Receiver Operating Characteristic AUC ($\text{ROC-AUC}$), Macro-averaged $F1$-score ($F1_{\text{macro}}$), False Positive Rate ($\text{FPR}$ at $95\%$ Recall).
3. **Robustness & Stability**: Performance degradation slope ($\Delta F1 / \Delta \sigma$) under feature noise.
4. **Computational Latency**: Mean inference latency ($\text{ms/sample}$) and memory footprint ($\text{MB}$).
