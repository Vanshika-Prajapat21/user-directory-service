
import asyncio
from sqlalchemy import select

from app.database import AsyncSessionLocal
from app.models import User, UserRole


async def seed_data():
    async with AsyncSessionLocal() as db:

        # Check whether seed manager already exists
        result = await db.execute(
            select(User).where(User.email == "seed.manager@example.com")
        )
        manager = result.scalar_one_or_none()

        # Create manager if not present
        if manager is None:
            manager = User(
                full_name="Seed Manager",
                email="seed.manager@example.com",
                role=UserRole.MANAGER,
                department="IT",
                bio="Sample manager"
            )
            db.add(manager)
            await db.flush()

        # Create three developers under this manager
        developers = [
            ("Seed Developer 1", "seed.dev1@example.com"),
            ("Seed Developer 2", "seed.dev2@example.com"),
            ("Seed Developer 3", "seed.dev3@example.com")
        ]

        for name, email in developers:
            result = await db.execute(
                select(User).where(User.email == email)
            )
            existing_user = result.scalar_one_or_none()

            if existing_user is None:
                developer = User(
                    full_name=name,
                    email=email,
                    role=UserRole.DEVELOPER,
                    department="IT",
                    manager_id=manager.id
                )
                db.add(developer)

        await db.commit()
        print("Seed data inserted successfully!")


if __name__ == "__main__":
    asyncio.run(seed_data())
