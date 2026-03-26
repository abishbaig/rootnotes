import { NoteCard } from "./NoteCard";


const Loader = () => {
    return <p>Loading...</p>;
};

export const NoteList = ({ notes, onDelete, onEdit, isLoading }) => {
    return (
        <div>
            {isLoading ? (
                <Loader />
            ) : notes.length === 0 ? (
                <p>No notes to display.</p>
            ) : (
                <div>
                    {notes.map(note => (
                        <NoteCard key={note.id} note={note} onDelete={onDelete} onEdit={onEdit} />
                    ))}
                </div>
            )}
        </div>
    );
}