import strawberry

from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from app.models import User, UserRole as DBUserRole
from app.schemas import (
    UserType, UserFilter, UserRole, CreateUserInput, convert_user
)


def get_db_role(role: UserRole) -> DBUserRole:
    return DBUserRole(role.value)



@strawberry.type
class Query:

    @strawberry.field
    async def user(
        self,
        info: strawberry.Info,
        id: int
    ) -> Optional[UserType]:

        db: AsyncSession = info.context["db"]

        result = await db.execute(
            select(User).where(User.id == id)
        )

        user = result.scalar_one_or_none()

        if user is None:
            return None

        return convert_user(
            user,
            info.context["user_id"],
            info.context["user_role"]
        )

    @strawberry.field
    async def users(
        self,
        info: strawberry.Info,
        filter: Optional[UserFilter] = None,
        limit: int = 10,
        offset: int = 0
    ) -> list[UserType]:

        db: AsyncSession = info.context["db"]

        query = select(User)

        if filter:
            if filter.department:
                query = query.where(
                    User.department == filter.department
                )

            if filter.role:
                query = query.where(
                    User.role == get_db_role(filter.role)
                )

            if filter.is_active is not None:
                query = query.where(
                    User.is_active == filter.is_active
                )

            if filter.full_name:
                query = query.where(
                    User.full_name.ilike(
                        f"%{filter.full_name}%"
                    )
                )

        query = query.limit(min(max(limit, 1), 100))
        query = query.offset(max(offset, 0))

        result = await db.execute(query)
        users = result.scalars().all()

        return [
            convert_user(
                user,
                info.context["user_id"],
                info.context["user_role"]
            )
            for user in users
        ]


@strawberry.type
class Mutation:

    # Create a new user
    @strawberry.mutation
    async def create_user(
        self,
        info: strawberry.Info,
        input: CreateUserInput
    ) -> UserType:

        db: AsyncSession = info.context["db"]

        user = User(
            full_name=input.full_name,
            email=input.email,
            role=get_db_role(input.role),
            department=input.department,
            bio=input.bio,
            avatar_url=input.avatar_url,
            manager_id=input.manager_id
        )

        db.add(user)

        try:
            await db.commit()
            await db.refresh(user)
        except IntegrityError:
            await db.rollback()
            raise Exception("Email already exists or manager ID is invalid.")

        return convert_user(
            user,
            info.context["user_id"],
            info.context["user_role"]
        )

    # Update own profile
    @strawberry.mutation
    async def update_my_profile(
        self,
        info: strawberry.Info,
        bio: Optional[str] = None,
        avatar_url: Optional[str] = None
    ) -> UserType:

        db: AsyncSession = info.context["db"]
        user_id = info.context["user_id"]

        if not user_id:
            raise Exception("User ID header is required.")

        result = await db.execute(
            select(User).where(User.id == int(user_id))
        )

        user = result.scalar_one_or_none()

        if user is None:
            raise Exception("User not found.")

        if bio is not None:
            user.bio = bio

        if avatar_url is not None:
            user.avatar_url = avatar_url

        await db.commit()
        await db.refresh(user)

        return convert_user(
            user,
            user_id,
            info.context["user_role"]
        )

    # Deactivate user (ADMIN only)
    @strawberry.mutation
    async def deactivate_user(
        self,
        info: strawberry.Info,
        user_id: int
    ) -> UserType:

        if (info.context["user_role"] or "").upper() != "ADMIN":
            raise Exception("Only ADMIN can deactivate users.")

        db: AsyncSession = info.context["db"]

        result = await db.execute(
            select(User).where(User.id == user_id)
        )

        user = result.scalar_one_or_none()

        if user is None:
            raise Exception("User not found.")

        user.is_active = False

        await db.commit()
        await db.refresh(user)

        return convert_user(
    user,
    info.context["user_id"],
    info.context["user_role"]
)