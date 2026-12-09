# 🧠 Cybersecurity & Machine Learning: The Computer Science Student's Encyclopedia

> **Target Audience**: Computer Science & Cybersecurity students, software engineers, and security analysts.  
> **Document Goal**: A comprehensive, mathematically rigorous, yet accessible dictionary and conceptual breakdown of every critical concept, threat, machine learning algorithm, and data engineering protocol used in the CyberShield platform.

---

## 📑 Table of Contents
1. [What is Telemetry in Cybersecurity?](#1-what-is-telemetry-in-cybersecurity)
2. [Data Representation & The Power of JSON](#2-data-representation--the-power-of-json)
3. [Cyber Threats & Attack Typology Explained](#3-cyber-threats--attack-typology-explained)
4. [The Specialist Machine Learning Zoo](#4-the-specialist-machine-learning-zoo)
5. [Core Mathematical & Algorithmic Formulations](#5-core-mathematical--algorithmic-formulations)
6. [Enterprise Security Protocols, SIEMs & Compliance Standards](#6-enterprise-security-protocols-siems--compliance-standards)
7. [Unsupervised Clustering & Zero-Day Discovery (K-Means, PCA, Silhouette, Centroids)](#7-unsupervised-clustering--zero-day-discovery-k-means-pca-silhouette-centroids)
8. [Hidden Markov Models (HMM) & The Viterbi Algorithm in Sequential Cyber Triage](#8-hidden-markov-models-hmm--the-viterbi-algorithm-in-sequential-cyber-triage)

---

## 1. What is Telemetry in Cybersecurity?

### Definition
In computer science, **telemetry** (from Greek *tele* = "far off", and *metron* = "measure") refers to the automated collection, measurement, and transmission of operational data from remote systems to a centralized monitoring station.

In cybersecurity, telemetry is the **digital vital signs** of your infrastructure. Just as a doctor measures pulse, blood pressure, and oxygen levels rather than cutting a patient open every minute, security systems measure packet counts, flag ratios, and memory structures rather than inspecting every single private message.

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                              THE 4 TELEMETRY DOMAINS                                   │
├──────────────────────┬──────────────────────┬───────────────────┬──────────────────────┤
│ 1. Enterprise        │ 2. IoT Security      │ 3. Web & Phishing │ 4. Endpoint Memory   │
│    NetFlow           │    Telemetry         │    Telemetry      │    Forensics         │
├──────────────────────┼──────────────────────┼───────────────────┼──────────────────────┤
│ Measures connection  │ Measures low-power   │ Measures lexical  │ Measures volatile    │
│ flow durations,      │ device transaction   │ structure, token  │ operating system RAM │
│ packet rates, bytes, │ rates, sequence      │ counts, and       │ (process listings,   │
│ and TCP flags.       │ counters, and states.│ entropy of URLs.  │ injected shellcode). │
│ (CIC-IDS17, UNSW-15) │ (BoT-IoT, TON_IoT)   │ (ISCX-URL, UCI)   │ (CIC-MalMem-2022)    │
└──────────────────────┴──────────────────────┴───────────────────┴──────────────────────┘
```

### Why NetFlow Instead of Raw Packet Payloads (PCAP)?
1. **Privacy & Legal Compliance (GDPR / HIPAA):** NetFlow only records *who talked to whom, when, and for how long*. It does not inspect the contents of private emails, passwords, or encrypted HTTPS bodies.
2. **Wire Speed & Storage Scalability:** A 10Gbps corporate internet pipe generates **over 100 Terabytes of raw packet data per day**. Storing full PCAPs is economically impossible for most enterprises. Summarizing traffic into NetFlow vectors reduces data volume by **over 99.5%** while retaining the mathematical signatures of attacks.

---

## 2. Data Representation & The Power of JSON

### What is JSON?
**JSON (JavaScript Object Notation)** is a lightweight, human-readable, machine-parsable format for representing structured data using **key-value pairs** and arrays.

```json
{
  "Flow Duration": 120,
  "Flow Packets/s": 3850.0,
  "SYN Flag Count": 450
}
```

### Why JSON is the Universal Lingua Franca in Security Engineering:
1. **Language Agnostic:** A network sensor written in C++ (Zeek) can output JSON; a Python microservice (CyberShield) can ingest it; a Go backend can route it; and a JavaScript frontend (Streamlit / React) can visualize it.
2. **Schema Flexibility:** Telemetry from an IoT sensor has completely different fields (`srate`, `seq`) than telemetry from computer memory (`malfind`, `ldrmodules`). JSON allows systems to send diverse records over the same network bus.
3. **Machine Parsability:** Parsing JSON takes less than **0.05 milliseconds** in Python using optimized C-libraries (`orjson` / `json`).

### How Changing JSON Numbers Simulates Attacks
In CyberShield, the JSON vector represents a **snapshot of a single connection**. When you change values in the JSON box, you are directly manipulating physical network realities:
- Changing `"SYN Flag Count"` from `1` to `850` simulates an attacker launching a botnet to overwhelm a web server.
- Changing `"Flow Packets/s"` from `0.4` to `7000.0` simulates bypassing human interaction speed and firing packets at maximum network interface card (NIC) wire velocity.
- Changing `"malfind.ninjections"` from `0` to `12` simulates an attacker injecting shellcode into Windows system memory.

---

## 3. Cyber Threats & Attack Typology Explained

Every Computer Science major should understand these 5 core threat categories:

### 1. Denial of Service (DoS & DDoS)
- **Concept:** An attack designed to make a computer, website, or network service completely unavailable to legitimate users by overwhelming it with fake traffic.
- **The TCP 3-Way Handshake Vulnerability:**
  - In normal internet communication (TCP), connection establishment requires 3 steps:
    1. **SYN (Synchronize):** Client says: *"Hey, can we talk?"*
    2. **SYN-ACK (Synchronize-Acknowledge):** Server says: *"Yes! I have reserved a spot in memory for you. Awaiting your reply."*
    3. **ACK (Acknowledge):** Client says: *"Thanks! Let's begin."*
  - **The SYN Flood Attack:** An attacker sends **thousands of SYN requests** per second using fake (spoofed) return IP addresses. The server sets aside memory for each handshake and waits. Because the return addresses are fake, the final ACK never arrives. The server's connection memory (the "backlog queue") fills up completely, and **legitimate customers are locked out**.

### 2. Reconnaissance & Port Scanning
- **Concept:** Before a burglar breaks into a house, they walk around the perimeter checking which windows and doors are unlocked. A port scan is digital perimeter reconnaissance.
- **How It Works:** A computer has 65,535 virtual communication channels called **ports** (e.g., Port 80 = Web, Port 443 = Encrypted Web, Port 22 = SSH Terminal, Port 3389 = Windows Remote Desktop). An attacker sends packets to ports one by one to see which ones respond with an open door.
- **MITRE ATT&CK Tag:** `T1046: Network Service Discovery`.

### 3. Botnets & Command-and-Control (C2)
- **Concept:** A network of compromised private computers or smart devices (IoT cameras, routers, smart TVs) infected with malware and controlled remotely by an attacker (the "botmaster").
- **The Mirai Botnet Example:** In 2016, the Mirai botnet scanned the entire internet for smart cameras and routers using factory default usernames and passwords (`admin/admin`, `root/12345`). Within hours, it enslaved over 300,000 devices and launched a massive 1 Terabit/sec DDoS attack that took down Twitter, Netflix, and Spotify across the US East Coast.
- **MITRE ATT&CK Tag:** `T1071: Application Layer Protocol (C2)`.

### 4. Spear-Phishing & Credential Harvesting
- **Concept:** An attack where an adversary crafts fraudulent websites or messages that convincingly mimic legitimate services (like Microsoft 365, Google Workspace, or your bank) to trick victims into revealing passwords or sensitive data.
- **Lexical URL Features:**
  - Legitimate link: `https://www.bankofamerica.com/login`
  - Phishing link: `http://www.bank0famerica-security-check.com.account-update.ru/login?token=9382109`
  - Notice the **Shannon Entropy** (randomness of characters), high length, strange subdomains, and token counts. CyberShield's Web specialists analyze these text metrics to detect phishing before a user enters their credentials.
- **MITRE ATT&CK Tag:** `T1566: Phishing`.

### 5. Fileless Malware & In-Memory Code Injection
- **Concept:** Traditional viruses write an executable file (`.exe`) to the computer's hard drive. Modern advanced persistent threats (APTs) avoid writing files to the disk entirely because antivirus software scans files on write. Instead, they inject malicious shellcode **directly into volatile computer memory (RAM)** inside a legitimate Windows process (such as `lsass.exe` or `svchost.exe`).
- **Forensic Indicators:**
  - `malfind.ninjections`: Detected memory pages flagged as both **Writable** and **Executable** (`PAGE_EXECUTE_READWRITE`).
  - `ldrmodules.not_in_load`: DLL libraries that deliberately unlinked themselves from the operating system's Process Environment Block (PEB) double-linked lists to hide from task manager tools.
- **MITRE ATT&CK Tag:** `T1003.001: OS Credential Dumping (LSASS Memory)`.

---

## 4. The Specialist Machine Learning Zoo

CyberShield does not rely on a single algorithm. It deploys a curated roster of **8 specialist architectures**, each selected for the exact mathematical distribution of its target dataset:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                               THE SPECIALIST MODEL ROSTER                              │
├──────────────────────┬────────────────────┬────────────────────┬───────────────────────┤
│ Specialist Model ID  │ Target Dataset     │ Underlying Model   │ Primary Strengths     │
├──────────────────────┼────────────────────┼────────────────────┼───────────────────────┤
│ `spec_net_cic17`     │ CIC-IDS2017        │ Random Forest      │ High-capacity bagging;│
│                      │ (Enterprise Net)   │ (120 Trees)        │ handles skewed bursts.│
├──────────────────────┼────────────────────┼────────────────────┼───────────────────────┤
│ `spec_net_unsw15`    │ UNSW-NB15          │ LightGBM           │ Fast leaf-wise trees; │
│                      │ (Enterprise Net)   │ (150 Leaves)       │ handles mixed data.   │
├──────────────────────┼────────────────────┼────────────────────┼───────────────────────┤
│ `spec_net_nslkdd`    │ NSL-KDD            │ Logistic           │ Fast linear baseline; │
│                      │ (Enterprise Net)   │ Regression (L2)    │ robust benchmark.     │
├──────────────────────┼────────────────────┼────────────────────┼───────────────────────┤
│ `spec_iot_bot`       │ BoT-IoT            │ Extra Trees        │ Randomized thresholds;│
│                      │ (IoT Traffic)      │ (Depth 18)         │ high noise tolerance. │
├──────────────────────┼────────────────────┼────────────────────┼───────────────────────┤
│ `spec_iot_ton`       │ TON_IoT            │ XGBoost            │ Second-order gradient;│
│                      │ (IoT Telemetry)    │ (Depth 6)          │ extreme regularization│
├──────────────────────┼────────────────────┼────────────────────┼───────────────────────┤
│ `spec_web_url`       │ ISCX-URL-2016      │ Random Forest      │ Resilient against URL │
│                      │ (Phishing URLs)    │ (100 Trees)        │ lexical token shifts. │
├──────────────────────┼────────────────────┼────────────────────┼───────────────────────┤
│ `spec_web_phish`     │ UCI Phishing       │ LightGBM           │ Handles high-dim      │
│                      │ (Web Attributes)   │ (100 Leaves)       │ discrete categories.  │
├──────────────────────┼────────────────────┼────────────────────┼───────────────────────┤
│ `spec_mem_mal`       │ CIC-MalMem-2022    │ Random Forest      │ Unrivaled precision on│
│                      │ (Memory Dumps)     │ (120 Trees)        │ volatile RAM metrics. │
└──────────────────────┴────────────────────┴────────────────────┴───────────────────────┘
```

### Deep Dive into the Architectures:
1. **Random Forest (Bagging):** Fits dozens of independent decision trees on random subsets of the training data and random subsets of features. The final prediction is the average vote across all trees. Random Forests are exceptionally robust against outlier spikes in packet sizes.
2. **LightGBM & XGBoost (Gradient Boosting):** Unlike Random Forest, where trees are built in parallel, boosting builds trees **sequentially**. Each new tree is trained specifically to correct the mistakes (residuals) made by the previous trees. LightGBM uses leaf-wise splitting and histogram binning, making it capable of scoring a packet in under **0.5 milliseconds**.
3. **ExtraTrees (Extremely Randomized Trees):** While standard decision trees calculate the optimal mathematical split threshold for each feature, ExtraTrees picks thresholds at random and selects the best among those random splits. This drastic randomization dramatically reduces model variance when evaluating noisy, erratic IoT telemetry.

---

## 5. Core Mathematical & Algorithmic Formulations

### 1. Post-Hoc Platt Sigmoid Calibration
- **The Problem:** Modern high-capacity models (XGBoost, Random Forest, Neural Networks) push outputs toward `0.0` or `1.0`. A raw output score of `0.95` often corresponds to an empirical accuracy of only `65%`. In cybersecurity, trusting an uncalibrated score leads to catastrophic false alarms.
- **The Platt Solution:** Fits a logistic regression model over the raw model outputs $f(x)$ on a held-out validation set:
  $$P(y=1 | f(x)) = \frac{1}{1 + \exp(A \cdot f(x) + B)}$$
  Where parameters $A$ and $B$ are optimized via Maximum Likelihood Estimation (MLE).
- **Expected Calibration Error (ECE):** Partitions predictions into $M=10$ confidence bins and calculates the weighted divergence between confidence and empirical true class accuracy:
  $$\text{ECE} = \sum_{m=1}^M \frac{|B_m|}{N} |\text{acc}(B_m) - \text{conf}(B_m)|$$
  All CyberShield specialists maintain **$\text{ECE} < 0.025$** (well below the 0.05 industry SLA).

---

### 2. Dynamic Bayesian Reliability Weighting
Instead of naive equal-weight voting ($1/K$), CyberShield calculates an adaptive trust weight $w_i(x)$ for each specialist $i$ on live vector $x$:

$$w_i(x) = \alpha \cdot \text{Rel}_{\text{hist}}(i) + \beta \cdot \text{Qual}_{\text{input}}(x, i) + \gamma \cdot \text{Conf}_{\text{calib}}(p_i)$$

Where:
- $\alpha = 0.50, \beta = 0.30, \gamma = 0.20$ (Normalized $\sum w_i = 1.0$).
- **Historical Reliability:** $\text{Rel}_{\text{hist}}(i) = F_{1,i} \cdot (1 - \text{ECE}_i)$ (Macro-F1 penalized by calibration error).
- **Input Quality:** $\text{Qual}_{\text{input}}(x, i) = \text{Completeness}(x) \cdot \exp\left(-\frac{1}{2} \frac{D_M(x)^2}{d}\right)$ (Penalizes missing values and out-of-distribution distance).
- **Confidence Certainty:** $\text{Conf}_{\text{calib}}(p_i) = 2 \cdot |p_i - 0.5|$ (Distance from maximum ambiguity).

---

### 3. Mahalanobis Out-of-Distribution Distance ($D_M$)
- **Why Euclidean Distance Fails:** Standard straight-line (Euclidean) distance treats all dimensions independently and ignores correlations between features.
- **The Mahalanobis Solution:** Measures the statistical distance of an incoming vector $x$ from the training cluster centroid $\mu$ while accounting for the covariance matrix $\Sigma$:
  $$D_M(x) = \sqrt{(x - \mu)^T \Sigma^+ (x - \mu)}$$
  Where $\Sigma^+$ is the Moore-Penrose pseudo-inverse covariance matrix with Tikhonov regularization ($\Sigma + 10^{-4}I$). If $D_M > 4.0$, the packet is flagged as **Out-of-Distribution (OOD)**.

---

### 4. Conflict & Disagreement Detection
CyberShield detects inter-model disputes using two complementary information-theoretic metrics:

1. **Weighted Pairwise Probability Variance ($\sigma_w^2$):**
   $$\sigma_w^2 = \sum_{i=1}^K w_i (p_i - P^*)^2$$
   *Threshold:* $\sigma_w^2 > 0.08$
2. **Shannon Entropy Divergence ($D_{\text{Shannon}}$):**
   $$D_{\text{Shannon}} = H(P^*) - \sum_{i=1}^K w_i H(p_i)$$
   $$\text{where } H(p) = -p\log_2(p) - (1-p)\log_2(1-p)$$
   *Threshold:* $D_{\text{Shannon}} > 0.15$

If either threshold is breached, CyberShield flags an **Inter-Model Disagreement**, preventing the committee from averaging away critical disputes.

---

### 5. TreeSHAP (Shapley Additive Explanations)
- **Mathematical Heritage:** Based on Lloyd Shapley's 1953 Nobel Prize-winning cooperative game theory.
- **How It Works:** Considers each feature as a "player" in a game, and the final threat probability as the "total payout". It calculates the marginal contribution of feature $j$ across all possible feature subsets $S$:
  $$\phi_j = \sum_{S \subseteq F \setminus \{j\}} \frac{|S|!(|F| - |S| - 1)!}{|F|!} \left[ f(S \cup \{j\}) - f(S) \right]$$
- **Additive Efficiency Guarantee:**
  $$\sum_{j=1}^M \phi_j = f(x) - E[f(x)]$$
  The sum of all feature explanations equals the exact difference between the model's prediction and the base expected value.

---

### 6. RobustScaler vs StandardScaler (Heavy-Tailed Distributions)
- **StandardScaler (Z-Score):** $z = \frac{x - \mu}{\sigma}$. In cybersecurity, an attack burst might send 1,000,000 packets compared to a normal 10 packets. This extreme spike pulls the mean $\mu$ and standard deviation $\sigma$ wildly out of proportion, crushing normal features down to zero.
- **RobustScaler (Median & IQR):** Uses the median and Interquartile Range ($IQR = Q_3 - Q_1$):
  $$x_{\text{robust}} = \frac{x - \text{median}(X_{\text{train}})}{Q_3(X_{\text{train}}) - Q_1(X_{\text{train}})}$$
  Because the median and IQR are based on percentiles, they are completely immune to extreme volumetric attack spikes, preserving stable, leak-free normalization.

---

## 6. Enterprise Security Protocols, SIEMs & Compliance Standards

| Concept / Protocol | What It Is | How CyberShield Uses It |
| :--- | :--- | :--- |
| **SIEM (Security Information & Event Management)** | Centralized corporate software (Splunk, Microsoft Sentinel, IBM QRadar) that ingests, aggregates, and searches all company log files. | CyberShield automatically streams structured JSON and CEF alert events directly into the enterprise SIEM. |
| **SOAR (Security Orchestration, Automation, & Response)** | Automation engines that execute defensive playbooks without human intervention. | CyberShield triggers SOAR webhooks when Threat Score $\ge 85$ to automatically sever network connections. |
| **CEF (Common Event Format)** | An open log management standard created by HP ArcSight for security telemetry. | CyberShield formats alerts into CEF strings (`CEF:0\|CyberShield\|...`) so Splunk can parse them natively. |
| **Syslog RFC 5424** | The standard protocol for transmitting system logs over IP networks. | CyberShield outputs RFC 5424 compliant log lines to `logs/cybershield.log`. |
| **MITRE ATT&CK Matrix** | A globally-curated knowledge base of adversary tactics and techniques based on real-world observations. | CyberShield tags every detected threat with official ATT&CK technique IDs (e.g. `T1498`, `T1046`, `T1003`). |
| **Snort / Suricata** | Open-source network Intrusion Detection Systems (IDS) that inspect packets using pattern rules. | CyberShield auto-generates custom Snort rules parameterized with top observed TreeSHAP features. |
| **Linux `iptables` / `nftables`** | Built-in Linux kernel firewall packet filtering utilities. | CyberShield outputs instant copy-paste drop commands to block malicious IP subnets at the network edge. |
| **EDR (Endpoint Detection & Response)** | Software installed directly on laptops and servers (CrowdStrike Falcon, Carbon Black) that monitors system behavior. | CyberShield recommends EDR host isolation APIs when volatile memory rootkits are detected. |

---

### Summary Checklist for Computer Science Majors
1. **Never aggregate incompatible modalities:** Let the router partition inputs into domain committees.
2. **Never trust raw sigmoid/softmax scores:** Always apply post-hoc probability calibration (ECE < 0.05).
3. **Never use blind equal-weight voting:** Weight models by historical performance, data completeness, and Mahalanobis distance.
4. **Never hide arguments with averages:** Measure Shannon entropy divergence to flag disputes for human Tier-2 review.
5. **Always provide transparent local attributions:** Use TreeSHAP to show the exact evidence behind every security verdict.
6. **Deploy Unsupervised Clustering for Zero-Days:** Use K-Means and Silhouette validation to discover unlabeled attack mutations.
7. **Track Temporal Kill Chains with HMMs:** Use Viterbi trellis decoding across sequential packet flows to detect early-stage reconnaissance before volumetric exhaustion occurs.

---

## 7. Unsupervised Clustering & Zero-Day Discovery (K-Means, PCA, Silhouette, Centroids)

### Why Clustering in Cybersecurity?
Supervised classifiers (like Random Forests) suffer from **signature blindness**: they can only recognize attacks they were explicitly trained on. If an attacker modifies packet timing or uses a novel zero-day exploit, supervised models will misclassify the event as benign. **Unsupervised clustering** groups raw, unlabeled network telemetry purely based on geometric similarity in feature space.

### 1. K-Means Clustering Algorithm
- **Objective Function (Within-Cluster Sum of Squares - WSS / Inertia):**
  $$J = \sum_{k=1}^K \sum_{x \in C_k} \| x - \mu_k \|^2$$
  where $\mu_k = \frac{1}{|C_k|} \sum_{x \in C_k} x$ is the mathematical centroid of cluster $C_k$.
- **Lloyd's Iterative Optimization:**
  1. *Assignment Step:* Assign each network flow $x_i$ to the nearest centroid: $c^{(i)} = \arg\min_j \| x_i - \mu_j \|^2$.
  2. *Update Step:* Recalculate each centroid $\mu_j$ as the mean of all points assigned to cluster $j$.
  3. *Convergence:* Repeat until centroid movement $\| \mu^{(t+1)} - \mu^{(t)} \| < \epsilon$.

### 2. Validation Metrics: Silhouette Score, Davies-Bouldin & Elbow Analysis
- **Silhouette Coefficient ($s(i)$):**
  $$s(i) = \frac{b(i) - a(i)}{\max(a(i), b(i))}, \quad s(i) \in [-1, +1]$$
  - $a(i)$: Mean intra-cluster distance between sample $i$ and all other points in the same cluster.
  - $b(i)$: Mean nearest-cluster distance between sample $i$ and the closest foreign cluster.
  - *Interpretation:* Values near $+1$ indicate tight, well-separated clusters; values near $0$ indicate overlapping boundaries.
- **Davies-Bouldin Index ($DB$):**
  $$DB = \frac{1}{k} \sum_{i=1}^k \max_{j \neq i} \left( \frac{\sigma_i + \sigma_j}{d(\mu_i, \mu_j)} \right)$$
  Measures the maximum similarity between clusters. **Lower values indicate superior clustering quality.**
- **The Elbow Method:** Plots Inertia ($WSS$) vs. number of clusters $k$. The "elbow" point marks the diminishing returns of over-segmenting continuous telemetry.

### 3. Principal Component Analysis (PCA) for 2D Projection
High-dimensional network flows (e.g., 10 features) cannot be directly plotted. **PCA** finds orthogonal axes of maximal variance by computing the eigenvectors of the covariance matrix $\Sigma = \frac{1}{N} X^T X$:
$$\Sigma v_i = \lambda_i v_i$$
Projecting scaled flow vectors onto the top two eigenvectors ($v_1, v_2$) yields a 2D map explaining 40–70% of total telemetry variance, visually isolating DDoS floods, port scans, and benign baselines.

---

## 8. Hidden Markov Models (HMM) & The Viterbi Algorithm in Sequential Cyber Triage

### Why Sequential Modeling in Cybersecurity?
An adversary does not execute an intrusion as an isolated, independent packet. Attacks follow a **temporal kill chain**:
$$\text{Normal Background} \longrightarrow \text{Reconnaissance (PortScan)} \longrightarrow \text{Volumetric Denial of Service (DDoS)}$$
While individual packets may look ambiguous, the **sequence of state transitions** reveals the true underlying threat condition.

### 1. The HMM Formal Tuple $\lambda = (A, B, \pi)$
A Hidden Markov Model models a stochastic process where the system state $S_t$ is hidden (latent) and only observable through emitted events $O_t$:
- **Hidden States ($S$):** $S_0$ = Benign Nominal, $S_1$ = Suspicious Reconnaissance, $S_2$ = Volumetric Attack.
- **Observable Events ($V$):** $O_0$ = Low-Rate Flow, $O_1$ = SYN Surge, $O_2$ = High-Rate Flood, $O_3$ = Fast IAT Burst.
- **Initial Probabilities ($\pi$):** $\pi_i = P(S_1 = s_i)$, prior probability of starting in state $i$.
- **Transition Probability Matrix ($A$):** $a_{ij} = P(S_{t+1} = s_j \mid S_t = s_i)$, where $\sum_j a_{ij} = 1.0$. Diagonal values $a_{ii}$ represent **state persistence**.
- **Emission Probability Matrix ($B$):** $b_j(k) = P(O_t = o_k \mid S_t = s_j)$, probability that state $s_j$ generates observable event $o_k$.

### 2. The Forward Algorithm (Sequence Likelihood)
Computes the probability of observing an entire sequence $O = (o_1, \dots, o_T)$ given model $\lambda$:
$$\alpha_t(j) = \left[ \sum_{i=1}^N \alpha_{t-1}(i) a_{ij} \right] b_j(o_t), \quad P(O \mid \lambda) = \sum_{i=1}^N \alpha_T(i)$$
To prevent floating-point underflow over long flow sequences, scaling factors $c_t = \frac{1}{\sum_i \alpha_t(i)}$ are used, computing exact log-likelihood $\log P(O \mid \lambda) = -\sum_{t=1}^T \log c_t$.

### 3. The Viterbi Algorithm (Optimal State Trajectory Decoding)
The Viterbi algorithm uses dynamic programming to find the **single most probable sequence of hidden threat states** $Q^* = (q_1^*, \dots, q_T^*)$:
$$Q^* = \arg\max_{Q} P(Q \mid O, \lambda)$$

#### Dynamic Programming Trellis Steps:
1. **Initialization ($t = 1$):**
   $$\delta_1(i) = \log \pi_i + \log b_i(o_1), \quad \psi_1(i) = 0$$
2. **Recursion ($t = 2, \dots, T$):**
   $$\delta_t(j) = \max_{1 \le i \le N} \left[ \delta_{t-1}(i) + \log a_{ij} \right] + \log b_j(o_t)$$
   $$\psi_t(j) = \arg\max_{1 \le i \le N} \left[ \delta_{t-1}(i) + \log a_{ij} \right]$$
3. **Termination:**
   $$q_T^* = \arg\max_{1 \le i \le N} \delta_T(i)$$
4. **Path Backtracking ($t = T-1, \dots, 1$):**
   $$q_t^* = \psi_{t+1}(q_{t+1}^*)$$

### 4. Operational Role in SOC Automation
- **Early Kill-Chain Warning:** Flags when the network transitions from $S_0 \to S_1$, allowing automated firewalls to throttle the source IP **before** the adversary launches full volumetric $S_2$ exhaustion.
- **Noise Suppression:** A single stray burst packet does not trigger a false alert; the Markov transition penalty requires sustained sequence evidence to change state.

