# CyberShield: Evaluation Protocol & Statistical Metrics

**Document**: `docs/12_EVALUATION_PROTOCOL.md`  
**Status**: [DESIGN DECISION] Finalized  

---

## 1. Multi-Metric Evaluation Framework

[IMPORTANT]  
Because cybersecurity datasets exhibit severe class imbalance (e.g., BoT-IoT contains 99.9% malicious traffic; CIC-IDS2017 contains 80% benign traffic with rare attack subclasses), **standard Accuracy is strictly forbidden as a standalone primary metric**.

### Mandatory Evaluation Metrics:
1. **Precision-Recall Area Under Curve (PR-AUC)**: Primary metric for imbalanced anomaly detection. Evaluates trade-offs without being distorted by large true negative counts.
2. **Macro-Averaged F1-Score ($F1_{\text{macro}}$)**: Primary multiclass metric. Computes unweighted mean of per-class F1-scores, ensuring minority attacks (e.g., Heartbleed, Infiltration, Worms) are equally weighted:
   $$F1_{\text{macro}} = \frac{1}{C} \sum_{c=1}^C \frac{2 \cdot P_c \cdot R_c}{P_c + R_c}$$
3. **Receiver Operating Characteristic AUC (ROC-AUC)**: Overall discriminative capability across decision thresholds.
4. **False Positive Rate at 95% Recall ($\text{FPR}_{@95\%\text{TPR}}$)**: Quantifies operational burden on SOC analysts under strict detection requirements:
   $$\text{FPR} = \frac{\text{FP}}{\text{FP} + \text{TN}}$$
5. **Expected Calibration Error (ECE)**:
   $$\text{ECE} = \sum_{m=1}^M \frac{|B_m|}{N} \left| \text{acc}(B_m) - \text{conf}(B_m) \right|$$
   where predictions are partitioned into $M=10$ equally spaced confidence bins $B_m$.
6. **Brier Score (BS)**: Mean squared error between calibrated probability and binary truth:
   $$\text{BS} = \frac{1}{N} \sum_{i=1}^N (\hat{p}_i - y_i)^2$$

---

## 2. Statistical Significance Testing

[DESIGN DECISION]  
To validate whether CyberShield's reliability aggregation outperforms individual baselines:
- **Test**: Two-tailed Paired Wilcoxon Signed-Rank Test across 10 cross-validation / test resamples.
- **Significance Threshold**: $\alpha = 0.05$. Results are considered statistically significant if $p < 0.05$.
