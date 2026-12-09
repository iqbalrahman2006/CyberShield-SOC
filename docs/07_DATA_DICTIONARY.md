# CyberShield: Comprehensive Data Dictionary

**Document**: `docs/07_DATA_DICTIONARY.md`  
**Status**: [VERIFIED FACT] Finalized  

---

## 1. Feature Specifications Across 4 Threat Domains

### Domain 1: Enterprise Network Flow (CIC-IDS2017, UNSW-NB15, NSL-KDD)

#### Representative Schema: CIC-IDS2017 (78 Features)
| Feature Name | Data Type | Physical Meaning / Description | Leakage / Scrub Action |
| :--- | :--- | :--- | :--- |
| `Destination Port` | `int64` | Target transport layer port number | Retained (service indicator) |
| `Flow Duration` | `int64` | Total duration of flow in microseconds | Scaled (RobustScaler) |
| `Total Fwd Packets` | `float64`| Number of forward direction packets | Scaled |
| `Total Backward Packets`| `float64`| Number of backward direction packets | Scaled |
| `Total Length of Fwd Packets`| `float64`| Total payload bytes forward | Scaled |
| `Flow Bytes/s` | `float64`| Flow throughput (bytes per second) | Cleaned (handle `Inf`/`NaN`), Scaled |
| `Flow Packets/s`| `float64`| Packet rate (packets per second) | Cleaned, Scaled |
| `Flow IAT Mean` | `float64`| Mean inter-arrival time between packets | Scaled |
| `Fwd IAT Total` | `float64`| Total forward inter-arrival time | Scaled |
| `SYN Flag Count` | `int64` | Count of TCP packets with SYN flag set | Retained as numerical flag |
| `Source IP` | `string` | Source IPv4 address | **DROPPED (Identifier Leakage)** |
| `Destination IP`| `string` | Destination IPv4 address | **DROPPED (Identifier Leakage)** |
| `Timestamp` | `string` | Capture wall-clock timestamp | **DROPPED (Temporal Leakage)** |

#### Representative Schema: UNSW-NB15 (42 Features)
| Feature Name | Data Type | Physical Meaning | Processing Action |
| :--- | :--- | :--- | :--- |
| `dur` | `float64` | Record total duration | Robust scaled |
| `proto` | `string` | Transaction protocol (e.g., `tcp`, `udp`, `arp`)| Target/One-Hot Encoded |
| `service` | `string` | Destination service (e.g., `http`, `dns`, `-`)| Target/One-Hot Encoded |
| `state` | `string` | TCP connection state (e.g., `FIN`, `CON`, `INT`)| One-Hot Encoded |
| `spkts`, `dpkts` | `int64` | Source/Destination packet counts | Scaled |
| `sbytes`, `dbytes`| `int64` | Source/Destination payload bytes | Scaled |
| `rate` | `float64` | Packets transmitted per second | Scaled |
| `sttl`, `dttl` | `float64` | Source/Destination time-to-live | Retained / Scaled |

---

### Domain 2: IoT Security Telemetry (BoT-IoT & TON_IoT)

#### Representative Schema: BoT-IoT (10-Best Selected Features)
| Feature Name | Data Type | Physical Meaning | Processing Action |
| :--- | :--- | :--- | :--- |
| `seq` | `int64` | Packet sequence counter | Scaled |
| `stddev` | `float64` | Standard deviation of packet inter-arrival time| Scaled |
| `N_IN_Conn_P_SrcIP` | `int64` | Number of inbound connections per source IP | Scaled |
| `min` | `float64` | Minimum packet duration in flow | Scaled |
| `state_number` | `int64` | Numerical representation of transaction state | Categorical / Ordinal |
| `mean` | `float64` | Mean flow duration | Scaled |
| `drate` | `float64` | Destination packet transmission rate | Scaled |
| `srate` | `float64` | Source packet transmission rate | Scaled |
| `max` | `float64` | Maximum packet duration | Scaled |
| `N_IN_Conn_P_DstIP` | `int64` | Number of inbound connections per target IP | Scaled |

---

### Domain 3: Web & Phishing Security (ISCX-URL-2016 & UCI Phishing)

#### Representative Schema: ISCX-URL-2016 (79 Lexical Features)
| Feature Name | Data Type | Physical Meaning | Processing Action |
| :--- | :--- | :--- | :--- |
| `url_length` | `int64` | Total character length of URL string | Scaled |
| `domain_length` | `int64` | Character length of registered domain name | Scaled |
| `entropy` | `float64` | Shannon entropy of URL character distribution | Scaled |
| `digit_count` | `int64` | Number of numerical digits in URL | Scaled |
| `special_char_count`| `int64` | Count of delimiter characters (`?`, `=`, `&`, `%`)| Scaled |
| `token_count_path` | `int64` | Number of sub-directories in URL path | Scaled |
| `has_ip_address` | `int64` | Boolean flag (1 if domain is raw IP address) | Binary flag |

#### Representative Schema: UCI Phishing Websites (30 Features)
| Feature Name | Data Type | Physical Meaning | Encoding |
| :--- | :--- | :--- | :--- |
| `having_IP_Address` | `int64` | Domain uses raw IP rather than DNS name | `{-1: Phishing, 1: Legit}` |
| `URL_Length` | `int64` | Long URL obfuscation threshold | `{-1, 0, 1}` |
| `Shortining_Service`| `int64` | TinyURL / bit.ly redirect service used | `{-1, 1}` |
| `having_At_Symbol` | `int64` | `@` symbol used to truncate host name | `{-1, 1}` |
| `SSLfinal_State` | `int64` | Valid HTTPS certificate & trusted issuer | `{-1, 0, 1}` |
| `URL_of_Anchor` | `int64` | Percentage of anchors pointing to external domains| `{-1, 0, 1}` |

---

### Domain 4: Endpoint Memory Forensics (CIC-MalMem-2022)

#### Representative Schema: CIC-MalMem-2022 (56 Features)
| Feature Name | Data Type | Physical Meaning (Volatility 3 Plugin) | Processing Action |
| :--- | :--- | :--- | :--- |
| `pslist.nproc` | `int64` | Total active process count in memory dump | Scaled |
| `pslist.nppid` | `int64` | Parent process ID count | Scaled |
| `pslist.avg_threads`| `float64` | Average threads per running process | Scaled |
| `dlllist.ndlls` | `int64` | Total dynamic-link libraries loaded | Scaled |
| `handles.nhandles` | `int64` | Total open kernel handles in memory | Scaled |
| `ldrmodules.not_in_load`| `int64` | Unlinked / hidden DLL modules in PEB | Scaled (Strong malware flag) |
| `malfind.ninjections` | `int64` | Injected code segments detected in memory pages| Scaled (Critical malware indicator)|
| `callbacks.ncallbacks`| `int64` | Registered kernel callback functions count | Scaled |
