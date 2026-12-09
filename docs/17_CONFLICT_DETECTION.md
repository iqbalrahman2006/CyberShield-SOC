# CyberShield: Conflict & Divergence Detection

**Document**: `docs/17_CONFLICT_DETECTION.md`  
**Status**: [DESIGN DECISION] Finalized  

---

## 1. Quantification of Inter-Model Disagreement

[DESIGN DECISION]  
When multiple specialist models in a domain committee evaluate the same event, divergent predictions indicate either localized model blindspots, adversarial evasion artifacts, or borderline feature ambiguities. CyberShield explicitly computes two complementary conflict metrics:

### Metric 1: Weighted Pairwise Probability Variance ($\Delta_{\text{var}}$)
$$\Delta_{\text{var}}(x) = \frac{\sum_{i=1}^K w_i(x) \cdot \left( \hat{p}_i(x) - \mathcal{P}^*(x) \right)^2}{\sum_{i=1}^K w_i(x)}$$

### Metric 2: Weighted Shannon Entropy Divergence ($\Delta_{\text{entropy}}$)
$$\Delta_{\text{entropy}}(x) = H(\mathcal{P}^*(x)) - \sum_{i=1}^K \frac{w_i(x)}{\sum w_j} H(\hat{p}_i(x))$$
where $H(p) = -p \log_2(p) - (1-p) \log_2(1-p)$ is the binary Shannon entropy.

---

## 2. Conflict Flagging & Human Analyst Triage Rules

```
IF Δ_var(x) > τ_conflict (Default: 0.08) OR is_class_disagreement(m_1, m_2):
    is_conflicted = TRUE
    triage_priority = "ELEVATED_HUMAN_TRIAGE"
    alert_message = "Specialist committee models exhibit significant prediction divergence. Escalate to Tier-2 SOC Analyst."
ELSE:
    is_conflicted = FALSE
    triage_priority = "STANDARD_AUTOMATED_TRIAGE"
```
