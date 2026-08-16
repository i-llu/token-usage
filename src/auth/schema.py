from pydantic import BaseModel,Field
import uuid
from datetime import datetime


class Register(BaseModel):
  email:str
  password:str

class AuthResponse(BaseModel):
  uid:uuid.UUID
  email:str
  password_hash:str =Field(exclude=True)
  created_at:datetime