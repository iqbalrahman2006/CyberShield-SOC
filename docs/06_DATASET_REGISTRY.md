# CyberShield: Authoritative Dataset Registry

**Document**: `docs/06_DATASET_REGISTRY.md`  
**Status**: [VERIFIED FACT] Finalized  

---

## 1. Authoritative Dataset Catalog

```
=========================================================================================================
DATASET REGISTRY (FINAL 8 APPROVED DATASETS)
=========================================================================================================
```

### Dataset 01: CIC-IDS2017
- **Dataset ID**: `DS-01`
- **Official Name**: Canadian Institute for Cybersecurity Intrusion Detection System 2017 (CIC-IDS2017)
- **Domain**: Enterprise Network Flow Security
- **Publisher**: Canadian Institute for Cybersecurity (CIC), University of New Brunswick (UNB)
- **Official URL**: `https://www.unb.ca/cic/datasets/ids-2017.html`
- **Academic DOI / Citation**: Sharafaldin et al. (ICISSP 2018), DOI: `10.5220/0006639801080116`
- **License**: Open for academic/non-commercial research with attribution.
- **Assigned Role**: **PRIMARY TRAINING & EVALUATION (Network Flow Domain)**
- **Raw Volume / Instances**: ~2,830,743 flow records across 8 PCAP-derived CSV files (~850 MB).
- **Feature Space**: 78 numerical NetFlow statistics extracted via CICFlowMeter (timing, packet lengths, inter-arrival times, TCP flag counts, sub-flow statistics).
- **Target Classes**: Binary (`BENIGN` vs. `ATTACK`) + 15 Multiclass attack types (DoS Hulk, PortScan, DDoS, GoldenEye, FTP-Patator, SSH-Patator, Slowloris, Slowhttptest, Bot, Web Brute-Force, XSS, SQLi, Infiltration, Heartbleed).

---

### Dataset 02: UNSW-NB15
- **Dataset ID**: `DS-02`
- **Official Name**: UNSW-NB15 Dataset
- **Domain**: Enterprise Network Flow Security
- **Publisher**: Australian Centre for Cyber Security (ACCS), UNSW Canberra at ADFA
- **Official URL**: `https://research.unsw.edu.au/projects/unsw-nb15-dataset`
- **Academic DOI / Citation**: Moustafa & Slay (MilCIS 2015), DOI: `10.1109/MilCIS.2015.7348942`
- **License**: Free academic use with citation.
- **Assigned Role**: **SECONDARY TRAINING & CROSS-DATASET GENERALIZATION**
- **Raw Volume / Instances**: 2,540,044 master records; standard partitioned set contains 175,341 training rows and 82,332 testing rows (257,673 total).
- **Feature Space**: 42 input features (39 numerical flow/transaction attributes, 3 categorical: `proto`, `service`, `state`).
- **Target Classes**: Binary (`0`: Normal, `1`: Attack) + 10 Multiclass categories (`Normal`, `Fuzzers`, `Analysis`, `Backdoors`, `DoS`, `Exploits`, `Generic`, `Reconnaissance`, `Shellcode`, `Worms`).

---

### Dataset 03: NSL-KDD
- **Dataset ID**: `DS-03`
- **Official Name**: NSL-KDD Dataset (Revised KDD Cup 99)
- **Domain**: Enterprise Network Flow Security (Historical Benchmark)
- **Publisher**: Information Security Centre of Excellence (ISCX), University of New Brunswick
- **Official URL**: `https://www.unb.ca/cic/datasets/nsl.html`
- **Academic DOI / Citation**: Tavallaee et al. (CISDA 2009), DOI: `10.1109/CISDA.2009.5356528`
- **License**: Public Academic Domain.
- **Assigned Role**: **BENCHMARK BASELINE & LEGACY COMPARISON**
- **Raw Volume / Instances**: `KDDTrain+` (125,973 instances), `KDDTest+` (22,544 instances).
- **Feature Space**: 41 input features (38 numerical connection statistics, 3 categorical: `protocol_type`, `service`, `flag`).
- **Target Classes**: Binary (`normal` vs. `anomaly`) + 4 Major Attack Families (`DoS`, `Probe`, `R2L`, `U2R`).

---

### Dataset 04: BoT-IoT
- **Dataset ID**: `DS-04`
- **Official Name**: The BoT-IoT Dataset
- **Domain**: IoT Network & Smart Home Security
- **Publisher**: Cyber Range Lab, UNSW Canberra
- **Official URL**: `https://research.unsw.edu.au/projects/bot-iot-dataset`
- **Academic DOI / Citation**: Koroniotis et al. (FGCS 2019), DOI: `10.1016/j.future.2019.05.041`
- **License**: Free academic use with citation.
- **Assigned Role**: **SPECIALIST DOMAIN TRAINING (IoT Security Domain)**
- **Raw Volume / Instances**: Official 5% extracted sample: 3,668,522 records (~1.07 GB CSV).
- **Feature Space**: 47 network flow features in full export; 10-best author-selected numerical features for fast edge IoT inference (`seq`, `stddev`, `N_IN_Conn_P_SrcIP`, `min`, `state_number`, `mean`, `drate`, `srate`, `max`, `N_IN_Conn_P_DstIP`).
- **Target Classes**: Binary (`0`: Normal, `1`: Attack) + Categories (`DDoS`, `DoS`, `Reconnaissance`, `Theft`).

