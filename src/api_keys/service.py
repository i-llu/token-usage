from .schema import ApiPostModel,APIKeyCreated
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from src.db.models import User,Plan,APIKey,UsageLog
from fastapi import HTTPException,status
from .utils import generate_api_key,hash_api_key,check_limit
from datetime import datetime,timezone

class ApiService:

  async def create_api_key(self,api_data:ApiPostModel,session:AsyncSession):

    try:
      stmt = select(User).where(User.uid == api_data.uid)
      res = await session.exec(stmt)
      user = res.first()

      if user is None:
        raise HTTPException(status_code=403,detail="The user with this uid not found")

      stmt = select(Plan).where(Plan.name == "free")
      res = await session.exec(stmt)
      plan = res.first()

      if plan is None:
        raise HTTPException(status_code=404,detail="Plan not found")

      raw_key, key_hash, key_prefix = generate_api_key()

      new_key = APIKey(
        key_hash=key_hash,
        key_prefix=key_prefix,
        name=api_data.name,
        user_uid=user.uid,
        plan_uid=plan.uid,
      )

      session.add(new_key)
      await session.commit()
      await session.refresh(new_key)

      return APIKeyCreated(
          uid=new_key.uid,
          key_prefix=new_key.key_prefix,
          name=new_key.name,
          raw_key=raw_key,
          created_at=new_key.create_at,
      )

    except HTTPException:
      raise

    except Exception as e:
      print("API KEY ERROR:", repr(e))
      await session.rollback()
      raise

  async def get_api_record_limit(self,raw_key:str,session:AsyncSession):
    try:
      key_hash = hash_api_key(raw_key)

      stmt = select(APIKey).where(APIKey.key_hash == key_hash,APIKey.is_active == True)
      res = await session.exec(stmt)
      api_key_record = res.first()

      if api_key_record is None:
        raise HTTPException(status_code=401, detail="Invalid or inactive API key")

      limit = api_key_record.plan.request_per_minute

      return api_key_record, limit

    except HTTPException:
      raise

    except Exception as e:
      print("GET RECORD LIMIT ERROR:", repr(e))
      await session.rollback()
      raise

  async def log_usage(self,session: AsyncSession, api_key_uid, endpoint: str, status_code: int):
    try:
      log_entry = UsageLog(
        api_key_uid=api_key_uid,
        endpoint=endpoint,
        status_code=status_code,
      )
      session.add(log_entry)
      await session.commit()

    except HTTPException:
      raise

    except Exception as e:
      print("LOG USAGE ERROR:", repr(e))
      await session.rollback()
      raise

  async def verify_api_key(self,raw_key:str,redis,session:AsyncSession,endpoint:str):
    try:
      api_key_record , limit = await self.get_api_record_limit(raw_key,session)

      allowed,count = await check_limit(redis,str(api_key_record.uid),limit)

      if not allowed:
        raise HTTPException(
          status_code=status.HTTP_429_TOO_MANY_REQUESTS,
          detail=f"Rate limit exceeded {count}",
          headers={"Retry-After": "60"}
        )

      await self.log_usage(session, api_key_record.uid, endpoint, 200)
      return api_key_record

    except HTTPException:
      raise

    except Exception as e:
      print("VERIFY API KEY ERROR:", repr(e))
      await session.rollback()
      raise

  async def get_api_usage(self,raw_key:str,redis,session:AsyncSession):
    try:
      api_key_record , limit = await self.get_api_record_limit(raw_key,session)

      current_minute = datetime.now(timezone.utc).strftime("%Y-%m-%d-%H-%M")
      redis_key = f"ratelimit:{api_key_record.uid}:{current_minute}"

      current = await redis.get(redis_key)
      used = int(current) if current is not None else 0

      return {
        "used": used,
        "limit": limit,
        "remaining": max(limit - used, 0)
      }

    except HTTPException:
      raise

    except Exception as e:
      print("GET API USAGE ERROR:", repr(e))
      await session.rollback()
      raise