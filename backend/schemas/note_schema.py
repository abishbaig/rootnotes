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
    updated_at: datetime

    class Config:
        from_attributes = True

# Model for updating a note, currently the same as NoteBase but can be extended in the future if needed
class NoteUpdate(NoteBase):
    pass