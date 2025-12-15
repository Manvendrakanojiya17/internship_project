from kafka import KafkaProducer
import json, time, random

producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda x: json.dumps(x).encode()
)

while True:

    # 20% of transactions will be fraudulent
    is_fraud = random.random() < 0.20  

    if is_fraud:
        # Suspicious transaction
        tx = {
            "transaction_id": f"T{random.randint(10000,99999)}",
            "user_id": "U999",
            "amount": random.randint(5000, 20000),  # unusually high
            "currency": "USD",
            "country": random.choice(["CN", "RU", "BR", "NG"]),  # far from home
            "user_home_country": "IN",
            "local_hour": random.choice([1, 2, 3, 4]),  # unusual time
            "merchant_category": random.choice(["luxury", "crypto", "gambling"]),
            "recent_tx_count_1m": random.randint(20, 50),  # too many transactions
            "avg_amount_1m": random.randint(2000, 8000)
        }
    else:
        # Normal transaction
        tx = {
            "transaction_id": f"T{random.randint(10000,99999)}",
            "user_id": "U001",
            "amount": random.randint(10, 3000),
            "currency": "USD",
            "country": random.choice(["IN", "US", "UK"]),
            "user_home_country": "IN",
            "local_hour": random.randint(8, 22),
            "merchant_category": random.choice(["food", "travel", "shopping"]),
            "recent_tx_count_1m": random.randint(0,10),
            "avg_amount_1m": random.randint(10,500)
        }

    producer.send("transactions", tx)
    print("Produced:", tx)
    time.sleep(1)