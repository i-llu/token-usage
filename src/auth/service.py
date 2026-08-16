from .schema import Register
from src.db.models import User
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from fastapi.exceptions import HTTPException
from fastapi import status
from .utils import generate_hash_password

class AuthService:

  async def is_exists(self,email:str,session:AsyncSession):
    try:

      stmt = select(User).where(User.email == email)
      res = await session.exec(stmt)
      user = res.first()

      return user

    except Exception as e:
      print("REGISTER ERROR:", repr(e))
      raise

  async def register(self,user_data:Register,session:AsyncSession):
    try:

      email = user_data.email

      is_exists = await self.is_exists(email,session)

      if is_exists:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="The user already exists")

      user_data_dict = user_data.model_dump()
      new_user = User(
        **user_data_dict
      )

      new_user.password_hash = generate_hash_password(user_data_dict["password"])

      session.add(new_user)
      await session.commit()

      return new_user

    except Exception as e:
      print("REGISTER ERROR:", repr(e))
      raise
