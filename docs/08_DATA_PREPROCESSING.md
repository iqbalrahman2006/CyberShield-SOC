# CyberShield: Data Preprocessing Pipeline & Leakage Prevention

**Document**: `docs/08_DATA_PREPROCESSING.md`  
**Status**: [DESIGN DECISION] Finalized  

---

## 1. Strict Leakage-Free Preprocessing Pipeline Protocol

[IMPORTANT]  
In accordance with established ML best practices, CyberShield mandates a strict pipeline order to eliminate data leakage:

```
RAW DATA
  ↓
1. DATA VALIDATION (Schema assertion, column types, missingness check)
  ↓
2. STRATIFIED TRAIN / VALIDATION / TEST SPLIT (e.g. 70% Train, 15% Val, 15% Test)
  ↓
3. FIT TRAIN PREPROCESSOR (Imputers, RobustScalers, CategoricalEncoders fitted strictly on Train partition)
  ↓
4. TRANSFORM TRAIN (Apply fitted transformations to Train partition)
  ↓
5. TRANSFORM VALIDATION (Apply strictly fitted transformations to Validation partition)
  ↓
6. TRANSFORM TEST (Apply strictly fitted transformations to Held-Out Test partition)
```

**CRITICAL RULE**: Preprocessing transformations (scaling parameters $\mu, \sigma$, medians, imputation statistics, categorical maps) must **NEVER** be fitted on the entire dataset prior to splitting.

---

## 2. Leakage Source Audit & Elimination Matrix

| Leakage Threat | Mechanism in Cybersecurity Data | CyberShield Mandatory Mitigation |
| :--- | :--- | :--- |
| **Identifier Leakage** | Source/Destination IP addresses (`src_ip`, `dst_ip`) memorize network topologies instead of generalized attack behavior. | **Unconditionally drop** all IP addresses and hardware MAC addresses before model training. |
| **Temporal Leakage** | Wall-clock timestamps (`Timestamp`, `StartTime`) correlate with fixed attacker execution schedules in research testbeds. | **Unconditionally drop** absolute timestamps; retain only relative duration/inter-arrival metrics. |
| **Infinite / NaN Values** | Zero-duration network flows produce division-by-zero (`Inf`) in throughput calculations (`Flow Bytes/s`). | Replace `+Inf` with maximum finite column value, `-Inf` with minimum, and impute residual `NaN` with column median fitted on training set. |
| **Duplicate Contamination**| Identical flow records spanning train and test sets create artificial inflated test accuracy. | De-duplicate records across the partition boundaries during dataset loading. |
| **Oversampling Leakage** | Applying SMOTE or random oversampling before cross-validation duplicates synthetic instances into validation folds. | Apply resampling **strictly inside** training loops/folds after splitting. |

---

## 3. Scaling & Categorical Encoding Strategies

### Scaling Selection:
- **Numerical Features (Continuous Flow & Memory Statistics)**: Use `RobustScaler` (scaling by median and interquartile range $\text{IQR} = Q_3 - Q_1$) to prevent heavy-tailed network burst outliers from collapsing gradient updates.
- **Heuristic / Discrete Features**: Retain as integer-encoded features without zero-mean scaling where discrete levels denote physical heuristic states.

### Categorical Encoding Selection:
- **Low-Cardinality Nominal Features** (e.g., protocol types `tcp`, `udp`, `icmp`; connection states `FIN`, `SYN`): Apply `OneHotEncoder(handle_unknown='ignore', sparse_output=False)` fitted on training data.
- **High-Cardinality Nominal Features** (e.g., specific destination services): Apply frequency encoding or top-$K$ one-hot encoding with an `other` bucket.
