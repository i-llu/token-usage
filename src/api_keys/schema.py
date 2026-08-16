from pydantic import BaseModel
import uuid
from typing import Optional
from datetime import datetime

class ApiPostModel(BaseModel):
  uid:uuid.UUID
  name:Optional[str] = None


class APIKeyCreated(BaseModel):
  uid: uuid.UUID
  key_prefix: str
  name: Optional[str]
  raw_key: str
  created_at: datetime