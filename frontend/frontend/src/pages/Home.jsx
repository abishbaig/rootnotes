import { useNote } from "../hooks/useNote";
import {NoteForm} from "../components/NoteForm";
import {NoteList} from "../components/NoteList";
import { useEffect, useState } from "react";

export const Home = () => {
  
  const { notes, addNote, removeNote, editNote, loading, error } = useNote();
  const [editingNote, setEditingNote] = useState(null);
  const [errorMessage, setErrorMessage] = useState(null);

  const handleEdit = (note) => {
    setEditingNote(note);
  }

  const handleUpdate = (id, updatedNote) => {
    editNote(id, updatedNote);
    setEditingNote(null);
  }

  const handleDelete = (id) => {
    removeNote(id);
  }

  useEffect(() => {
    if(error){
      setErrorMessage(error.message || "Error fetching notes");
    } else {
      setErrorMessage(null);
    }
  }, [error]);

  return (
    <div>
        <h1>Notes App</h1>
        {errorMessage
        ?(<p style={{ color: "red" }}>{errorMessage}</p>)
        :(
          <div>
            <NoteForm onSubmit={addNote} onUpdate={handleUpdate} editingNote={editingNote} isLoading={loading} />
            <NoteList notes={notes} onDelete={handleDelete} onEdit={handleEdit} isLoading={loading} />
          </div>
        )
        }
    </div>
  )
}
