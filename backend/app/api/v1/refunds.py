from uuid import UUID
from fastapi import APIRouter, Depends
from database.db import get_db
# from services.refunds.refunds import get_refund_by_order_id, get_refunds_for_customer
from services.refunds.refunds import get_refund_by_order_id
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession



# class RefundResponse(BaseModel):
#     pass


router = APIRouter(prefix="/api/v1/refunds/customer")

# # get all refunds foa a customer
# @router.get("/{customer_id}",)
# async def get_refunds(customer_id: str, db: AsyncSession = Depends(get_db)):
#     return await get_refunds_for_customer(customer_id=customer_id, db=db)

# get a specific refund for a customer's order
@router.get("/{order_id}",)
async def get_refund_by_id(order_id: UUID, db: AsyncSession = Depends(get_db)):
    return await get_refund_by_order_id(order_id=order_id, db=db)


# @router.get("/eligibility",)
# async def get_refund_eligibility():
#     return service.get_refund_eligibility()


# @router.get("/{payment_id}")
# async def get_refunds(payment_id: str) -> RefundResponse:
#     return service.get_payment(payment_id)
