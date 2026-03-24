import redis
import json
import os

REDIS_HOST = os.getenv("REDIS_HOST", "redis")  # 👈 IMPORTANT

cache = redis.Redis(host=REDIS_HOST, port=6379, db=0, decode_responses=True)

def get_cache(key):
    data = cache.get(key)
    if data:
        return json.loads(data)
    return None

def set_cache(key, value):
    cache.set(key, json.dumps(value))

def delete_cache(key):
    cache.delete(key)