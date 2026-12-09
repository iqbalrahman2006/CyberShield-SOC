"""
Specialist Model Factory & Concrete Implementations
"""
from typing import Optional, Dict, Any
from sklearn.ensemble import RandomForestClassifier, ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
import lightgbm as lgb
import xgboost as xgb
from src.preprocessing.pipeline import LeakFreePreprocessor
from src.models.base import BaseSpecialistModel


class CyberShieldSpecialist(BaseSpecialistModel):
    """Top-level concrete specialist model wrapper for clean serialization."""
    pass


def create_specialist_model(model_id: str, dataset_id: str, domain: str, architecture: str, params: Optional[Dict[str, Any]] = None) -> CyberShieldSpecialist:
    """Instantiates a specialist model wrapper with appropriate preprocessor and estimator."""
    params = params or {}
    preprocessor = LeakFreePreprocessor()

    if architecture == "RandomForestClassifier":
        estimator = RandomForestClassifier(**params)
    elif architecture == "LGBMClassifier":
        estimator = lgb.LGBMClassifier(**params)
    elif architecture == "XGBClassifier":
        estimator = xgb.XGBClassifier(**params)
    elif architecture == "ExtraTreesClassifier":
        estimator = ExtraTreesClassifier(**params)
    elif architecture == "LogisticRegression":
        estimator = LogisticRegression(**params)
    else:
        raise ValueError(f"Unknown architecture '{architecture}' for model {model_id}")

    return CyberShieldSpecialist(
        model_id=model_id,
        dataset_id=dataset_id,
        domain=domain,
        base_estimator=estimator,
        preprocessor=preprocessor
    )
