import { useQuery } from '@tanstack/react-query';
import { documentService } from './services/documentService';

function App() {
    const {
        data: documents,
        isLoading,
        error
    } = useQuery({
        queryKey: ['documents'],
        queryFn: documentService.getAll
    });

    if (isLoading) {
        return <div className="p-8">Loading documents...</div>;
    }

    if (error) {
        return (
            <div className="p-8 text-red-500">
                Failed to connect to backend.
                <p>{error.message}</p>
            </div>
        );
    }

    return (
        <main className="p-8">
            <h1 className="text-2xl font-bold">DevDocs AI</h1>

            <h2 className="mt-6 text-lg font-semibold">Uploaded Documents</h2>

            {documents?.length === 0 && (
                <p className="mt-3 text-gray-500">No documents uploaded yet.</p>
            )}

            <ul className="mt-4 space-y-2">
                {documents?.map((document) => (
                    <li key={document.id} className="rounded-lg border p-4">
                        <p className="font-medium">{document.filename}</p>
                        <p className="text-sm text-gray-500">
                            Status: {document.status}
                        </p>
                    </li>
                ))}
            </ul>
        </main>
    );
}

export default App;
