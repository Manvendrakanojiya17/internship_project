from fastapi import FastAPI
from pydantic import BaseModel
import joblib, os, time
from utils import transaction_to_features, load_scaler, save_scaler, MODEL_DIR
import numpy as np
from sklearn.ensemble import IsolationForest
from collections import deque
from typing import List

os.makedirs(MODEL_DIR, exist_ok=True)
MODEL_FILE = os.path.join(MODEL_DIR, "isolation_forest.joblib")

# Store ONLY fraud alerts
ALERTS = deque(maxlen=500)

# Store ALL transactions (fraud + normal)
TRANSACTIONS = deque(maxlen=2000)

class Transaction(BaseModel):
    transaction_id: str
    user_id: str
    amount: float
    currency: str
    country: str
    user_home_country: str = None
    timestamp: float = None
    merchant_category: str = None
    local_hour: int = None
    recent_tx_count_1m: int = 0
    avg_amount_1m: float = 0.0

app = FastAPI(title="Aegis Model Service")

def ensure_model():
    if os.path.exists(MODEL_FILE):
        return joblib.load(MODEL_FILE)

    rng = np.random.RandomState(42)
    X = np.column_stack([
        rng.normal(50, 30, 1000),
        rng.randint(0, 24, 1000),
        rng.binomial(1, 0.1, 1000),
        rng.randint(0, 1000, 1000),
        rng.poisson(2, 1000),
        rng.normal(40, 25, 1000)
    ])

    model = IsolationForest(contamination=0.01)
    model.fit(X)
    joblib.dump(model, MODEL_FILE)
    return model

MODEL = ensure_model()
SCALER = load_scaler()

@app.post("/score")
def score_transaction(tx: Transaction):
    txd = tx.dict()
    X = transaction_to_features(txd)
    Xs = SCALER.transform(X)

    raw = MODEL.decision_function(Xs)[0]
    fraud_score = float(np.clip(-raw + 0.5, 0, 1))

    action = "block" if fraud_score >= 0.8 else "allow"
    timestamp_now = time.time()

    # Save to ALL transaction history
    record = {
        "transaction_id": tx.transaction_id,
        "user_id": tx.user_id,
        "amount": tx.amount,
        "country": tx.country,
        "fraud_score": fraud_score,
        "action": action,
        "timestamp": timestamp_now,
    }
    TRANSACTIONS.appendleft(record)

    # Save to fraud alerts ONLY
    if action == "block":
        ALERTS.appendleft(record)

    return {"transaction_id": tx.transaction_id, "fraud_score": fraud_score, "action": action}

@app.get("/alerts")
def get_alerts():
    return {"count": len(ALERTS), "alerts": list(ALERTS)}

@app.get("/transactions")
def get_all_transactions():
    return {"count": len(TRANSACTIONS), "transactions": list(TRANSACTIONS)}