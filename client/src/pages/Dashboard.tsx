import DocumentUpload from '../components/documents/DocumentUpload';
import DocumentList from '../components/documents/DocumentList';
import ChatPanel from '../components/chat/ChatPanel';

export default function Dashboard() {
    return (
        <main className="min-h-screen bg-gray-50">
            <header className="border-b bg-white">
                <div className="mx-auto flex max-w-5xl items-center justify-between px-6 py-5">
                    <h1 className="text-xl font-bold text-gray-900">
                        DevDocs <span className="text-violet-600">AI</span>
                    </h1>

                    <span className="text-sm text-gray-500">
                        Documentation Assistant
                    </span>
                </div>
            </header>

            <div className="mx-auto max-w-5xl px-6 py-10">
                <div className="mb-8">
                    <h2 className="text-3xl font-bold tracking-tight text-gray-900">
                        Your documentation
                    </h2>

                    <p className="mt-2 text-gray-500">
                        Upload and manage your technical documentation.
                    </p>
                </div>

                <DocumentUpload />

                <section className="mt-10 rounded-xl border bg-white p-6">
                    <div className="mb-2 flex items-center justify-between">
                        <h3 className="text-lg font-semibold text-gray-900">
                            Uploaded documents
                        </h3>
                    </div>

                    <DocumentList />
                </section>
            </div>

            <ChatPanel />
        </main>
    );
}
