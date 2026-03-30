import { useNote } from "../hooks/useNote";
import { NoteForm } from "../components/NoteForm";
import { NoteList } from "../components/NoteList";
import { use, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../hooks/useAuth";

export const Home = () => {

  const { notes, addNote, removeNote, editNote, loading, error } = useNote();
  const { user } = useAuth();
  const [editingNote, setEditingNote] = useState(null);
  const [errorMessage, setErrorMessage] = useState(null);
  const [search, setSearch] = useState("");
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);
  const [idToDelete, setIdToDelete] = useState(null);
  const navigate = useNavigate();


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
    setShowDeleteConfirm(true);
    // if(!window.confirm("Are you sure you want to delete this note?")) return;
    // removeNote(id);
    setIdToDelete(id);
  }

  const handleLogout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
    navigate("/login");
  }

  useEffect(() => {
    const token = localStorage.getItem("token");
    if (!token) {
      navigate("/login");
    }
  }, []);


  useEffect(() => {
    if (error) {
      if (error.response?.status === 401) {
        localStorage.removeItem("token");
        setErrorMessage("Session expired. Please log in again.");
        navigate("/login");
      }
      setErrorMessage(error.message || "Error fetching notes");
    } else {
      setErrorMessage(null);
    }

  }, [error]);

  return (
    <div className="min-h-screen bg-gradient-to-r from-yellow-300 via-orange-200 to-gray-300 p-6">
      <h1 className="text-3xl font-bold mb-6 text-center p-4">RootNotes</h1>
      {errorMessage
        ? (<p className="text-3xl text-red-600 bg-blue-400">{errorMessage}</p>)
        : (
          <div>
            <div className="mb-6 flex justify-between items-center mr-1 ml-1">
              <span className="text-2xl bg-blue-500 text-white p-2 rounded">Hi, <strong className="text-black">{user?.name}!</strong></span>
              <button onClick={handleLogout} className="bg-red-500 text-white px-4 py-2 rounded hover:bg-red-600 transition">Logout</button>
            </div>
            
            <NoteForm onSubmit={addNote} onUpdate={handleUpdate} editingNote={editingNote} isLoading={loading} setEditingNote={setEditingNote} />
            
            <div className="border rounded-lg p-4 shadow bg-gradient-to-r from-orange-200 via-yellow-100 to-gray-100">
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

            {showDeleteConfirm && (
              <div className="fixed inset-0 flex items-center justify-center bg-black bg-opacity-50">
                <div className="bg-white p-6 rounded shadow">
                  <p>Are you sure you want to delete this note?</p>
                  <div className="flex justify-end space-x-2 mt-4">
                    <button onClick={() => setShowDeleteConfirm(false)} className="bg-gray-500 text-white px-4 py-2 rounded hover:bg-gray-600 transition">Cancel</button>
                    <button onClick={() => {
                      removeNote(idToDelete);
                      setShowDeleteConfirm(false);
                    }} className="bg-red-500 text-white px-4 py-2 rounded hover:bg-red-600 transition">Delete</button>
                  </div>
                </div>
              </div>
            )}

          </div>
        )
      }
    </div>
  )
}
