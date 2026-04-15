import {api} from "../services/api";

// Fetch all notes
const getNotes = async () => {
    try {
        const response = await api.get("/notes");
        return response.data;
    } catch (error) {
        console.error("Error fetching notes:", error);
        throw error;
    }
};

// Create a new note
const createNote = async (noteData) => {
    try {
        const response = await api.post("/notes", noteData);
        return response.data;
    } catch (error) {
        console.error("Error creating note:", error);
        throw error;
    }
};

// Update an existing note
const updateNote = async (id, noteData) => {
    try {
        const response = await api.put(`/notes/${id}`, noteData);
        return response.data;
    } catch (error) {
        console.error("Error updating note:", error);
        throw error;
    }
};

// Delete a note
const deleteNote = async (id) => {
    try {
        await api.delete(`/notes/${id}`);
    } catch (error) {
        console.error("Error deleting note:", error);
        throw error;
    }
};


export { getNotes, createNote, updateNote, deleteNote };