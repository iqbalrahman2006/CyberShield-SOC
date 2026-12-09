# CyberShield: Reliability Model & Probability Calibration

**Document**: `docs/16_RELIABILITY_MODEL.md`  
**Status**: [DESIGN DECISION] Finalized  

---

## 1. Post-Hoc Probability Calibration

[DESIGN DECISION]  
Tree-based ensembles (such as Random Forests and LightGBM) output margin scores or leaf sample ratios that frequently push probabilities toward extreme values ($0.0$ or $1.0$) or exhibit piecewise step functions. To ensure probabilities reflect empirical risk, every specialist model undergoes post-hoc calibration on held-out validation folds.

### Calibration Formulation (Platt Sigmoid Scaling):
Given raw specialist decision score $\hat{s}_i(x)$, the calibrated probability is:
$$\hat{p}_i(x) = \frac{1}{1 + \exp(-(A_i \hat{s}_i(x) + B_i))}$$
where parameters $A_i, B_i \in \mathbb{R}$ are optimized via maximum likelihood estimation (minimizing negative log-loss) strictly on the validation set $\mathcal{D}_{\text{val}}$.

---

## 2. Calibration Verification Curves & Metrics

Each calibrator is evaluated via:
1. **Expected Calibration Error (ECE)**: Target $\text{ECE} < 0.05$.
2. **Maximum Calibration Error (MCE)**: Target $\text{MCE} < 0.15$.
3. **Brier Score (BS)**: Mean squared error against ground truth $y \in \{0, 1\}$.
