import secrets
import hashlib
from datetime import datetime,timezone

def generate_api_key() -> tuple[str, str, str]:
    secret = secrets.token_urlsafe(32)
    raw_key = f"sk_live_{secret}"
    key_hash = hashlib.sha256(raw_key.encode()).hexdigest()
    key_prefix = raw_key[:12] + "..."
    return raw_key, key_hash, key_prefix

def hash_api_key(raw_key:str) -> str:
    return hashlib.sha256(raw_key.encode()).hexdigest()

async def check_limit(redis,api_key_uid:str,limit:int):
    current_time = datetime.now(timezone.utc).strftime("%Y-%m-%d-%H-%M")
    key = f"ratelimit:{api_key_uid}:{current_time}"

    count = await redis.incr(key)

    if count == 1:
        await redis.expire(key,60)

    if count > limit:
        return False, count

    return True, count