
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from models.models import Case, User


async def list_cases(
    current_user: User,
    db: AsyncSession,
    limit: int = 100,
    offset: int = 0,
):
    case_filter = Case.assigned_user_id == current_user.id

    total = await db.scalar(
        select(func.count())
        .select_from(Case)
        .where(case_filter)
    )

    result = await db.execute(
        select(Case)
        .where(case_filter)
        .order_by(Case.created_at.desc())
        .offset(offset)
        .limit(limit)
    )

    cases = result.scalars().all()

    return {
        "total": total or 0,
        "items": [
            {
                "id": str(case.id),
                "case_number": case.case_number,
                "customer_id": str(case.customer_id) if case.customer_id else None,
                "order_id": str(case.order_id) if case.order_id else None,
                "title": case.title,
                "description": case.description,
                "summary": case.summary,
                "category": case.category.value,
                "status": case.status.value,
                "priority": case.priority.value,
                "resolution": case.resolution,
                "assigned_user_id": str(case.assigned_user_id),
                "created_at": case.created_at,
                "updated_at": case.updated_at,
                "closed_at": case.closed_at,
            }
            for case in cases
        ],
    }
