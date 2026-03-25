from pydantic import BaseModel
from datetime import datetime

# Define Pydantic models for request validation
class NoteBase(BaseModel):
    title: str
    content: str

# Response model for returning note data
class NoteResponse(NoteBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True