from sqlalchemy import Integer, String, DateTime, VARCHAR
from datetime import datetime, timezone
from core.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING
from models.session_model import Sessions

if TYPE_CHECKING:
    from .note_model import Note


# Define the User model
class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True, autoincrement=True
    )
    name: Mapped[str] = mapped_column(VARCHAR(255), nullable=False)
    email: Mapped[str] = mapped_column(VARCHAR(191), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now(timezone.utc),
        onupdate=datetime.now(timezone.utc),
        nullable=False,
    )

    # Define a relationship to the Sessions model, allowing us to access a user's sessions through the user.sessions attribute. The back_populates parameter is used to specify the corresponding relationship in the Sessions model, enabling bidirectional access between users and their sessions.
    sessions: Mapped[list["Sessions"]] = relationship("Sessions", back_populates="user", cascade="all, delete")

    # Define a relationship to the Note model, allowing us to access a user's notes through the user.notes attribute. The back_populates parameter is used to specify the corresponding relationship in the Note model, enabling bidirectional access between users and their notes.
    notes: Mapped[list["Note"]] = relationship("Note", back_populates="user")
