import { useState } from 'react';
import { useDocuments } from '../../hooks/useDocuments';
import { useAskQuestion } from '../../hooks/useChat';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

export default function ChatPanel() {
    const { data: documents = [] } = useDocuments();
    const askQuestion = useAskQuestion();

    const [selectedDocuments, setSelectedDocuments] = useState<string[]>([]);
    const [question, setQuestion] = useState('');

    const completedDocuments = documents.filter(
        (document) => document.status === 'completed'
    );

    function toggleDocument(id: string) {
        setSelectedDocuments((current) =>
            current.includes(id)
                ? current.filter((item) => item !== id)
                : [...current, id]
        );
    }

    async function handleSubmit(e: React.FormEvent) {
        e.preventDefault();

        if (!question.trim() || selectedDocuments.length === 0) return;

        await askQuestion.mutateAsync({
            question: question.trim(),
            document_ids: selectedDocuments
        });

        setQuestion('');
    }

    const result = askQuestion.data;

    return (
        <section className="rounded-xl border bg-white p-6 shadow-sm">
            <h2 className="mb-4 text-xl font-semibold">Ask your documents</h2>

            <div className="mb-5">
                <h3 className="mb-2 text-sm font-medium">Select documents</h3>

                {completedDocuments.length === 0 ? (
                    <p className="text-sm text-gray-500">
                        Upload and process a document before asking questions.
                    </p>
                ) : (
                    <div className="space-y-2">
                        {completedDocuments.map((document) => (
                            <label
                                key={document.id}
                                className="flex cursor-pointer items-center gap-2 text-sm"
                            >
                                <input
                                    type="checkbox"
                                    checked={selectedDocuments.includes(
                                        document.id
                                    )}
                                    onChange={() => toggleDocument(document.id)}
                                />
                                {document.filename}
                            </label>
                        ))}
                    </div>
                )}
            </div>

            <form onSubmit={handleSubmit} className="space-y-3">
                <textarea
                    value={question}
                    onChange={(e) => setQuestion(e.target.value)}
                    placeholder="Ask something about your documents..."
                    rows={3}
                    className="w-full rounded-lg border p-3 text-sm outline-none focus:ring-2 focus:ring-black"
                />

                <button
                    type="submit"
                    disabled={
                        askQuestion.isPending ||
                        !question.trim() ||
                        selectedDocuments.length === 0
                    }
                    className="rounded-lg bg-black px-5 py-2 text-sm text-white disabled:opacity-50"
                >
                    {askQuestion.isPending ? 'Thinking...' : 'Ask question'}
                </button>
            </form>

            {askQuestion.isError && (
                <p className="mt-4 text-sm text-red-600">
                    {askQuestion.error instanceof Error
                        ? askQuestion.error.message
                        : 'Something went wrong while asking your question.'}
                </p>
            )}

            {result && (
                <div className="mt-6 space-y-4 border-t pt-5">
                    <div>
                        <h3 className="mb-2 font-semibold">Answer</h3>
                        <ReactMarkdown remarkPlugins={[remarkGfm]}>
                            {result.answer}
                        </ReactMarkdown>
                    </div>

                    {result.sources.length > 0 && (
                        <div>
                            <h3 className="mb-3 font-semibold">Sources</h3>

                            <div className="space-y-3">
                                {result.sources.map((source, index) => (
                                    <div
                                        key={`${source.document_id}-${source.chunk_index}-${index}`}
                                        className="rounded-lg bg-gray-50 p-3"
                                    >
                                        <p className="mb-1 text-sm font-medium">
                                            {source.document_name}
                                            {source.page_number != null &&
                                                ` · Page ${source.page_number}`}
                                        </p>

                                        <ReactMarkdown
                                            remarkPlugins={[remarkGfm]}
                                        >
                                            {source.content}
                                        </ReactMarkdown>
                                    </div>
                                ))}
                            </div>
                        </div>
                    )}
                </div>
            )}
        </section>
    );
}
