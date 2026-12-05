
from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.models.models import (
    CaseStatus,
    CasePriority,
    CaseCategory,
)


class CaseCreate(BaseModel):
    customer_id: Optional[UUID] = None
    order_id: Optional[UUID] = None

    title: str
    description: str
    summary: Optional[str] = None

    category: CaseCategory = CaseCategory.OTHER
    status: CaseStatus = CaseStatus.NEW
    priority: CasePriority = CasePriority.MEDIUM

    resolution: Optional[str] = None


class CaseUpdate(BaseModel):
    title: Optional[str] = None
    summary: Optional[str] = None
    category: Optional[CaseCategory] = None
    status: Optional[CaseStatus] = None
    priority: Optional[CasePriority] = None
    resolution: Optional[str] = None


class CaseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    case_number: str

    customer_id: Optional[UUID]
    order_id: Optional[UUID]

    title: str
    description: str
    summary: Optional[str]

    category: CaseCategory
    status: CaseStatus
    priority: CasePriority

    resolution: Optional[str]

    assigned_user_id: Optional[UUID]

    created_at: datetime
    updated_at: datetime
    closed_at: Optional[datetime]
