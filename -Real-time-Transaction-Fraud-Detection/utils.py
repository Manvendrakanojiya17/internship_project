# utils.py
import numpy as np
import pandas as pd
from datetime import datetime
from sklearn.preprocessing import StandardScaler
import joblib
import os

MODEL_DIR = "models"
SCALER_FILE = os.path.join(MODEL_DIR, "scaler.joblib")

def transaction_to_features(tx: dict):
    """
    Convert a transaction dict to feature vector (numpy array).
    tx expected fields: transaction_id, user_id, amount, currency, country, timestamp, merchant_category, local_hour
    """
    # Basic numeric features and engineered features for demo purposes:
    amount = float(tx.get("amount", 0.0))
    local_hour = int(tx.get("local_hour", datetime.utcnow().hour))
    is_foreign = 1 if tx.get("country") != tx.get("user_home_country", tx.get("country")) else 0
    merchant_code = hash(tx.get("merchant_category", "other")) % 1000  # simple numeric encoding
    # Recentness or velocity features would come from a stateful store; for demo we simulate with 0
    recent_tx_count_1m = tx.get("recent_tx_count_1m", 0)
    avg_amount_1m = tx.get("avg_amount_1m", amount)

    features = np.array([amount, local_hour, is_foreign, merchant_code, recent_tx_count_1m, avg_amount_1m], dtype=float)
    return features.reshape(1, -1)

def load_scaler():
    if os.path.exists(SCALER_FILE):
        return joblib.load(SCALER_FILE)
    else:
        scaler = StandardScaler()
        # create a dummy fit so transform won't crash: fit with small default
        scaler.mean_ = np.zeros(6)
        scaler.scale_ = np.ones(6)
        scaler.n_features_in_ = 6
        joblib.dump(scaler, SCALER_FILE)
        return scaler

def save_scaler(scaler):
    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump(scaler, SCALER_FILE)