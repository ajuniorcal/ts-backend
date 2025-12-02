import os
import json
from redis import Redis
from dotenv import load_dotenv

load_dotenv()

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
QUEUE_NAME = os.getenv("REDIS_QUEUE_NAME", "product_operations")
DEAD_LETTER_QUEUE = QUEUE_NAME + "_dead"

redis_client = Redis.from_url(REDIS_URL, decode_responses=True)


def enqueue_operation(operation: str, data: dict) -> None:
    message = {
        "operation": operation,
        "data": data,
        "attempts": 0,
    }
    redis_client.rpush(QUEUE_NAME, json.dumps(message))


def blocking_pop_operation(timeout: int = 0):
    result = redis_client.blpop(QUEUE_NAME, timeout=timeout)
    if result is None:
        return None
    _, raw_message = result
    return json.loads(raw_message)


def requeue_operation(message: dict) -> None:
    redis_client.lpush(QUEUE_NAME, json.dumps(message))


def send_to_dead_letter(message: dict) -> None:
    redis_client.rpush(DEAD_LETTER_QUEUE, json.dumps(message))
