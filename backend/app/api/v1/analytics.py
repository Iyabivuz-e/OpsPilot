
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import Date, cast, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from database.db import get_db
from helpers.current_logged import get_current_user
from models.models import Order, Payment, Refund, User

router = APIRouter(
    prefix="/api/v1/analytics",
    tags=["analytics"],
)


async def grouped_status_counts(db, model):
    result = await db.execute(
        select(
            func.upper(model.status),
            func.count(),
        )
        .group_by(func.upper(model.status))
        .order_by(func.upper(model.status))
    )

    return [
        {"status": status or "UNKNOWN", "count": count}
        for status, count in result.all()
    ]


@router.get("/summary")
async def analytics_summary(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    orders_total = await db.scalar(
        select(func.count()).select_from(Order)
    )

    payments_total = await db.scalar(
        select(func.count()).select_from(Payment)
    )

    refunds_total = await db.scalar(
        select(func.count()).select_from(Refund)
    )

    today = datetime.now(timezone.utc).date()
    start_date = today - timedelta(days=6)

    start_datetime = datetime.combine(
        start_date,
        datetime.min.time(),
        tzinfo=timezone.utc,
    )

    daily_result = await db.execute(
        select(
            cast(Order.created_at, Date),
            func.count(),
        )
        .where(Order.created_at >= start_datetime)
        .group_by(cast(Order.created_at, Date))
        .order_by(cast(Order.created_at, Date))
    )

    daily_counts = {
        str(day): count
        for day, count in daily_result.all()
    }

    orders_by_day = [
        {
            "date": str(start_date + timedelta(days=index)),
            "orders": daily_counts.get(
                str(start_date + timedelta(days=index)), 0
            ),
        }
        for index in range(7)
    ]

    return {
        "totals": {
            "orders": orders_total or 0,
            "payments": payments_total or 0,
            "refunds": refunds_total or 0,
        },
        "orders_by_status": await grouped_status_counts(db, Order),
        "payments_by_status": await grouped_status_counts(db, Payment),
        "refunds_by_status": await grouped_status_counts(db, Refund),
        "orders_by_day": orders_by_day,
        "as_of": datetime.now(timezone.utc).isoformat(),
    }
