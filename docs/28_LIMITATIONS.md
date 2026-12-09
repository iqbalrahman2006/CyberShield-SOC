# CyberShield: Scientific & Operational Limitations

**Document**: `docs/28_LIMITATIONS.md`  
**Status**: [DESIGN DECISION] Finalized  

---

## 1. Documented Constraints & Limitations

[IMPORTANT]  
In adherence to scientific honesty, the following constraints are explicitly acknowledged:
1. **Offline Tabular Telemetry Bound**: CyberShield operates on structured pre-extracted feature vectors (e.g., NetFlow, URL strings, Volatility dumps). It does not perform live streaming packet reassembly or kernel-level packet hooking.
2. **Concept Drift Vulnerability**: Zero-day attacks exhibiting completely novel feature vectors outside the training support may initially be flagged only as out-of-distribution (OOD) or low-confidence anomalies until model weights are updated.
3. **Adversarial Perturbation Sensitivity**: While tree ensembles are robust to moderate random noise, carefully crafted gradient-free adversarial tabular perturbations could alter boundary decisions.
4. **Pre-Discretized Feature Artifacts**: The UCI Phishing dataset uses ternary `{-1, 0, 1}` encodings, limiting the granularity of raw continuous URL length analysis for that specific secondary specialist.
