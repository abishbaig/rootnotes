from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.dependency import authenticate_user, get_db
from schemas.note_schema import NoteBase, NoteResponse, NoteUpdate
from services.note_services import create_note, delete_note, get_all_notes, update_note
import logging
from typing import Optional, Annotated

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Define the API router for note-related endpoints with a prefix and tags for documentation purposes
router = APIRouter(
    prefix="/notes", tags=["Notes"], dependencies=[Depends(authenticate_user)]
)


# Define the API endpoint for creating a new note. It accepts a NoteBase object in the request body, uses the get_db dependency to obtain a database session, and returns a NoteResponse object representing the created note.
@router.post("", include_in_schema=False)
@router.post(
    "/",
    response_model=NoteResponse,
    summary="Create a new note",
    description="Create a new note with a title and content",
)
def create_note_api(
    note: NoteBase,
    db: Session = Depends(get_db),
    user_id: int = Depends(authenticate_user),
):
    try:
        logger.info(f"Creating note: {note.title}")
        return create_note(db, note, user_id)
    except Exception as e:
        # Log the error and return a generic error message to the client
        logger.error(f"Error occurred while creating note: {e}")
        raise HTTPException(
            status_code=500, detail="An error occurred while creating the note."
        )


# Define the API endpoint for retrieving all notes. It uses the get_db dependency to obtain a database session and returns a list of NoteResponse objects representing all the notes in the database.
@router.get("", include_in_schema=False)
@router.get(
    "/",
    response_model=list[NoteResponse],
    summary="Get all notes",
    description="Retrieve a list of all notes in the database",
)
def get_notes_api(
    db: Session = Depends(get_db), user_id: int = Depends(authenticate_user)
):
    try:
        logger.info("Retrieving all notes")
        return get_all_notes(db, user_id)
    except Exception as e:
        # Log the error and return a generic error message to the client
        logger.error(f"Error occurred while retrieving notes: {e}")
        raise HTTPException(
            status_code=500, detail="An error occurred while retrieving the notes."
        )


# Define the API endpoint for updating an existing note. It accepts a note ID as a path parameter, a NoteUpdate object in the request body, uses the get_db dependency to obtain a database session, and returns a NoteResponse object representing the updated note.
@router.put(
    "/{note_id}",
    response_model=Optional[NoteResponse],
    summary="Update a note",
    description="Update an existing note by its ID",
)
def update_note_api(
    note_id: int,
    note_data: NoteUpdate,
    db: Session = Depends(get_db),
    user_id: int = Depends(authenticate_user),
):
    try:
        updated_note = update_note(db, note_id, note_data, user_id)
        if not updated_note:
            raise HTTPException(
                status_code=404, detail=f"Note with ID {note_id} not found."
            )
        logger.info(f"Note with ID {note_id} updated successfully")
        return updated_note
    except Exception as e:
        # Log the error and return a generic error message to the client
        logger.error(f"Error occurred while updating note, Error: {e}")
        raise HTTPException(
            status_code=e.status_code,
            detail=f"Error occurred while updating note, Error: {e}",
        )


# Define the API endpoint for deleting a note. It accepts a note ID as a path parameter, uses the get_db dependency to obtain a database session, and returns a success message if the note was deleted successfully or an error message if the note was not found or if an error occurred during deletion.
@router.delete(
    "/{note_id}",
    summary="Delete a note",
    description="Delete an existing note by its ID",
)
def delete_note_api(
    note_id: int,
    db: Session = Depends(get_db),
    user_id: int = Depends(authenticate_user),
):
    try:
        success = delete_note(db, note_id, user_id)
        if not success:
            raise HTTPException(
                status_code=404, detail=f"Note with ID {note_id} not found."
            )
        logger.info(f"Note with ID {note_id} deleted successfully")
        return {"Detail": "Note deleted successfully."}
    except Exception as e:
        # Log the error and return a generic error message to the client
        logger.error(f"Error occurred while deleting note, Error: {e}")
        raise HTTPException(
            status_code=e.status_code,
            detail=f"Error occurred while deleting note, Error: {e}",
        )
