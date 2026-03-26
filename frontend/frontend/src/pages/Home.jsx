import { useNote } from "../hooks/useNote";
import { NoteForm } from "../components/NoteForm";
import { NoteList } from "../components/NoteList";
import { useEffect, useState } from "react";

export const Home = () => {

  const { notes, addNote, removeNote, editNote, loading, error } = useNote();
  const [editingNote, setEditingNote] = useState(null);
  const [errorMessage, setErrorMessage] = useState(null);
  const [search, setSearch] = useState("");

  const filteredNotes = notes.filter(note =>
    note.title.toLowerCase().includes(search.toLowerCase()) ||
    note.content.toLowerCase().includes(search.toLowerCase())
  );

  const handleEdit = (note) => {
    setEditingNote(note);
  }

  const handleUpdate = (id, updatedNote) => {
    editNote(id, updatedNote);
    setEditingNote(null);
  }

  const handleDelete = (id) => {
    if(!window.confirm("Are you sure you want to delete this note?")) return;
    removeNote(id);
  }

  useEffect(() => {
    if (error) {
      setErrorMessage(error.message || "Error fetching notes");
    } else {
      setErrorMessage(null);
    }
  }, [error]);

  return (
    <div className="min-h-screen bg-gradient-to-r from-yellow-300 via-orange-200 to-gray-300 p-6">
      <h1 className="text-3xl font-bold mb-6 text-center p-4">RootNotes</h1>
      {errorMessage
        ? (<p style={{ color: "red" }}>{errorMessage}</p>)
        : (
          <div>
            <NoteForm onSubmit={addNote} onUpdate={handleUpdate} editingNote={editingNote} isLoading={loading} setEditingNote={setEditingNote} />
            <div className="border rounded-lg p-4 shadow">
              <div className="flex items-center mb-4">
                <input
                  type="text"
                  placeholder="Search notes..."
                  className="w-full p-2 border rounded-l-full mb-4"
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                />
                <button className="bg-gray-500 text-white px-10 py-2 rounded-r-full mb-4" onClick={() => setSearch("")}>
                  Clear
                </button>
              </div>

              <NoteList notes={filteredNotes} onDelete={handleDelete} onEdit={handleEdit} isLoading={loading} />
            </div>
          </div>
        )
      }
    </div>
  )
}
