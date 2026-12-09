"""
Concrete Dataset Adapters for all 8 Approved CyberShield Datasets
"""
import os
import glob
import pandas as pd
import numpy as np
from src.data.adapter_base import BaseDatasetAdapter
from src.data.validator import DatasetValidator


class CICIDS2017Adapter(BaseDatasetAdapter):
    """Adapter for DS-01: CIC-IDS2017 (Enterprise Network Flow)."""
    def __init__(self):
        super().__init__(
            dataset_id="DS-01",
            name="CIC-IDS2017",
            domain="ENTERPRISE_NETFLOW",
            target_column="Label",
            drop_columns=["Source IP", "Destination IP", "Timestamp", "Flow ID", "External IP"]
        )

    def load_raw(self, path: str) -> pd.DataFrame:
        if os.path.isdir(path):
            csv_files = glob.glob(os.path.join(path, "*.csv"))
            dfs = [pd.read_csv(f, encoding="latin-1", low_memory=False) for f in csv_files]
            df = pd.concat(dfs, ignore_index=True)
        else:
            df = pd.read_csv(path, encoding="latin-1", low_memory=False)
        return DatasetValidator.sanitize_infinite_and_nulls(df)


class UNSWNB15Adapter(BaseDatasetAdapter):
    """Adapter for DS-02: UNSW-NB15 (Enterprise Network Flow)."""
    def __init__(self):
        super().__init__(
            dataset_id="DS-02",
            name="UNSW-NB15",
            domain="ENTERPRISE_NETFLOW",
            target_column="label",
            drop_columns=["id", "srcip", "dstip", "stime", "ltime", "attack_cat"]
        )

    def load_raw(self, path: str) -> pd.DataFrame:
        if os.path.isdir(path):
            csv_files = glob.glob(os.path.join(path, "*.csv"))
            dfs = [pd.read_csv(f, encoding="latin-1", low_memory=False) for f in csv_files]
            df = pd.concat(dfs, ignore_index=True)
        else:
            df = pd.read_csv(path, encoding="latin-1", low_memory=False)
        return DatasetValidator.sanitize_infinite_and_nulls(df)


class NSLKDDAdapter(BaseDatasetAdapter):
    """Adapter for DS-03: NSL-KDD (Benchmark Network Flow)."""
    def __init__(self):
        super().__init__(
            dataset_id="DS-03",
            name="NSL-KDD",
            domain="ENTERPRISE_NETFLOW",
            target_column="class",
            drop_columns=["difficulty_level"]
        )

    def load_raw(self, path: str) -> pd.DataFrame:
        df = pd.read_csv(path, header=None if "header" not in path else "infer", low_memory=False)
        if df.shape[1] == 43:
            # Standard NSL-KDD column header assignment
            col_names = [
                "duration", "protocol_type", "service", "flag", "src_bytes", "dst_bytes",
                "land", "wrong_fragment", "urgent", "hot", "num_failed_logins", "logged_in",
                "num_compromised", "root_shell", "su_attempted", "num_root", "num_file_creations",
                "num_shells", "num_access_files", "num_outbound_cmds", "is_host_login",
                "is_guest_login", "count", "srv_count", "serror_rate", "srv_serror_rate",
                "rerror_rate", "srv_rerror_rate", "same_srv_rate", "diff_srv_rate",
                "srv_diff_host_rate", "dst_host_count", "dst_host_srv_count",
                "dst_host_same_srv_rate", "dst_host_diff_srv_rate", "dst_host_same_src_port_rate",
                "dst_host_srv_diff_host_rate", "dst_host_serror_rate", "dst_host_srv_serror_rate",
                "dst_host_rerror_rate", "dst_host_srv_rerror_rate", "class", "difficulty_level"
            ]
            df.columns = col_names
        return DatasetValidator.sanitize_infinite_and_nulls(df)


class BoTIoTAdapter(BaseDatasetAdapter):
    """Adapter for DS-04: BoT-IoT (IoT Network Security)."""
    def __init__(self):
        super().__init__(
            dataset_id="DS-04",
            name="BoT-IoT",
            domain="IOT_SECURITY",
            target_column="attack",
            drop_columns=["pkSeqID", "stime", "flgs", "saddr", "daddr", "category", "subcategory"]
        )

    def load_raw(self, path: str) -> pd.DataFrame:
        df = pd.read_csv(path, low_memory=False)
        return DatasetValidator.sanitize_infinite_and_nulls(df)


class TONIoTAdapter(BaseDatasetAdapter):
    """Adapter for DS-05: TON_IoT Network Telemetry (IoT Security)."""
    def __init__(self):
        super().__init__(
            dataset_id="DS-05",
            name="TON_IoT",
            domain="IOT_SECURITY",
            target_column="label",
            drop_columns=["ts", "src_ip", "dst_ip", "type"]
        )

    def load_raw(self, path: str) -> pd.DataFrame:
        df = pd.read_csv(path, low_memory=False)
        return DatasetValidator.sanitize_infinite_and_nulls(df)


class ISCXURLAdapter(BaseDatasetAdapter):
    """Adapter for DS-06: ISCX-URL-2016 (Web & Phishing Security)."""
    def __init__(self):
        super().__init__(
            dataset_id="DS-06",
            name="ISCX-URL-2016",
            domain="WEB_PHISHING",
            target_column="label",
            drop_columns=["url"]
        )

    def load_raw(self, path: str) -> pd.DataFrame:
        df = pd.read_csv(path, low_memory=False)
        return DatasetValidator.sanitize_infinite_and_nulls(df)


class UCIPhishingAdapter(BaseDatasetAdapter):
    """Adapter for DS-07: UCI Phishing Websites (Web Heuristics)."""
    def __init__(self):
        super().__init__(
            dataset_id="DS-07",
            name="UCI-Phishing-Websites",
            domain="WEB_PHISHING",
            target_column="Result",
            drop_columns=["index", "id"]
        )

    def load_raw(self, path: str) -> pd.DataFrame:
        df = pd.read_csv(path, low_memory=False)
        return DatasetValidator.sanitize_infinite_and_nulls(df)


class CICMalMemAdapter(BaseDatasetAdapter):
    """Adapter for DS-08: CIC-MalMem-2022 (Endpoint Memory Forensics)."""
    def __init__(self):
        super().__init__(
            dataset_id="DS-08",
            name="CIC-MalMem-2022",
            domain="ENDPOINT_MEMORY",
            target_column="Class",
            drop_columns=["Category"]
        )

    def load_raw(self, path: str) -> pd.DataFrame:
        df = pd.read_csv(path, low_memory=False)
        return DatasetValidator.sanitize_infinite_and_nulls(df)
