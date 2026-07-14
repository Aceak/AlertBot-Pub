# utils/cache.py
import json
import redis
from typing import Tuple
from config import REDIS_HOST, REDIS_PORT, REDIS_PASSWORD, REDIS_DB


class Cache:
    def __init__(self):
        self._redis = redis.Redis(
            host=REDIS_HOST,
            port=REDIS_PORT,
            password=REDIS_PASSWORD,
            db=REDIS_DB,
            decode_responses=True,
            socket_timeout=None,
            socket_connect_timeout=5,
            retry_on_timeout=True, 
        )
        try: 
            self._redis.ping()
        except redis.ConnectionError:
            raise ConnectionError("无法连接到 Redis 服务器")
        
    def set(self, key: str, value: str, ex: int = None):
        self._redis.set(key, value, ex=ex)
        
    def get(self, key: str) -> str | None:
        return self._redis.get(key)
    
    def delete(self, key: str):
        self._redis.delete(key)
        
    def has(self, key: str) -> bool:
        return self._redis.exists(key)
    
    def set_json(self, key: str, value: dict, ex: int = None):
        self._redis.set(key, json.dumps(value), ex=ex)
        
    def get_json(self, key: str) -> dict | None:
        data = self._redis.get(key)
        if data:
            try:
                return json.loads(data)
            except json.JSONDecodeError:
                return None
        return None

    def rpush(self, key: str, value: str):
        self._redis.rpush(key, value)

    def lpop(self, key: str) -> str | None:
        return self._redis.lpop(key)

    def llen(self, key: str) -> int:
        return self._redis.llen(key)

    def lrange(self, key: str, start: int, end: int) -> list:
        return self._redis.lrange(key, start, end)
    
def redis_status():
    try:
        client = redis.Redis(
            host=REDIS_HOST,
            port=REDIS_PORT,
            password=REDIS_PASSWORD,
            db=REDIS_DB,
            decode_responses=True,
            socket_timeout=5,
        )
        client.ping()
        return True
    except redis.ConnectionError:
        return False
    
rediscli = Cache()

def enqueue_task(data: dict, task_type: str) -> Tuple[bool, str]:
    try:
        task = {
            "type": task_type,
            "data": data
        }

        rediscli.rpush("alertbot:queue", json.dumps(task))
        return True, "" 

    except KeyError as e:
        missing = e.args[0]
        return False, f"Missing required field: '{missing}'"

    except (TypeError, ValueError) as e:
        return False, f"Task serialization error: {e}", False

    except Exception as e:
        return False, f"Redis push failed: {e}", False