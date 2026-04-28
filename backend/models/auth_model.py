from sqlalchemy import Integer, String, DateTime, VARCHAR, Boolean
from datetime import datetime, timezone
from core.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING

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

    # Add a refresh_token field to store the user's refresh token for authentication purposes
    refresh_token: Mapped[str] = mapped_column(String, nullable=True)

    # Token Reuse Detection Functionality Purpose Column
    token_compromised: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )

    # Define a relationship to the Note model, allowing us to access a user's notes through the user.notes attribute. The back_populates parameter is used to specify the corresponding relationship in the Note model, enabling bidirectional access between users and their notes.
    notes: Mapped[list["Note"]] = relationship("Note", back_populates="user")
