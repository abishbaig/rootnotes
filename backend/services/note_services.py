from sqlalchemy.orm import Session
from models.note_model import Note
from schemas.note_schema import NoteBase, NoteUpdate

# Service functions for note operations

# Create a new note
def create_note(db: Session, note_data: NoteBase, user_id: int):
    # Here Note is the SQLAlchemy model and NoteBase is the Pydantic model for request validation
    note = Note(
        title=note_data.title,
        content=note_data.content,
        user_id=user_id
    )
    # Add the new note to the database session, commit the transaction, and refresh the instance to get the generated ID and timestamp
    db.add(note)
    db.commit()
    db.refresh(note)
    return note

# Get all notes
def get_all_notes(db: Session, user_id: int):
    # This function retrieves all notes from the database and returns them as a list of Note objects
    return db.query(Note).filter(Note.user_id == user_id).all()

# Get a note by ID
def get_note_by_id(db: Session, note_id: int, user_id: int):
    # This function retrieves a single note by its ID. It returns the Note object if found, or None if not found.
    return db.query(Note).filter(Note.id == note_id, Note.user_id == user_id).first()

# Update an existing note
def update_note(db: Session, note_id: int, note_data: NoteUpdate, user_id: int):
    # This function updates an existing note with new data. It first retrieves the note by ID, then updates its title and content if the note exists, and finally commits the changes to the database.
    note = get_note_by_id(db, note_id, user_id)
    if note:
        note.title = note_data.title
        note.content = note_data.content
        db.commit()
        db.refresh(note)
    return note

# Delete a note by ID
def delete_note(db: Session, note_id: int, user_id: int):
    # This function deletes a note by its ID. It first retrieves the note, then deletes it from the database if it exists, and finally commits the transaction.
    note = get_note_by_id(db, note_id, user_id)
    if note:
        db.delete(note)
        db.commit()
        return True
    return False