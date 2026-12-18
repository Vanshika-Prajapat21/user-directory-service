from datetime import datetime, timezone
import enum

from sqlalchemy import (
    Integer,
    String,
    Boolean,
    DateTime,
    ForeignKey,
    Enum
)
from sqlalchemy import Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


# User role enumeration
class UserRole(str, enum.Enum):
    ADMIN = "ADMIN"
    MANAGER = "MANAGER"
    DEVELOPER = "DEVELOPER"
    VIEWER = "VIEWER"


# User database model
class User(Base):
    __tablename__ = "users"

    # 1. User ID
    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    # 2. Full name
    full_name: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    # 3. Email
    email: Mapped[str] = mapped_column(
        String(150), unique=True, nullable=False, index=True
    )

    # 4. Role
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, name="user_role"),
        default=UserRole.VIEWER,
        nullable=False
    )

    # 5. Department
    department: Mapped[str] = mapped_column(
    String(50), nullable=False, index=True
)

    # 6. Bio
    bio: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    # 7. Avatar URL
    avatar_url: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )

    # 8. Active status
    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False
    )

    # 9. Manager ID (self-referencing foreign key)
    manager_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"), nullable=True
    )

    # 10. Created timestamp
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # 11. Updated timestamp
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Manager relationship
    manager: Mapped["User | None"] = relationship(
        "User",
        remote_side="User.id",
        back_populates="direct_reports"
    )

    # Direct reports relationship
    direct_reports: Mapped[list["User"]] = relationship(
        "User",
        back_populates="manager"
    )
