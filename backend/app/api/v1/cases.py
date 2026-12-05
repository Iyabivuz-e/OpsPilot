
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from services.cases.get_cases import list_cases
from database.db import get_db
from helpers.current_logged import get_current_user
from models.models import User


router = APIRouter(prefix="/api/v1/cases")


@router.get("/")
async def get_all_cases(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await list_cases(current_user=current_user, db=db)