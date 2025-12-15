import requests

tx = {
    "transaction_id": "T99999",
    "user_id": "U777",
    "amount": 20000,
    "currency": "USD",
    "country": "CN",
    "user_home_country": "IN",
    "local_hour": 3,
    "merchant_category": "crypto",
    "recent_tx_count_1m": 40,
    "avg_amount_1m": 5000
}

print(requests.post("http://127.0.0.1:8000/score", json=tx).json())