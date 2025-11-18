from pydantic import BaseModel
from typing import Optional, Dict
from datetime import datetime
from uuid import UUID


class ABTestResponse(BaseModel):
    id: UUID
    channel_id: UUID
    persona_id: Optional[UUID]
    test_type: Optional[str]
    hypothesis: Optional[str]
    variant_a: Optional[Dict[str, any]]
    variant_b: Optional[Dict[str, any]]
    primary_metric: Optional[str]
    expected_lift_percentage: Optional[float]
    status: str
    result_summary: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class ABTestUpdate(BaseModel):
    status: Optional[str] = None
    result_summary: Optional[str] = None
