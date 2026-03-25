from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime, timezone
from core.database import Base

# Define the Note model
class Note(Base):
    __tablename__ = "notes"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(String, nullable=False)
    content = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.now(timezone.utc))