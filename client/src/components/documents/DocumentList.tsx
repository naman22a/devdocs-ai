import { useDeleteDocument, useDocuments } from '../../hooks/useDocuments';
import type { Document, DocumentStatus } from '../../types/document';

function formatFileSize(bytes: number) {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;

    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

function StatusBadge({ status }: { status: DocumentStatus }) {
    const styles: Record<DocumentStatus, string> = {
        completed: 'bg-green-100 text-green-700',
        processing: 'bg-yellow-100 text-yellow-700',
        failed: 'bg-red-100 text-red-700'
    };

    return (
        <span
            className={`rounded-full px-2.5 py-1 text-xs font-medium ${styles[status]}`}
        >
            {status}
        </span>
    );
}

function DocumentRow({ document }: { document: Document }) {
    const deleteMutation = useDeleteDocument();

    function handleDelete() {
        const confirmed = window.confirm(
            `Delete ${document.filename}? This cannot be undone.`
        );

        if (confirmed) {
            deleteMutation.mutate(document.id);
        }
    }

    return (
        <div className="flex flex-col gap-3 border-b border-gray-100 py-4 last:border-0 sm:flex-row sm:items-center sm:justify-between">
            <div className="flex min-w-0 items-center gap-3">
                <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-violet-50 text-violet-600">
                    📄
                </div>

                <div className="min-w-0">
                    <p className="truncate font-medium text-gray-900">
                        {document.filename}
                    </p>

                    <p className="mt-1 text-xs text-gray-500">
                        {formatFileSize(document.file_size)}
                        {' · '}
                        {new Date(document.created_at).toLocaleDateString()}
                    </p>
                </div>
            </div>

            <div className="flex items-center gap-3">
                <StatusBadge status={document.status} />

                <button
                    onClick={handleDelete}
                    disabled={deleteMutation.isPending}
                    className="rounded-lg px-3 py-2 text-sm text-red-600 hover:bg-red-50 disabled:opacity-50"
                >
                    {deleteMutation.isPending ? 'Deleting...' : 'Delete'}
                </button>
            </div>

            {deleteMutation.isError && (
                <p className="text-xs text-red-600">
                    Could not delete this document. Please retry.
                </p>
            )}
        </div>
    );
}

export default function DocumentList() {
    const { data: documents, isLoading, isError } = useDocuments();

    if (isLoading) {
        return (
            <p className="py-8 text-center text-gray-500">
                Loading documents...
            </p>
        );
    }

    if (isError) {
        return (
            <p className="py-8 text-center text-red-600">
                Failed to load documents.
            </p>
        );
    }

    if (!documents?.length) {
        return (
            <div className="py-10 text-center">
                <p className="font-medium text-gray-700">No documents yet</p>
                <p className="mt-1 text-sm text-gray-500">
                    Upload your first document to get started.
                </p>
            </div>
        );
    }

    return (
        <div>
            {documents.map((document) => (
                <DocumentRow key={document.id} document={document} />
            ))}
        </div>
    );
}
