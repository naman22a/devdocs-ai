import { useRef, useState } from 'react';
import { useUploadDocument } from '../../hooks/useDocuments';

const MAX_FILE_SIZE = 10 * 1024 * 1024;

const ACCEPTED_TYPES = ['.pdf', '.txt', '.md'];

export default function DocumentUpload() {
    const fileInputRef = useRef<HTMLInputElement>(null);
    const [error, setError] = useState('');

    const uploadMutation = useUploadDocument();

    function handleFile(file?: File) {
        if (!file) return;

        setError('');

        const extension = file.name
            .slice(file.name.lastIndexOf('.'))
            .toLowerCase();

        if (!ACCEPTED_TYPES.includes(extension)) {
            setError('Only PDF, TXT and Markdown files are supported.');
            return;
        }

        if (file.size > MAX_FILE_SIZE) {
            setError('File size must be less than 10 MB.');
            return;
        }

        uploadMutation.mutate(file, {
            onError: () => {
                setError('Upload failed. Please try again.');
            }
        });

        if (fileInputRef.current) {
            fileInputRef.current.value = '';
        }
    }

    return (
        <div className="rounded-xl border border-dashed border-gray-300 bg-white p-8 text-center">
            <div className="mx-auto mb-4 flex h-12 w-12 items-center justify-center rounded-full bg-violet-100 text-2xl">
                ↑
            </div>

            <h3 className="font-semibold text-gray-900">
                Upload documentation
            </h3>

            <p className="mt-2 text-sm text-gray-500">
                Upload PDF, TXT or Markdown files (maximum 10 MB).
            </p>

            <input
                ref={fileInputRef}
                type="file"
                accept=".pdf,.txt,.md"
                className="hidden"
                onChange={(event) => handleFile(event.target.files?.[0])}
            />

            <button
                type="button"
                onClick={() => fileInputRef.current?.click()}
                disabled={uploadMutation.isPending}
                className="mt-5 rounded-lg bg-violet-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-violet-700 disabled:opacity-50"
            >
                {uploadMutation.isPending ? 'Uploading...' : 'Choose file'}
            </button>

            {error && <p className="mt-4 text-sm text-red-600">{error}</p>}

            {uploadMutation.isSuccess && (
                <p className="mt-4 text-sm text-green-600">
                    Document uploaded successfully.
                </p>
            )}
        </div>
    );
}
