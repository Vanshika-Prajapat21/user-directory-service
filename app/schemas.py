from datetime import datetime
from typing import Optional
from app.models import User

import strawberry
import enum

@strawberry.enum
class UserRole(str, enum.Enum):
    ADMIN = "ADMIN"
    MANAGER = "MANAGER"
    DEVELOPER = "DEVELOPER"
    VIEWER = "VIEWER"


@strawberry.type
class UserType:
    id: int
    full_name: str
    email: str
    role: UserRole
    department: str
    bio: Optional[str]
    avatar_url: Optional[str]
    is_active: bool
    manager_id: Optional[int]
    created_at: datetime
    updated_at: datetime



    @strawberry.field
    async def manager(self, info: strawberry.Info) -> Optional["UserType"]:
        if self.manager_id is None:
            return None

        manager = await info.context["manager_loader"].load(
            self.manager_id
        )

        if manager is None:
            return None

        return convert_user(
            manager,
            info.context["user_id"],
            info.context["user_role"]
        )

    @strawberry.field
    async def direct_reports(self, info: strawberry.Info) -> list["UserType"]:
        reports = await info.context["direct_reports_loader"].load(
            self.id
        )

        return [
            convert_user(
                user,
                info.context["user_id"],
                info.context["user_role"]
            )
            for user in reports
        ]



@strawberry.input
class CreateUserInput:
    full_name: str
    email: str
    role: UserRole
    department: str
    bio: Optional[str] = None
    avatar_url: Optional[str] = None
    manager_id: Optional[int] = None


@strawberry.input
class UserFilter:
    department: Optional[str] = None
    role: Optional[UserRole] = None
    is_active: Optional[bool] = None
    full_name: Optional[str] = None


def convert_user(user, viewer_id, viewer_role) -> UserType:
    is_admin = (viewer_role or "").upper() == "ADMIN"
    is_owner = str(user.id) == str(viewer_id)

    return UserType(
        id=user.id,
        full_name=user.full_name,
        email=user.email if (is_admin or is_owner) else "********",
        role=UserRole(user.role.value),
        department=user.department,
        bio=user.bio,
        avatar_url=user.avatar_url,
        is_active=user.is_active,
        manager_id=user.manager_id,
        created_at=user.created_at,
        updated_at=user.updated_at
    )
