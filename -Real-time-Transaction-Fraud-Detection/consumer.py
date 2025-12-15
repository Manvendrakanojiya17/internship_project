from kafka import KafkaConsumer
import json

# Create consumer
consumer = KafkaConsumer(
    "transactions",
    bootstrap_servers="localhost:9092",
    auto_offset_reset="latest",       # start from latest messages
    enable_auto_commit=True,
    value_deserializer=lambda x: json.loads(x.decode("utf-8"))
)

print("Listening for messages...")

for msg in consumer:
    tx = msg.value
    print("Consumed:", tx)

    # Optional: Simple Fraud Rule
    if tx["amount"] > 5000 or tx["recent_tx_count_1m"] > 20:
        print("⚠️ FRAUD ALERT for:", tx["transaction_id"])
    else:
        print("✔ Normal Transaction")
