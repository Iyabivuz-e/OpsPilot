from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, Depends
# from helpers.current_logged import get_current_user
from models.models import Payment
from database.db import get_db
from uuid import UUID
from sqlalchemy import select


# Get all payments for the specified customer
async def get_customer_payments(
    customer_id: UUID,
    db: AsyncSession,
    offset: int = 0,
    limit: int = 10,
) -> list[Payment]:
    """
    Get all payments for the specified customer.
    """
    
    # if not customer:
    #     raise HTTPException(status_code=401, detail="Customer not authenticated")
    
    try:
        stmt = select(Payment).where(
            Payment.customer_id == customer_id
            ).offset(offset).limit(limit)
        
        payments = await db.execute(stmt)
        payments = payments.scalars().all()
        
        if not payments:
            raise HTTPException(status_code=404, detail="No payments found for this customer")  
                
        return payments
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))



# Get the payment by order ID for the specified customer    
async def get_payment_for_order(
    order_id: str,
    customer_id: UUID,
    db: AsyncSession,
) -> Payment:
    
    """Get a specific order by ID for the current customer."""
    
    # if not customer:
    #     raise HTTPException(status_code=401, detail="Customer not authenticated")

    try:
        stmt = select(Payment).where(
            Payment.order_id == order_id,
            Payment.customer_id == customer_id
        )
        order_payment = await db.execute(stmt)
        order_payment = order_payment.scalar_one_or_none()

        if not order_payment:
            raise HTTPException(status_code=404, detail="Payment for this order not found")

        return order_payment
    
    except Exception:
        raise 
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))