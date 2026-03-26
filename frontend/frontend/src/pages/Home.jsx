import { useNote } from "../hooks/useNote";
import NoteForm from "../components/NoteForm";
import NoteList from "../components/NoteList";


export const Home = () => {
  
  const { notes, addNote, removeNote, editNote, loading, error } = useNote();
  const [editingNote, setEditingNote] = useState(null);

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

  
  return (
    <div>
        <h1>Notes App</h1>
        <NoteForm onSubmit={addNote} onUpdate={handleUpdate} editingNote={editingNote} />
        <NoteList notes={notes} onDelete={handleDelete} onEdit={handleEdit} isLoading={loading} />
    </div>
  )
}
