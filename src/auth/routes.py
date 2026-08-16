from fastapi import APIRouter,Depends
from .service import AuthService
from .schema import AuthResponse,Register
from sqlmodel.ext.asyncio.session import AsyncSession
from src.db.main import get_session

auth_router = APIRouter()
auth_service = AuthService()

@auth_router.post("/register",response_model=AuthResponse,status_code=200)
async def register(user_data:Register,session:AsyncSession = Depends(get_session)):
  return await auth_service.register(user_data,session)