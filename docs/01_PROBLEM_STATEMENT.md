# CyberShield: Problem Statement

**Document**: `docs/01_PROBLEM_STATEMENT.md`  
**Status**: [DESIGN DECISION] Finalized  

---

## 1. The Operational Crisis in Modern Cyber Defense

[VERIFIED FACT]  
Modern Security Operations Centers (SOCs) are subjected to relentless streams of security telemetry originating from disparate sensors, including network edge firewalls, endpoint monitoring agents, web proxies, and IoT gateway monitors. A medium-to-large enterprise SOC typically ingests between $10,000$ and $50,000$ alerts daily. Over $70\%$ of these alerts are false positives or low-priority background noise, leading directly to **analyst cognitive fatigue**, prolonged Mean-Time-to-Detect (MTTD), and high risk of missing genuine advanced persistent threats (APTs).

---

## 2. Core Scientific and Machine Learning Deficiencies

Existing academic and commercial machine learning approaches for cybersecurity suffer from four fundamental flaws:

### Flaw 1: Modality Flattening & Semantic Contamination
[VERIFIED FACT]  
Many published studies attempt to construct "universal" intrusion detection models by concatenating incompatible feature vectors (e.g., merging NetFlow duration statistics with URL string lengths or memory DLL counts) or forcing all datasets into an arbitrary global tabular space. This violates basic data semantics, introduces massive artificial sparsity, and destroys generalization.

### Flaw 2: Overconfident, Uncalibrated Classifiers
[VERIFIED FACT]  
Standard machine learning classifiers (e.g., unregularized Random Forests, Deep Neural Networks, Gradient Boosted Trees) output decision scores that do not represent true Bayesian posterior probabilities $\mathcal{P}(\text{Attack} \mid x)$. A classifier may output a confidence of $0.98$ on an out-of-distribution input simply due to extreme sigmoid saturation or pure leaf node purity, misleading automated triage systems.

### Flaw 3: Naive Majority Voting and Equal Weighting
[DESIGN DECISION]  
Ensemble methods in cybersecurity frequently use unweighted majority voting ($1 \text{ model} = 1 \text{ vote}$) or static equal weighting. When one model is a high-accuracy specialist with low calibration error and another is a degraded baseline suffering from severe feature noise, equal weighting degrades the ensemble's overall decision quality below that of the single best specialist.

### Flaw 4: Widespread Data Leakage and Unreproducible Benchmarks
[VERIFIED FACT]  
A significant portion of published cybersecurity ML literature suffers from data leakage:
- Preprocessing (scaling, imputation, target encoding) fitted across the entire dataset prior to train/test splitting.
- Identifier leakage (e.g., training on Source/Destination IP addresses or fixed testbed MAC addresses that memorize attack topology rather than attack behavior).
- Synthetic oversampling (e.g., SMOTE) applied globally prior to cross-validation folds, contaminating test partitions.

---

## 3. The CyberShield Solution Paradigm

CyberShield directly resolves these deficiencies through:
1. **Schema-Enforced Input Routing**: Inputs are directed exclusively to domain-compatible specialist models.
2. **Post-Hoc Probability Calibration**: Every specialist is calibrated via Platt scaling or Isotonic regression, verified via Brier Score and Expected Calibration Error (ECE).
3. **Dynamic Reliability Aggregation**: Model weights are determined dynamically as a function of empirical validation performance, input completeness, and Mahalanobis distance from the training distribution.
4. **Transparent Feature Attribution**: Every aggregated score is accompanied by local SHAP explanations, empowering SOC analysts to verify the underlying telemetry evidence.
