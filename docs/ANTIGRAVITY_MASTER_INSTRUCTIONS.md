# CyberShield: Antigravity Master Execution Instructions

**Document**: `docs/ANTIGRAVITY_MASTER_INSTRUCTIONS.md`  
**Target Execution Agent**: Google Antigravity / Implementation Engine  
**Authority Level**: MANDATORY SPECIFICATION (Source of Truth)  

---

## 1. Core Implementation Principles for Antigravity

Antigravity MUST follow these mandatory instructions without exception:

1. **Treat Documentation as the Unalterable Source of Truth**:
   - The specifications in `docs/` govern all dataset selections, mathematical formulas, schemas, and routing logic.
   - Do NOT silently alter dataset roles, label mappings, or aggregation formulas.
2. **Strict Zero-Fabrication Policy**:
   - Never invent dataset statistics, benchmark metrics, or training speeds.
   - Any metric not yet computed must be marked `[RESULT PENDING]` or computed dynamically via code.
3. **Strict Leak-Free Machine Learning**:
   - Always perform train/test splits BEFORE fitting any preprocessor (imputers, scalers, encoders).
   - Never fit scaling or imputation on the global dataset.
   - Unconditionally drop identifiers (IPs, MAC addresses, timestamps) to prevent memorization.
4. **Enforce Input Routing Boundaries**:
   - Never aggregate predictions across incompatible modalities (e.g. do not vote URL models against NetFlow models on the same raw input).
   - Route inputs through `src/routing/router.py`.
5. **Phase-by-Phase Execution with Test Verification**:
   - Implement sequentially following `docs/30_IMPLEMENTATION_PLAN.md`.
   - Run `pytest tests/` after each phase to guarantee zero regressions.
6. **Externalized Configuration**:
   - Keep all hyperparameters, paths, and seeds inside `configs/*.yaml`.
