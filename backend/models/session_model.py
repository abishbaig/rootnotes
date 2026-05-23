from typing import TYPE_CHECKING

from core.database import Base
from sqlalchemy import Boolean, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship, Mapped, mapped_column
from datetime import datetime, timezone

# Used TYPE_CHECKING to avoid circular imports between the auth_model and session_model, allowing us to reference the User model in the Sessions model without causing import errors. This is a common technique in Python to handle circular dependencies while still maintaining type hints for better code readability and development experience.
if TYPE_CHECKING:
    from .auth_model import User


# Define the Session model to manage user sessions and refresh tokens
class Sessions(Base):
    __tablename__ = "sessions"

    # Unique identifier for each session
    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True, autoincrement=True
    )

    # Foreign key to associate sessions with a user
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=False
    )

    # Store the refresh token for the session
    refresh_token: Mapped[str] = mapped_column(String, nullable=True)

    # Token reuse detection field to indicate if the refresh token has been compromised
    token_compromised: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )

    # Optional field to store device information for the session
    device_info: Mapped[str] = mapped_column(String, nullable=True)

    # Timestamp for when the session was created
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now(timezone.utc), nullable=False
    )

    # Timestamp for when the session was last updated
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now(timezone.utc),
        onupdate=datetime.now(timezone.utc),
        nullable=False,
    )

    # Define a relationship to the User model, allowing us to access the user associated with a session through the session.user attribute. The back_populates parameter is used to specify the corresponding relationship in the User model, enabling bidirectional access between sessions and their associated users.
    # It creates a Pythonic Link between the Session and User models, allowing us to easily navigate from a session to its associated user and vice versa. This is particularly useful for managing user authentication and session management in the application.
    user: Mapped["User"] = relationship("User", back_populates="sessions")
