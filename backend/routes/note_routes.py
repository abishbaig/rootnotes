from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.dependency import get_db
from schemas.note_schema import NoteBase, NoteResponse
from services.note_services import create_note, get_all_notes

# Define the API router for note-related endpoints with a prefix and tags for documentation purposes
router = APIRouter(prefix="/api/v1",tags=["Notes"])

# Define the API endpoint for creating a new note. It accepts a NoteBase object in the request body, uses the get_db dependency to obtain a database session, and returns a NoteResponse object representing the created note.
@router.post("/notes", response_model=NoteResponse,summary="Create a new note",description="Create a new note with a title and content")
def create_note_api(note: NoteBase, db: Session = Depends(get_db)):
    try:
        return create_note(db, note)
    except Exception as e:
        # Log the error and return a generic error message to the client
        raise HTTPException(status_code=500, detail="An error occurred while creating the note.")
    

# Define the API endpoint for retrieving all notes. It uses the get_db dependency to obtain a database session and returns a list of NoteResponse objects representing all the notes in the database.
@router.get("/notes", response_model=list[NoteResponse],summary="Get all notes",description="Retrieve a list of all notes in the database")
def get_notes_api(db: Session = Depends(get_db)):
    try:
        return get_all_notes(db)
    except Exception as e:
        # Log the error and return a generic error message to the client
        raise HTTPException(status_code=500, detail="An error occurred while retrieving the notes.")    