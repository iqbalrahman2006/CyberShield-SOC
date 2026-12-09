# CyberShield: Explainable AI (XAI) Architecture

**Document**: `docs/19_EXPLAINABILITY.md`  
**Status**: [DESIGN DECISION] Finalized  

---

## 1. Feature Attribution via TreeSHAP

[DESIGN DECISION]  
CyberShield integrates `shap.TreeExplainer` for tree-based ensemble specialists to compute exact Shapley values $\phi_j(x)$ for each input feature $j$:
$$f(x) = \phi_0 + \sum_{j=1}^D \phi_j(x)$$
where $\phi_0$ is the base expected model value, and $\phi_j(x)$ represents the marginal contribution of feature $j$ pushing the decision toward or away from an attack classification.

---

## 2. Zero-Fabrication Rule-Based Synthesis

[IMPORTANT]  
CyberShield strictly forbids free-form LLM hallucination of explanations. Natural-language summaries are generated deterministically by formatting top-$K$ positive SHAP feature contributions:
```python
# Template:
# "{feature_name} ({observed_value}) contributed strongly (+{shap_val:.3f}) toward {predicted_label}."
```
Example Output:
> *"High flow packet transmission rate (45,120 pkts/s) and active SYN flags contributed strongly (+0.382 and +0.245 SHAP) toward the DDoS classification."*
