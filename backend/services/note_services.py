from sqlalchemy.orm import Session
from models.note_model import Note
from schemas.note_schema import NoteBase

# Service functions for note operations

# Create a new note
def create_note(db: Session, note_data: NoteBase):
    # Here Note is the SQLAlchemy model and NoteBase is the Pydantic model for request validation
    note = Note(
        title=note_data.title,
        content=note_data.content
    )
    # Add the new note to the database session, commit the transaction, and refresh the instance to get the generated ID and timestamp
    db.add(note)
    db.commit()
    db.refresh(note)
    return note

# Get all notes
def get_all_notes(db: Session):
    # This function retrieves all notes from the database and returns them as a list of Note objects
    return db.query(Note).all()