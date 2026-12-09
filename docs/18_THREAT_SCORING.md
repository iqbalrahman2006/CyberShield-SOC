# CyberShield: Threat Scoring & Prioritization

**Document**: `docs/18_THREAT_SCORING.md`  
**Status**: [DESIGN DECISION] Finalized  

---

## 1. Threat Score Formulation

[DESIGN DECISION]  
CyberShield maps the aggregated calibrated probability $\mathcal{P}^*(x) \in [0, 1]$ directly into an intuitive, normalized Threat Score $TS(x) \in [0, 100]$:
$$TS(x) = 100 \cdot \mathcal{P}^*(x)$$

---

## 2. Severity Tier Classification Matrix

[DESIGN DECISION]  
Thresholds are experimentally calibrated on validation partitions to optimize the trade-off between false alarm volume and high-threat recall:

| Threat Score ($TS$) | Severity Tier | Operational Meaning & Action Recommendation |
| :--- | :--- | :--- |
| **$0 \le TS < 25$** | `LOW` | Benign background traffic. No automated action; logged for baseline metrics. |
| **$25 \le TS < 55$**| `MEDIUM` | Suspicious activity or low-confidence anomaly. Queued for standard routine review. |
| **$55 \le TS < 85$**| `HIGH` | High-confidence malicious indicator. Prompts Tier-1 analyst triage with SHAP context. |
| **$85 \le TS \le 100$**| `CRITICAL` | Severe active threat (e.g., active DDoS flood, ransomware injection). Immediate incident escalation. |
