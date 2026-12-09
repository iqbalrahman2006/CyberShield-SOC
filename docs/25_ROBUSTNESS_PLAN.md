# CyberShield: Robustness Testing & Perturbation Protocols

**Document**: `docs/25_ROBUSTNESS_PLAN.md`  
**Status**: [DESIGN DECISION] Finalized  

---

## 1. Controlled Perturbation Experiments

[EXPERIMENTAL]  
To evaluate resilience against noisy network conditions and evasion attempts, the test partition of each dataset is subjected to controlled synthetic degradation:

### 1. Gaussian Feature Noise Injection
$$x_{\text{perturbed}} = x + \epsilon, \quad \epsilon \sim \mathcal{N}(0, \sigma^2 \cdot \text{Var}(X))$$
for noise levels $\sigma \in \{0.05, 0.10, 0.20\}$.

### 2. Random Feature Missingness / Dropouts
Simulates sensor loss by setting a fraction $p_{\text{drop}} \in \{0.10, 0.25\}$ of features to `NaN`.

### 3. Hypothesis under Perturbation:
CyberShield's dynamic input quality penalty ($\text{Qual}_{\text{input}}$) will automatically down-weight degraded features and models, demonstrating a significantly lower performance decay slope ($\Delta F1 / \Delta \sigma$) than unweighted baselines.
