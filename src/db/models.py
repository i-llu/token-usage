from sqlmodel import SQLModel,Field,Column,Relationship
import uuid
import sqlalchemy.dialects.postgresql as pg
from datetime import datetime
from typing import List,Optional
from sqlalchemy import ForeignKey

class User(SQLModel,table=True):
  __tablename__="users"

  uid: uuid.UUID = Field(
    sa_column=Column(
      pg.UUID,
      nullable=False,
      primary_key=True,
      default=uuid.uuid4
    )
  )

  email:str = Field(unique=True,index=True)
  password_hash:str = Field(exclude=True)
  created_at:datetime = Field(sa_column=Column(pg.TIMESTAMP,default=datetime.now()))

  api_keys: List["APIKey"] = Relationship(
    back_populates="owner",
    sa_relationship_kwargs={"lazy": "selectin", "cascade": "all, delete-orphan"}
  )

  def __repr__(self) -> str:
    return f'<User {self.email}>'


class Plan(SQLModel,table=True):
  __tablename__="plans"

  uid: uuid.UUID = Field(
    sa_column=Column(
      pg.UUID,
      nullable=False,
      primary_key=True,
      default=uuid.uuid4
    )
  )

  name:str = Field(unique=True)
  request_per_minute:int
  request_per_day:int

  api_keys: List["APIKey"] = Relationship(
    back_populates="plan",
    sa_relationship_kwargs={
        "lazy": "selectin",
        "cascade": "all, delete-orphan"
    }
  )

  def __repr__(self) -> str:
    return f'<Plan {self.name}>'


class APIKey(SQLModel,table=True):
  __tablename__="api_keys"

  uid: uuid.UUID = Field(
    sa_column=Column(
        pg.UUID,
        nullable=False,
        primary_key=True,
        default=uuid.uuid4
    )
  )

  key_hash:str = Field(unique=True,index=True,exclude=True)
  key_prefix:str
  name:Optional[str] = Field(default=None)

  user_uid:uuid.UUID = Field(
    sa_column=Column(
      pg.UUID,
      ForeignKey("users.uid",ondelete="CASCADE"),
      nullable=False
    )
  )

  plan_uid:uuid.UUID = Field(
    sa_column=Column(
      pg.UUID,
      ForeignKey("plans.uid"),
      nullable=False
    )
  )

  is_active:bool = Field(default=True,nullable=False)
  create_at:datetime = Field(sa_column=Column(pg.TIMESTAMP,default=datetime.now()))
  last_used_at:Optional[datetime] = Field(sa_column=Column(pg.TIMESTAMP(timezone=True),nullable=True))

  owner:"User" = Relationship(
    back_populates="api_keys",
    sa_relationship_kwargs={"lazy":"selectin"}
  )

  plan: "Plan" = Relationship(
    back_populates="api_keys",
    sa_relationship_kwargs={
        "lazy": "selectin"
    }
  )

  usage_logs:List["UsageLog"] = Relationship(
    back_populates="api_key",
    sa_relationship_kwargs={"lazy": "selectin", "cascade": "all, delete-orphan"}
  )

  def __repr__(self) -> str:
    return f'<APIKey {self.key_prefix}>'


class UsageLog(SQLModel,table=True):
  __tablename__="usage_logs"

  uid: uuid.UUID = Field(
    sa_column=Column(
      pg.UUID,
      nullable=False,
      primary_key=True,
      default=uuid.uuid4
    )
  )
  api_key_uid:uuid.UUID = Field(
    sa_column=Column(pg.UUID,ForeignKey("api_keys.uid",ondelete="CASCADE"),nullable=False)
  )
  endpoint:str
  status_code:int
  timestamp:datetime = Field(sa_column=Column(pg.TIMESTAMP(timezone=True),default=datetime.now))

  api_key: "APIKey" = Relationship(
    back_populates="usage_logs",
    sa_relationship_kwargs={"lazy": "selectin"}
  )

  def __repr__(self) -> str:
    return f'<UsageLog {self.endpoint} - {self.status_code}>'