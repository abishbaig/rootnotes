import { useEffect, useState } from "react";

export const NoteForm = ({ onSubmit, onUpdate, editingNote, isLoading, setEditingNote }) => {
    const [title, setTitle] = useState('');
    const [content, setContent] = useState('');

    useEffect(() => {
        if (editingNote) {
            setTitle(editingNote.title);
            setContent(editingNote.content);
        } else {
            setTitle('');
            setContent('');
        }
    }, [editingNote]);

    const handleSubmit = (e) => {
        e.preventDefault();
        if (editingNote) {
            onUpdate(editingNote.id, { title, content });
        } else {
            onSubmit({ title, content });
        }
        setTitle('');
        setContent('');
    }

    return (
        <form onSubmit={handleSubmit}>
            <input className="w-full p-2 border rounded-xl mb-2"
                type="text"
                placeholder="Title"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
            />
            <textarea className="w-full p-2 border rounded-xl mb-2"
                placeholder="Content"
                value={content}
                onChange={(e) => setContent(e.target.value)}
                rows={3}
                style={{ resize: "None" }}
            />
            <div className="mb-4 text-center">
                <button type="submit" disabled={isLoading || (!title.trim() || !content.trim())} className={(editingNote ? "bg-green-500 text-white px-4 py-2 rounded" : "bg-blue-500 text-white px-4 py-2 rounded") + (isLoading || (!title.trim() || !content.trim()) ? " opacity-70" : "")}>
                    {editingNote ? 'Update' : 'Add'}
                </button>
                {editingNote && (
                    <button type="button" onClick={() => setEditingNote(null)} className="bg-gray-500 text-white px-4 py-2 rounded ml-2">
                        Cancel
                    </button>
                )}
            </div>
        </form>
    );
};