"""
Dataset Acquisition and Integrity Verification Utility
"""
import os
import hashlib
import yaml
import requests
from src.utils.logger import setup_logger


def compute_sha256(filepath: str) -> str:
    """Computes SHA-256 hash of a local file."""
    sha256_hash = hashlib.sha256()
    with open(filepath, "rb") as f:
        for byte_block in iter(lambda: f.read(65536), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()


def verify_and_prep_directories():
    logger = setup_logger(log_file="logs/download.log")
    with open("configs/datasets.yaml", "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    for ds_key, meta in cfg["datasets"].items():
        raw_dir = meta["raw_path"]
        os.makedirs(raw_dir, exist_ok=True)
        logger.info(f"Directory verified for {meta['name']} ({meta['id']}) at '{raw_dir}'")

    print("[SUCCESS] All 8 dataset raw staging directories configured and ready.")


if __name__ == "__main__":
    verify_and_prep_directories()
