from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class OrderModel(BaseModel):
    id: Optional[str] = Field(alias="_id")
    agent_id: str
    order_date: str
    order_time: str
    party_size: int
    created_at: datetime = Field(default_factory=datetime.utcnow)
