from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, Depends
# from helpers.current_logged import get_current_user
from models.models import Refund, Order, Customer
from database.db import get_db
from uuid import UUID
from sqlalchemy import select


async def create_refund():
    """
    Create a new refund.
    """
    pass


# # Get all refunds for the specified customer
# async def get_refunds_for_customer(
#     order_id: UUID,
#     db: AsyncSession,
#     offset: int = 0,
#     limit: int = 10,
# ) -> list[Refund]:
#     """
#     Get all refunds for the specified customer.
#     """
    
#     try:
#         refunds = select(Refund).where(
#             Refund.order_id == order_id
#             ).offset(offset).limit(limit)
        
#         refunds = await db.execute(refunds)
#         refunds = refunds.scalars().all()

#         if not refunds:
#             raise HTTPException(status_code=404, detail="No refunds found for this customer")  
        
#         return refunds
    
#     except Exception:
#         raise 
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))


# Get the refund by order ID for the specified customer
async def get_refund_by_order_id(
    order_id: UUID,
    # customer_id: UUID,
    db: AsyncSession,
) -> Refund:
    """
    Get a specific refund by order ID for the current customer.
    """
    
    try:
        stmt = select(Refund).where(
            Refund.order_id == order_id,
            # Refund.customer_id == customer_id
        )

        refund = await db.execute(stmt)
        refund = refund.scalars().all()
        
        if not refund:
            raise HTTPException(status_code=404, detail="Refund for this order not found")

        return refund
    
    except Exception:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
    
async def create_refund(order: Order, customer: Customer):
    pass
    
def check_refund_eligibility(order: Order, customer: Customer, request_amount: float) -> dict:
    """
    Check if a refund is eligible for the specified order and customer.
    """
    pass