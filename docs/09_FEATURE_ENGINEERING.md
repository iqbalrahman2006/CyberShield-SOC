# CyberShield: Feature Engineering & Domain Selection

**Document**: `docs/09_FEATURE_ENGINEERING.md`  
**Status**: [DESIGN DECISION] Finalized  

---

## 1. Domain-Specific Feature Engineering Specifications

[DESIGN DECISION]  
Feature engineering in CyberShield is designed to maximize physical interpretability while minimizing computational latency for real-time inference on client hardware.

### 1. Enterprise Network Flow Silo
- **High-Leverage Ratios**:
  - `byte_ratio = (Total Length of Fwd Packets + 1) / (Total Length of Bwd Packets + 1)`
  - `packet_ratio = (Total Fwd Packets + 1) / (Total Backward Packets + 1)`
  - `mean_packet_size = (Total Length of Fwd Packets + Total Length of Bwd Packets) / (Total Fwd Packets + Total Backward Packets)`
- **Flag Densities**:
  - `syn_ack_ratio = (SYN Flag Count + 1) / (ACK Flag Count + 1)` (critical for SYN flood and port scanning detection).
- **Collinearity Pruning**: Eliminate features with Pearson correlation $|r| > 0.98$ (e.g., redundant forward header byte sums) using a variance threshold selector.

### 2. IoT Security Telemetry Silo
- **Packet Rate Dynamics**:
  - `traffic_intensity = drate / (srate + 1e-5)`
  - `packet_spread = max - min`
- **Connection Concentration**:
  - `connection_ratio = N_IN_Conn_P_SrcIP / (N_IN_Conn_P_DstIP + 1)` (distinguishes horizontal network scanning from distributed DDoS flooding).

### 3. Web & Phishing URL Silo
- **Entropy & Complexity Indices**:
  - `shannon_entropy(URL)`: Quantifies algorithmically generated domains (DGA) and randomized obfuscation strings.
  - `digit_to_char_ratio = digit_count / (url_length + 1)`
  - `tld_depth = count_subdomains(URL)`
- **Suspicious Substring Markers**:
  - Binary markers for keywords: `login`, `verify`, `secure`, `account`, `banking`, `update`.

### 4. Endpoint Memory Forensics Silo
- **Kernel Anomaly Indicators**:
  - `injected_ratio = malfind.ninjections / (pslist.nproc + 1)`
  - `hidden_dll_rate = ldrmodules.not_in_load / (dlllist.ndlls + 1)`
  - `handle_process_density = handles.nhandles / (pslist.nproc + 1)`
