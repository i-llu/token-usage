from fastapi import APIRouter,Depends,Header,Request
from .service import ApiService
from .schema import ApiPostModel,APIKeyCreated
from sqlmodel.ext.asyncio.session import AsyncSession
from src.db.main import get_session
from src.db.redis import get_redis

api_router = APIRouter()
api_service = ApiService()

@api_router.post("/api_create",response_model=APIKeyCreated,status_code=201)
async def create_api_key(api_data:ApiPostModel,session:AsyncSession = Depends(get_session)):
  return await api_service.create_api_key(api_data,session)

@api_router.get("/use_token")
async def use_token_incr(request:Request,x_api_key:str = Header(...),redis = Depends(get_redis),session:AsyncSession = Depends(get_session)):
  return await api_service.verify_api_key(x_api_key,redis,session,request.url.path)


@api_router.get("/usage")
async def get_api_usage(x_api_key:str = Header(...),redis = Depends(get_redis),session:AsyncSession = Depends(get_session)):
  return await api_service.get_api_usage(x_api_key,redis,session)