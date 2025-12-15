import streamlit as st
import pandas as pd
from kafka import KafkaConsumer
import json
import time

st.set_page_config(page_title="Fraud Detection Dashboard", layout="wide")

st.title("📊 Real-Time Fraud Detection Dashboard")

# -------------------------------
# Kafka Consumer
# -------------------------------
consumer = KafkaConsumer(
    "transactions",
    bootstrap_servers="localhost:9092",
    auto_offset_reset="latest",
    enable_auto_commit=True,
    value_deserializer=lambda x: json.loads(x.decode("utf-8"))
)

# Global list to store all messages
if "all_tx" not in st.session_state:
    st.session_state["all_tx"] = []

placeholder = st.empty()

# -------------------------------
# Stream Dashboard Loop
# -------------------------------
while True:
    for msg in consumer:
        tx = msg.value

        # Append only dictionaries
        st.session_state["all_tx"].append(tx)

        # Convert list of dicts → DataFrame
        all_df = pd.DataFrame(st.session_state["all_tx"])

        with placeholder.container():

            st.subheader("🟦 Latest Transaction")
            st.json(tx)

            st.subheader("📈 Real-Time Transactions Table")
            st.dataframe(all_df, use_container_width=True)

            # -------------------------
            # Fraud Count
            # -------------------------
            fraud_df = all_df[
                (all_df["amount"] > 5000) |
                (all_df["recent_tx_count_1m"] > 20)
            ]

            st.subheader("🚨 Fraud Stats")
            col1, col2 = st.columns(2)
            col1.metric("Total Transactions", len(all_df))
            col2.metric("Fraudulent", len(fraud_df))

        time.sleep(0.5)
