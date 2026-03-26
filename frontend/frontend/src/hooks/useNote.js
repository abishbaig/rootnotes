import { useState, useEffect } from 'react';
import { createNote, deleteNote, getNotes, updateNote } from '../services/note_crud_opts';
import timeout from '../utils/timeout';

export const useNote = () => {
    // This hook can be expanded to include state management, error handling, etc.
    const [notes, setNotes] = useState([]);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    // Fetch notes from the backend API
    const fetchNotes = async () => {
        setLoading(true);
        setError(null);
        try {
            const data = await timeout(
                getNotes(),
                15000,
                "Error: Server Down!!. Please try again in few mins."
            );
            setNotes(data);
        } catch (err) {
            setError(err);
        } finally {
            setLoading(false);
        }    
    };

    // Using Effect to Fetch Notes upon Component Initilization
    useEffect(() => {
        fetchNotes();
    }, []);

    // Create a Note
    const addNote = async (note) =>{
        try{
            await createNote(note);
            fetchNotes()
        } catch(err){
            setError(err)
        }
    }

    // Delete a Note
    const removeNote = async (id) => {
        try {
            await deleteNote(id);
            fetchNotes();
        } catch (err) {
            setError(err);
        }   
    };

    // Edit a Note
    const editNote = async (id, note) => {
        try {
            await updateNote(id, note);
            fetchNotes();
        } catch (err) {
            setError(err);
        }
    };

   return { notes, loading, error, addNote, removeNote, editNote };
};