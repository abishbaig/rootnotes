

export const NoteCard = ({ note, onDelete, onEdit }) => {
    return (
        <div className="bg-white p-4 rounded shadow">
            <h3 className="font-bold text-lg">{note.title}</h3>
            <p className="text-gray-700">{note.content}</p>
            <div className="mt-3 flex gap-2">
                <button onClick={() => onEdit(note)} className="bg-blue-500 text-white px-4 py-2 rounded mr-2">
                    Edit
                </button>
                <button onClick={() => onDelete(note.id)} className="bg-red-500 text-white px-4 py-2 rounded">
                    Delete
                </button>
            </div>
        </div>
    );
};