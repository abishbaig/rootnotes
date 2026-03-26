import { useEffect, useState } from "react";

export const NoteForm = ({ onSubmit, onUpdate, editingNote, isLoading }) => {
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
            <input
                type="text"
                placeholder="Title"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
            />
            <textarea
                placeholder="Content"
                value={content}
                onChange={(e) => setContent(e.target.value)}
            />
            <button type="submit" disabled={isLoading}>
                {editingNote ? 'Update' : 'Add'}
            </button>
        </form>
    );
};