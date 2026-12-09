# CyberShield: Input Routing Engine Specification

**Document**: `docs/14_ROUTING_ENGINE.md`  
**Status**: [DESIGN DECISION] Finalized  

---

## 1. Domain Routing Logic & Committee Assignment

[IMPORTANT]  
CyberShield prohibits unrouted global majority voting across heterogeneous telemetry. Incoming telemetry vectors are inspected, validated against schema signatures, and dispatched strictly to their appropriate Domain Specialist Committee.

```mermaid
graph TD
    IN[Incoming Telemetry Dictionary / JSON] --> INSP[Schema Inspector & Modality Classifier]
    
    INSP -->|Matches NetFlow Schema: Duration, Packets, Flags| ROUTE_NET[Route: ENTERPRISE_NETFLOW]
    INSP -->|Matches IoT Schema: seq, drate, N_IN_Conn| ROUTE_IOT[Route: IOT_SECURITY]
    INSP -->|Matches URL Schema: url_length, entropy, domain| ROUTE_WEB[Route: WEB_PHISHING]
    INSP -->|Matches Memory Schema: pslist, malfind, ldrmodules| ROUTE_MEM[Route: ENDPOINT_MEMORY]
    INSP -->|Schema Mismatch / Unknown Keys| REJECT[Raise IncompatibleSchemaError & Log]

    ROUTE_NET --> COMM_NET[NetFlow Committee: CIC-IDS2017 + UNSW-NB15 + NSL-KDD]
    ROUTE_IOT --> COMM_IOT[IoT Committee: BoT-IoT + TON_IoT]
    ROUTE_WEB --> COMM_WEB[Web Committee: ISCX-URL + UCI Phishing]
    ROUTE_MEM --> COMM_MEM[Endpoint Memory Committee: CIC-MalMem-2022]
```

---

## 2. Schema Signatures & Dispatch Rules

| Target Domain | Mandatory Identifying Key Subset | Dispatched Committee Specialists |
| :--- | :--- | :--- |
| **`ENTERPRISE_NETFLOW`** | `Flow Duration`, `Total Fwd Packets`, `Flow Packets/s`, `SYN Flag Count` | `spec_net_cic17`, `spec_net_unsw15`, `spec_net_nslkdd` |
| **`IOT_SECURITY`** | `seq`, `stddev`, `drate`, `srate`, `N_IN_Conn_P_SrcIP` | `spec_iot_bot`, `spec_iot_ton` |
| **`WEB_PHISHING`** | `url_length`, `entropy`, `domain_token_count`, `has_ip_address` | `spec_web_url`, `spec_web_phish` |
| **`ENDPOINT_MEMORY`** | `pslist.nproc`, `malfind.ninjections`, `ldrmodules.not_in_load` | `spec_mem_mal` |
