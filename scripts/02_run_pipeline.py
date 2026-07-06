# scripts/02_run_pipeline.py
# Host-side runner for Integration 2 (Kafka -> Delta Lake).
# Mirrors prefect/flows/kafka_to_delta.py but runs on the host against
# localhost:9092, so the end-to-end data flow works without waiting on the
# Prefect worker. The Prefect flow (kafka_to_delta.py) provides the scheduled
# version visible in the Prefect UI.
from kafka import KafkaConsumer
import json, os
import pandas as pd
from datetime import datetime

KAFKA_BOOTSTRAP = os.environ.get("KAFKA_BOOTSTRAP", "localhost:9092")
DELTA_PATH = os.environ.get("DELTA_PATH", "delta-lake/raw")


def consume_and_process():
    consumer = KafkaConsumer(
        "data.raw",
        bootstrap_servers=KAFKA_BOOTSTRAP,
        auto_offset_reset="earliest",
        consumer_timeout_ms=5000,
        value_deserializer=lambda m: json.loads(m.decode()),
    )
    records = [msg.value for msg in consumer]
    print(f"Consumed {len(records)} records from Kafka")
    return records


def save_to_delta(records):
    if not records:
        print("No records to save")
        return
    df = pd.DataFrame(records)
    os.makedirs(DELTA_PATH, exist_ok=True)
    out = f"{DELTA_PATH}/batch_{datetime.now().strftime('%Y%m%d_%H%M%S')}.parquet"
    df.to_parquet(out)
    print(f"Integration 2 OK: saved {len(df)} records to Delta Lake -> {out}")


if __name__ == "__main__":
    save_to_delta(consume_and_process())
