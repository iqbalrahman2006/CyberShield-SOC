"""
Synthetic Sample Generator for CyberShield Offline Benchmarking & Testing
Generates schema-compliant sample datasets for all 8 datasets in data/raw/
"""
import os
import numpy as np
import pandas as pd


def generate_all_samples():
    np.random.seed(42)
    os.makedirs("data/raw", exist_ok=True)
    n_samples = 500

    # 1. DS-01: CIC-IDS2017 Sample
    cic_dir = "data/raw/cic_ids2017"
    os.makedirs(cic_dir, exist_ok=True)
    cic_df = pd.DataFrame({
        "Flow Duration": np.random.randint(10, 50000, n_samples),
        "Total Fwd Packets": np.random.randint(1, 500, n_samples),
        "Total Backward Packets": np.random.randint(0, 300, n_samples),
        "Total Length of Fwd Packets": np.random.randint(100, 50000, n_samples),
        "Total Length of Bwd Packets": np.random.randint(0, 30000, n_samples),
        "Flow Bytes/s": np.random.exponential(10000, n_samples),
        "Flow Packets/s": np.random.exponential(500, n_samples),
        "Flow IAT Mean": np.random.exponential(10, n_samples),
        "SYN Flag Count": np.random.choice([0, 1], size=n_samples, p=[0.7, 0.3]),
        "ACK Flag Count": np.random.choice([0, 1], size=n_samples, p=[0.4, 0.6]),
        "Source IP": [f"192.168.1.{i%250}" for i in range(n_samples)],
        "Destination IP": [f"10.0.0.{i%50}" for i in range(n_samples)],
        "Timestamp": ["2017-07-07 10:00:00"] * n_samples,
        "Flow ID": [f"flow_{i}" for i in range(n_samples)],
        "External IP": ["0.0.0.0"] * n_samples,
        "Label": np.random.choice(["BENIGN", "DDoS", "PortScan", "DoS Hulk"], size=n_samples, p=[0.6, 0.2, 0.1, 0.1])
    })
    cic_df.to_csv(os.path.join(cic_dir, "cic_ids2017_sample.csv"), index=False)
    print(f"[GENERATED] {cic_dir}/cic_ids2017_sample.csv ({n_samples} rows)")

    # 2. DS-02: UNSW-NB15 Sample
    unsw_dir = "data/raw/unsw_nb15"
    os.makedirs(unsw_dir, exist_ok=True)
    unsw_df = pd.DataFrame({
        "id": range(1, n_samples + 1),
        "dur": np.random.exponential(0.5, n_samples),
        "proto": np.random.choice(["tcp", "udp", "arp", "icmp"], n_samples),
        "service": np.random.choice(["http", "dns", "ftp", "-"], n_samples),
        "state": np.random.choice(["FIN", "CON", "INT", "REQ"], n_samples),
        "spkts": np.random.randint(1, 200, n_samples),
        "dpkts": np.random.randint(0, 150, n_samples),
        "sbytes": np.random.randint(50, 20000, n_samples),
        "dbytes": np.random.randint(0, 15000, n_samples),
        "rate": np.random.exponential(100, n_samples),
        "sttl": np.random.choice([31, 64, 254], n_samples),
        "dttl": np.random.choice([29, 60, 252], n_samples),
        "srcip": [f"172.16.0.{i%200}" for i in range(n_samples)],
        "dstip": [f"192.168.2.{i%100}" for i in range(n_samples)],
        "stime": [1421927414] * n_samples,
        "ltime": [1421927420] * n_samples,
        "attack_cat": np.random.choice(["Normal", "Generic", "Exploits", "Fuzzers"], n_samples),
        "label": np.random.choice([0, 1], size=n_samples, p=[0.55, 0.45])
    })
    unsw_df.to_csv(os.path.join(unsw_dir, "unsw_nb15_sample.csv"), index=False)
    print(f"[GENERATED] {unsw_dir}/unsw_nb15_sample.csv ({n_samples} rows)")

    # 3. DS-03: NSL-KDD Sample
    nsl_dir = "data/raw/nsl_kdd"
    os.makedirs(nsl_dir, exist_ok=True)
    nsl_data = {
        "duration": np.random.randint(0, 1000, n_samples),
        "protocol_type": np.random.choice(["tcp", "udp", "icmp"], n_samples),
        "service": np.random.choice(["http", "private", "domain_u", "smtp"], n_samples),
        "flag": np.random.choice(["SF", "S0", "REJ", "RSTO"], n_samples),
        "src_bytes": np.random.randint(0, 10000, n_samples),
        "dst_bytes": np.random.randint(0, 10000, n_samples),
        "land": [0] * n_samples,
        "wrong_fragment": [0] * n_samples,
        "urgent": [0] * n_samples,
        "hot": np.random.choice([0, 1], n_samples),
        "num_failed_logins": [0] * n_samples,
        "logged_in": np.random.choice([0, 1], n_samples),
        "num_compromised": [0] * n_samples,
        "root_shell": [0] * n_samples,
        "su_attempted": [0] * n_samples,
        "num_root": [0] * n_samples,
        "num_file_creations": [0] * n_samples,
        "num_shells": [0] * n_samples,
        "num_access_files": [0] * n_samples,
        "num_outbound_cmds": [0] * n_samples,
        "is_host_login": [0] * n_samples,
        "is_guest_login": [0] * n_samples,
        "count": np.random.randint(1, 100, n_samples),
        "srv_count": np.random.randint(1, 100, n_samples),
        "serror_rate": np.random.uniform(0, 1, n_samples),
        "srv_serror_rate": np.random.uniform(0, 1, n_samples),
        "rerror_rate": np.random.uniform(0, 1, n_samples),
        "srv_rerror_rate": np.random.uniform(0, 1, n_samples),
        "same_srv_rate": np.random.uniform(0, 1, n_samples),
        "diff_srv_rate": np.random.uniform(0, 1, n_samples),
        "srv_diff_host_rate": np.random.uniform(0, 1, n_samples),
        "dst_host_count": np.random.randint(1, 255, n_samples),
        "dst_host_srv_count": np.random.randint(1, 255, n_samples),
        "dst_host_same_srv_rate": np.random.uniform(0, 1, n_samples),
        "dst_host_diff_srv_rate": np.random.uniform(0, 1, n_samples),
        "dst_host_same_src_port_rate": np.random.uniform(0, 1, n_samples),
        "dst_host_srv_diff_host_rate": np.random.uniform(0, 1, n_samples),
        "dst_host_serror_rate": np.random.uniform(0, 1, n_samples),
        "dst_host_srv_serror_rate": np.random.uniform(0, 1, n_samples),
        "dst_host_rerror_rate": np.random.uniform(0, 1, n_samples),
        "dst_host_srv_rerror_rate": np.random.uniform(0, 1, n_samples),
        "class": np.random.choice(["normal", "neptune", "smurf", "guess_passwd"], n_samples),
        "difficulty_level": np.random.randint(1, 21, n_samples)
    }
    nsl_df = pd.DataFrame(nsl_data)
    nsl_df.to_csv(os.path.join(nsl_dir, "KDDTrain+_sample.csv"), index=False)
    print(f"[GENERATED] {nsl_dir}/KDDTrain+_sample.csv ({n_samples} rows)")

    # 4. DS-04: BoT-IoT Sample
    bot_dir = "data/raw/bot_iot"
    os.makedirs(bot_dir, exist_ok=True)
    bot_df = pd.DataFrame({
        "pkSeqID": range(1, n_samples + 1),
        "stime": [1528099200.0] * n_samples,
        "flgs": ["e"] * n_samples,
        "saddr": [f"192.168.1.{i%10}" for i in range(n_samples)],
        "daddr": [f"192.168.1.{i%5}" for i in range(n_samples)],
        "seq": np.random.randint(1, 50000, n_samples),
        "stddev": np.random.uniform(0, 0.05, n_samples),
        "N_IN_Conn_P_SrcIP": np.random.randint(1, 1000, n_samples),
        "min": np.random.uniform(0, 0.01, n_samples),
        "state_number": np.random.choice([1, 2, 3, 4], n_samples),
        "mean": np.random.uniform(0, 0.02, n_samples),
        "drate": np.random.exponential(20000, n_samples),
        "srate": np.random.exponential(40000, n_samples),
        "max": np.random.uniform(0, 0.05, n_samples),
        "N_IN_Conn_P_DstIP": np.random.randint(1, 1000, n_samples),
        "category": np.random.choice(["DDoS", "DoS", "Reconnaissance", "Normal"], n_samples),
        "subcategory": ["HTTP"] * n_samples,
        "attack": np.random.choice([0, 1], size=n_samples, p=[0.1, 0.9])
    })
    bot_df.to_csv(os.path.join(bot_dir, "bot_iot_sample.csv"), index=False)
    print(f"[GENERATED] {bot_dir}/bot_iot_sample.csv ({n_samples} rows)")

    # 5. DS-05: TON_IoT Sample
    ton_dir = "data/raw/ton_iot"
    os.makedirs(ton_dir, exist_ok=True)
    ton_df = pd.DataFrame({
        "ts": [1554131100.0] * n_samples,
        "src_ip": [f"192.168.1.{i%15}" for i in range(n_samples)],
        "dst_ip": [f"192.168.1.{i%8}" for i in range(n_samples)],
        "duration": np.random.exponential(1.0, n_samples),
        "src_bytes": np.random.randint(0, 5000, n_samples),
        "dst_bytes": np.random.randint(0, 5000, n_samples),
        "conn_state": np.random.choice(["SF", "S0", "OTH"], n_samples),
        "missed_bytes": [0] * n_samples,
        "history": ["ShAdDfFr"] * n_samples,
        "type": np.random.choice(["normal", "ddos", "dos", "scanning", "password"], n_samples),
        "label": np.random.choice([0, 1], size=n_samples, p=[0.6, 0.4])
    })
    ton_df.to_csv(os.path.join(ton_dir, "ton_iot_sample.csv"), index=False)
    print(f"[GENERATED] {ton_dir}/ton_iot_sample.csv ({n_samples} rows)")

    # 6. DS-06: ISCX-URL-2016 Sample
    url_dir = "data/raw/iscx_url2016"
    os.makedirs(url_dir, exist_ok=True)
    url_df = pd.DataFrame({
        "url": [f"http://example-{i}.com/path/login.php" for i in range(n_samples)],
        "url_length": np.random.randint(15, 120, n_samples),
        "domain_length": np.random.randint(8, 40, n_samples),
        "entropy": np.random.uniform(2.5, 5.0, n_samples),
        "digit_count": np.random.randint(0, 15, n_samples),
        "special_char_count": np.random.randint(1, 10, n_samples),
        "token_count_path": np.random.randint(1, 8, n_samples),
        "has_ip_address": np.random.choice([0, 1], size=n_samples, p=[0.95, 0.05]),
        "label": np.random.choice(["Benign", "Phishing", "Malware", "Defacement", "Spam"], n_samples)
    })
    url_df.to_csv(os.path.join(url_dir, "iscx_url2016_sample.csv"), index=False)
    print(f"[GENERATED] {url_dir}/iscx_url2016_sample.csv ({n_samples} rows)")

    # 7. DS-07: UCI Phishing Websites Sample
    uci_dir = "data/raw/uci_phishing"
    os.makedirs(uci_dir, exist_ok=True)
    uci_features = {
        "having_IP_Address": np.random.choice([-1, 1], n_samples),
        "URL_Length": np.random.choice([-1, 0, 1], n_samples),
        "Shortining_Service": np.random.choice([-1, 1], n_samples),
        "having_At_Symbol": np.random.choice([-1, 1], n_samples),
        "double_slash_redirecting": np.random.choice([-1, 1], n_samples),
        "Prefix_Suffix": np.random.choice([-1, 1], n_samples),
        "having_Sub_Domain": np.random.choice([-1, 0, 1], n_samples),
        "SSLfinal_State": np.random.choice([-1, 0, 1], n_samples),
        "Domain_registeration_length": np.random.choice([-1, 1], n_samples),
        "Favicon": np.random.choice([-1, 1], n_samples),
        "port": np.random.choice([-1, 1], n_samples),
        "HTTPS_token": np.random.choice([-1, 1], n_samples),
        "Request_URL": np.random.choice([-1, 1], n_samples),
        "URL_of_Anchor": np.random.choice([-1, 0, 1], n_samples),
        "Links_in_tags": np.random.choice([-1, 0, 1], n_samples),
        "SFH": np.random.choice([-1, 0, 1], n_samples),
        "Submitting_to_email": np.random.choice([-1, 1], n_samples),
        "Abnormal_URL": np.random.choice([-1, 1], n_samples),
        "Redirect": np.random.choice([0, 1], n_samples),
        "on_mouseover": np.random.choice([-1, 1], n_samples),
        "RightClick": np.random.choice([-1, 1], n_samples),
        "popUpWidnow": np.random.choice([-1, 1], n_samples),
        "Iframe": np.random.choice([-1, 1], n_samples),
        "age_of_domain": np.random.choice([-1, 1], n_samples),
        "DNSRecord": np.random.choice([-1, 1], n_samples),
        "web_traffic": np.random.choice([-1, 0, 1], n_samples),
        "Page_Rank": np.random.choice([-1, 1], n_samples),
        "Google_Index": np.random.choice([-1, 1], n_samples),
        "Links_pointing_to_page": np.random.choice([-1, 0, 1], n_samples),
        "Statistical_report": np.random.choice([-1, 1], n_samples),
        "Result": np.random.choice([-1, 1], size=n_samples, p=[0.45, 0.55])
    }
    uci_df = pd.DataFrame(uci_features)
    uci_df.to_csv(os.path.join(uci_dir, "uci_phishing_sample.csv"), index=False)
    print(f"[GENERATED] {uci_dir}/uci_phishing_sample.csv ({n_samples} rows)")

    # 8. DS-08: CIC-MalMem-2022 Sample
    mal_dir = "data/raw/cic_malmem2022"
    os.makedirs(mal_dir, exist_ok=True)
    mal_df = pd.DataFrame({
        "pslist.nproc": np.random.randint(20, 100, n_samples),
        "pslist.nppid": np.random.randint(10, 50, n_samples),
        "pslist.avg_threads": np.random.uniform(5.0, 25.0, n_samples),
        "dlllist.ndlls": np.random.randint(50, 400, n_samples),
        "handles.nhandles": np.random.randint(1000, 10000, n_samples),
        "ldrmodules.not_in_load": np.random.randint(0, 30, n_samples),
        "malfind.ninjections": np.random.randint(0, 20, n_samples),
        "callbacks.ncallbacks": np.random.randint(50, 300, n_samples),
        "Category": np.random.choice(["Benign", "Spyware", "Ransomware", "Trojan"], n_samples),
        "Class": np.random.choice(["Benign", "Malware"], size=n_samples, p=[0.5, 0.5])
    })
    mal_df.to_csv(os.path.join(mal_dir, "cic_malmem2022_sample.csv"), index=False)
    print(f"[GENERATED] {mal_dir}/cic_malmem2022_sample.csv ({n_samples} rows)")

    print("\n[SUCCESS] Generated schema-conforming sample data for all 8 datasets in data/raw/")


if __name__ == "__main__":
    generate_all_samples()
