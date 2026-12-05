from datetime import datetime
from uuid import UUID
from fastapi import APIRouter, Depends
from database.db import get_db
from services.payments.payments import get_customer_payments, get_payment_for_order
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession



# class PaymentResponse(BaseModel):
#     id: UUID
#     payment_id: UUID
#     order_id: str
#     customer_id: UUID
#     amount: float
#     status: str
#     created_at: datetime
#     updated_at: datetime


router = APIRouter(prefix="/api/v1/payments/customer")


@router.get("/{customer_id}")
async def get_payments(customer_id: UUID, db: AsyncSession = Depends(get_db)):
    return await get_customer_payments(customer_id=customer_id, db=db)


@router.get("/{customer_id}/{order_id}")
async def get_payments(order_id: str, customer_id: UUID, db: AsyncSession = Depends(get_db)):
    return await get_payment_for_order(order_id=order_id, customer_id=customer_id, db=db)