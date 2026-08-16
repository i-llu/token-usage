import redis.asyncio as redis
from src.config import Config

redis_client = redis.StrictRedis(
    host=Config.REDIS_HOST,
    port=Config.REDIS_PORT,
    db=0,
    decode_responses=True
)

async def get_redis() -> redis.Redis:
    return redis_client