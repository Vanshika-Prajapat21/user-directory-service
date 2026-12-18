
from collections import defaultdict

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from strawberry.dataloader import DataLoader

from app.models import User


def create_dataloaders(db: AsyncSession):

    # Load managers in one batch
    async def load_managers(user_ids: list[int]):
        result = await db.execute(
            select(User).where(User.id.in_(user_ids))
        )

        users = result.scalars().all()
        users_by_id = {user.id: user for user in users}

        return [users_by_id.get(user_id) for user_id in user_ids]

    # Load direct reports in one batch
    async def load_direct_reports(manager_ids: list[int]):
        result = await db.execute(
            select(User).where(User.manager_id.in_(manager_ids))
        )

        users = result.scalars().all()
        reports_by_manager = defaultdict(list)

        for user in users:
            reports_by_manager[user.manager_id].append(user)

        return [
            reports_by_manager.get(manager_id, [])
            for manager_id in manager_ids
        ]

    return {
        "manager_loader": DataLoader(load_fn=load_managers),
        "direct_reports_loader": DataLoader(
            load_fn=load_direct_reports
        )
    }
