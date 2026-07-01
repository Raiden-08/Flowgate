import os
import asyncio
import json
import datetime
import logging
from aiokafka import AIOKafkaConsumer, AIOKafkaProducer
import asyncpg

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("flowgate.analytics_worker")

KAFKA_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka-broker:29092")
DB_URL = os.getenv("TIMESCALE_DATABASE_URL") or os.getenv("DATABASE_URL") or "postgresql://telemetry_admin:telemetry_pass@timescaledb:5432/telemetry"

INBOUND_TOPIC = "flowgate-telemetry"
DLQ_TOPIC = "dlq-telemetry"
CONSUMER_GROUP = "flowgate-analytics-group"

async def initialize_timescale_db():
    """Verify target data tables exist and convert them into Hypertables."""
    conn = await asyncpg.connect(DB_URL)
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS tenant_metrics (
            timestamp TIMESTAMPTZ NOT NULL,
            tenant_id UUID NOT NULL,
            route_id VARCHAR(100) NOT NULL,
            http_status INT NOT NULL,
            latency_ms INT NOT NULL
        );
    """)
    try:
        await conn.execute("SELECT create_hypertable('tenant_metrics', 'timestamp', if_not_exists => TRUE);")
        logger.info("TimescaleDB engine reporting active hypertable structures ready.")
    except Exception as ex:
        logger.info(f"Hypertable configuration metadata check completed: {str(ex)}")
    await conn.close()

async def start_consumer_pipeline():
    await initialize_timescale_db()
    
    # Initialize connection layers
    consumer = AIOKafkaConsumer(
        INBOUND_TOPIC,
        bootstrap_servers=KAFKA_SERVERS,
        group_id=CONSUMER_GROUP,
        auto_offset_reset="earliest",
        enable_auto_commit=False # Explicitly control commits to guarantee at-least-once delivery
    )
    
    dlq_producer = AIOKafkaProducer(bootstrap_servers=KAFKA_SERVERS)
    
    await consumer.start()
    await dlq_producer.start()
    
    # Establish connection pooling to handle concurrent database writes efficiently
    db_pool = await asyncpg.create_pool(DB_URL, min_size=5, max_size=20)
    
    logger.info("Telemetry consumer engine running. Listening for metrics events...")
    
    BATCH_SIZE = 100
    current_batch = []
    
    try:
        while True:
            # Pull metrics from the Kafka partition queue
            result = await consumer.getmany(timeout_ms=1000, max_records=BATCH_SIZE)
            
            for tp, messages in result.items():
                for msg in messages:
                    try:
                        # Attempt to parse raw JSON message strings into typed dictionaries
                        raw_payload = msg.value.decode("utf-8")
                        data = json.loads(raw_payload)
                        
                        # Validate the incoming structural format and map key names from Gateway telemetry format
                        ts = None
                        if "timestamp" in data:
                            ts_str = data["timestamp"]
                            if ts_str.endswith("Z"):
                                ts_str = ts_str[:-1] + "+00:00"
                            ts = datetime.datetime.fromisoformat(ts_str)
                        elif "timestamp_epoch" in data:
                            ts = datetime.datetime.fromtimestamp(data["timestamp_epoch"], tz=datetime.timezone.utc)
                        else:
                            ts = datetime.datetime.now(datetime.timezone.utc)

                        http_status = data.get("http_status") or data.get("status_code")
                        route_id = data.get("route_id") or data.get("proxy_path")

                        parsed_record = (
                            ts,
                            data["tenant_id"],
                            route_id,
                            int(http_status),
                            int(data["latency_ms"])
                        )
                        current_batch.append(parsed_record)
                        
                    except (json.JSONDecodeError, KeyError, ValueError) as parse_err:
                        # Isolate corrupted or malformed payloads and route them to the Dead Letter Queue
                        logger.error(f"Malformed metric detected. Routing payload to Dead Letter Queue: {str(parse_err)}")
                        await dlq_producer.send_and_wait(
                            DLQ_TOPIC, 
                            value=msg.value, 
                            key=b"corrupted_payload_error"
                        )
            
            # Execute batch insertion step once the threshold is met
            if current_batch:
                async with db_pool.acquire() as conn:
                    async with conn.transaction():
                        await conn.executemany("""
                            INSERT INTO tenant_metrics (timestamp, tenant_id, route_id, http_status, latency_ms)
                            VALUES ($1, $2, $3, $4, $5)
                        """, current_batch)
                
                logger.info(f"Successfully batch-persisted {len(current_batch)} usage logs to TimescaleDB.")
                # Commit queue processing status back to Kafka after a successful write operation
                await consumer.commit()
                current_batch.clear()
                
    finally:
        await consumer.stop()
        await dlq_producer.stop()
        await db_pool.close()

if __name__ == "__main__":
    asyncio.run(start_consumer_pipeline())