---

### Dataset 05: TON_IoT (Network Telemetry)
- **Dataset ID**: `DS-05`
- **Official Name**: ToN_IoT Network Telemetry Dataset
- **Domain**: Industrial IoT & Edge Telemetry Security
- **Publisher**: Cyber Range Lab, UNSW Canberra
- **Official URL**: `https://research.unsw.edu.au/projects/toniot-datasets`
- **Academic DOI / Citation**: Alsaedi et al. (IEEE Access 2020), DOI: `10.1109/ACCESS.2020.3022862`
- **License**: Open for academic research with citation.
- **Assigned Role**: **ROBUSTNESS & CROSS-IOT DOMAIN SHIFT TESTING**
- **Raw Volume / Instances**: Master network log contains ~22M records; processed Train/Test network subset contains 461,043 instances (~120 MB).
- **Feature Space**: 44 Zeek connection log attributes (`duration`, `src_bytes`, `dst_bytes`, `conn_state`, `missed_bytes`, `history`, `dns_query`, `http_response_code`).
- **Target Classes**: Binary (`0`: Normal, `1`: Attack) + 9 Attack Types (`backdoor`, `ddos`, `dos`, `injection`, `mitm`, `password`, `ransomware`, `scanning`, `xss`).

---

### Dataset 06: ISCX-URL-2016
- **Dataset ID**: `DS-06`
- **Official Name**: ISCX-URL-2016 Malicious URL Dataset
- **Domain**: Web & Phishing Security
- **Publisher**: Canadian Institute for Cybersecurity (CIC), University of New Brunswick
- **Official URL**: `https://www.unb.ca/cic/datasets/url-2016.html`
- **Academic DOI / Citation**: Mamun et al. (NSS 2016), DOI: `10.1007/978-3-319-46298-1_30`
- **License**: Open for academic research with attribution.
- **Assigned Role**: **SPECIALIST DOMAIN TRAINING (Web & URL Domain)**
- **Raw Volume / Instances**: 165,366 verified web URLs (~35 MB).
- **Feature Space**: 79 continuous numerical lexical, entropy, and structural token features.
- **Target Classes**: 5 Multi-class categories (`Benign`, `Defacement`, `Phishing`, `Malware`, `Spam`).

---

### Dataset 07: UCI Phishing Websites
- **Dataset ID**: `DS-07`
- **Official Name**: Phishing Websites Data Set (UCI ML Repository)
- **Domain**: Web & Phishing Security
- **Publisher**: University of Huddersfield & UCI Machine Learning Repository
- **Official URL**: `https://archive.ics.uci.edu/dataset/327/phishing+websites`
- **Academic DOI / Citation**: Mohammad et al. (NCAA 2015), DOI: `10.1007/s00521-014-1698-3`
- **License**: Creative Commons Attribution 4.0 International (CC BY 4.0).
- **Assigned Role**: **SECONDARY TRAINING & COMPLEMENTARY WEB HEURISTICS**
- **Raw Volume / Instances**: 11,055 instances (~1.5 MB).
- **Feature Space**: 30 discrete web security heuristic features encoded as `{-1, 0, 1}` (SSL state, anchor URLs, SFH, domain age, popup windows, etc.).
- **Target Classes**: Binary (`-1`: Phishing, `1`: Legitimate).

---

### Dataset 08: CIC-MalMem-2022
- **Dataset ID**: `DS-08`
- **Official Name**: CIC-MalMem-2022 (Obfuscated Memory Malware Dataset)
- **Domain**: Endpoint Memory Forensic Malware Detection
- **Publisher**: Canadian Institute for Cybersecurity (CIC), University of New Brunswick
- **Official URL**: `https://www.unb.ca/cic/datasets/malmem-2022.html`
- **Academic DOI / Citation**: Carrier et al. (ICISSP 2022), DOI: `10.5220/0010837500003120`
- **License**: Open for academic research with attribution.
- **Assigned Role**: **SPECIALIST DOMAIN TRAINING (Endpoint Memory Malware Domain)**
- **Raw Volume / Instances**: 58,596 memory dump feature vectors (~25 MB).
- **Feature Space**: 56 continuous Volatility 3 RAM memory forensic features (process tree metrics, DLL injection counts, handle table counts, callback anomalies).
- **Target Classes**: Binary (`Benign` vs. `Malware`) + 3 Malware Families (`Spyware`, `Ransomware`, `Trojan Horse`).
