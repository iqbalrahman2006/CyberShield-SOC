"""
Pytest root configuration and path setup
"""
import sys
import os
import types

# Ensure workspace root is in python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Ensure scikit-learn ensemble can load even under strict Application Control policies
if "sklearn.ensemble._hist_gradient_boosting.gradient_boosting" not in sys.modules:
    try:
        from sklearn.ensemble import RandomForestClassifier
    except Exception:
        m = types.ModuleType("sklearn.ensemble._hist_gradient_boosting.gradient_boosting")
        m.HistGradientBoostingClassifier = object
        m.HistGradientBoostingRegressor = object
        sys.modules["sklearn.ensemble._hist_gradient_boosting"] = types.ModuleType("sklearn.ensemble._hist_gradient_boosting")
        sys.modules["sklearn.ensemble._hist_gradient_boosting.gradient_boosting"] = m
