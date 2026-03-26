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
                <p className="text-center text-gray-500">No notes to display.</p>
            ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                    {notes.map(note => (
                        <NoteCard key={note.id} note={note} onDelete={onDelete} onEdit={onEdit} />
                    ))}
                </div>
            )}
        </div>
    );
}