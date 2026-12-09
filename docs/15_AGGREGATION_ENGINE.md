# CyberShield: Reliability-Aware Aggregation Engine

**Document**: `docs/15_AGGREGATION_ENGINE.md`  
**Status**: [DESIGN DECISION] Finalized  

---

## 1. Mathematical Formulation of Aggregation

[DESIGN DECISION]  
Given an incoming vector $x$ dispatched to a specialist committee $C = \{m_1, m_2, \dots, m_K\}$ of $K$ models, each model produces a calibrated posterior threat probability $\hat{p}_i(x) \in [0, 1]$ and is assigned a dynamic reliability weight $w_i(x) \ge 0$.

The aggregated Bayesian threat probability $\mathcal{P}^*(x)$ is computed as:
$$\mathcal{P}^*(x) = \frac{\sum_{i=1}^K w_i(x) \cdot \hat{p}_i(x)}{\sum_{i=1}^K w_i(x)}$$

---

## 2. Multi-Component Reliability Weight Formulation

[DESIGN DECISION]  
The dynamic weight $w_i(x)$ for specialist $i$ is formulated across three orthogonal dimensions:
$$w_i(x) = \alpha \cdot \text{Rel}_{\text{hist}}(i) + \beta \cdot \text{Qual}_{\text{input}}(x, i) + \gamma \cdot \text{Conf}_{\text{calib}}(\hat{p}_i(x))$$
where:
1. **Historical Calibration-Penalized Performance ($\text{Rel}_{\text{hist}}$)**:
   $$\text{Rel}_{\text{hist}}(i) = F1_{\text{macro}}(i, \mathcal{D}_{\text{val}}) \cdot (1 - \text{ECE}_i)$$
2. **Input Completeness & In-Distribution Support ($\text{Qual}_{\text{input}}$)**:
   $$\text{Qual}_{\text{input}}(x, i) = \left( 1 - \frac{N_{\text{missing}}(x)}{D_i} \right) \cdot \exp\left( -\frac{1}{2} \frac{d_M(x, \mu_i)^2}{D_i} \right)$$
   where $d_M(x, \mu_i) = \sqrt{(x - \mu_i)^T \Sigma_i^{-1} (x - \mu_i)}$ is the Mahalanobis distance from the training distribution centroid $\mu_i$ with covariance $\Sigma_i$, and $D_i$ is feature dimensionality.
3. **Calibrated Prediction Certainty ($\text{Conf}_{\text{calib}}$)**:
   $$\text{Conf}_{\text{calib}}(\hat{p}_i(x)) = 2 \cdot \left| \hat{p}_i(x) - 0.5 \right|$$
4. **Weighting Hyperparameters**: Default $\alpha = 0.50$, $\beta = 0.30$, $\gamma = 0.20$ with $\alpha + \beta + \gamma = 1.0$.

---

## 3. Comparison with Baseline Strategies

| Aggregation Strategy | Mathematical Definition | Failure Mode / Vulnerability |
| :--- | :--- | :--- |
| **Best Individual Specialist** | $\mathcal{P}(x) = \hat{p}_{\text{best}}(x)$ | Fragile under localized feature noise or single-model blindspots. |
| **Hard Majority Voting** | $\hat{y} = \text{mode}(\hat{y}_1, \dots, \hat{y}_K)$ | Destroys probabilistic nuance; treats low-quality and high-quality models equally. |
| **Equal-Weight Soft Average**| $\mathcal{P}(x) = \frac{1}{K}\sum_{i=1}^K \hat{p}_i(x)$ | Vulnerable to poisoned or out-of-distribution degraded models pulling down the ensemble. |
| **CyberShield Reliability Fusion**| $\mathcal{P}^*(x) = \frac{\sum w_i(x) \hat{p}_i(x)}{\sum w_i(x)}$ | **Robust**: Automatically suppresses uncalibrated, noisy, or out-of-distribution specialist outputs. |
