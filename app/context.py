from fastapi import Request, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dataloaders import create_dataloaders


async def get_context(
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    loaders = create_dataloaders(db)

    return {
        "db": db,
        "user_id": request.headers.get("X-User-Id"),
        "user_role": request.headers.get("X-User-Role"),
        **loaders
    }
