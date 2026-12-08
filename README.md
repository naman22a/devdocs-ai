# DevDocs AI

A RAG-powered documentation assistant that lets you upload technical documentation and ask questions about its contents using natural language.

DevDocs AI uses Retrieval-Augmented Generation (RAG) to retrieve relevant information from uploaded documents and generate context-aware answers with source references.

![devdocs](./assets/project.png)

## Features

- **Document Upload:** Upload PDF, Markdown and plain text files.
- **Document Processing:** Extract text, split documents into chunks and generate embeddings.
- **Semantic Search:** Retrieve relevant document chunks using Pinecone vector search.
- **Document Filtering:** Restrict retrieval to selected documents.
- **AI-Powered Q&A:** Generate context-grounded answers using Google Gemini.
- **Source Attribution:** Display source document names, page numbers and retrieved content.
- **Document Management:** List and delete uploaded documents.
- **Metadata Storage:** Store document information and processing status in SQLite.

## Tech Stack

### Frontend

- React
- TypeScript
- Vite
- Tailwind CSS
- shadcn/ui
- Axios
- TanStack Query

### Backend

- Python
- FastAPI
- LangChain
- PyMuPDF
- SQLAlchemy
- SQLite
- uv

### AI & Vector Database

- Google Gemini – LLM and embeddings
- Pinecone – Vector database
- LangChain – RAG pipeline

## Architecture

```text
                   USER
                     |
                     v
             React + TypeScript
                     |
                     v
                FastAPI
                     |
          +----------+----------+
          |                     |
          v                     v
    Document APIs           Chat API
          |                     |
          v                     v
   Document Service       RAG Pipeline
          |                     |
          v              +------+------+
    SQLite Metadata       |             |
          |               v             v
          v           Retriever     Gemini LLM
   Local File Storage      |
          |                v
          v             Pinecone
     Document Loader       |
          |                v
          v          Retrieved Context
    Text Splitter           |
          |                 v
          v             AI Answer
   Gemini Embeddings        |
          |                 v
          v              Response
       Pinecone
```

## Project Structure

```text
devdocs/
├── server/
│   ├── data/
│   │   ├── uploads/
│   │   └── devdocs.db
│   ├── src/server/
│   │   ├── api/
│   │   │   └── routes/
│   │   │       ├── documents.py
│   │   │       └── chat.py
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── rag/
│   │   │   ├── chain.py
│   │   │   ├── embeddings.py
│   │   │   ├── ingestion.py
│   │   │   ├── loader.py
│   │   │   ├── prompts.py
│   │   │   ├── retriever.py
│   │   │   ├── splitter.py
│   │   │   └── vector_store.py
│   │   ├── config.py
│   │   ├── database.py
│   │   └── main.py
│   ├── .env.example
│   ├── pyproject.toml
│   └── uv.lock
│
└── client/
    ├── src/
    │   ├── components/
    │   ├── hooks/
    │   ├── pages/
    │   ├── services/
    │   └── types/
    ├── package.json
    └── vite.config.ts
```

## Getting Started

### Prerequisites

- Python 3.14+
- uv
- Node.js and npm
- Google Gemini API key
- Pinecone account and API key

### 1. Clone the Repository

```bash
git clone https://github.com/naman22a/devdocs-ai.git
cd devdocs-ai
```

### 2. Backend Setup

Navigate to the backend directory:

```bash
cd server
```

Install dependencies:

```bash
uv sync
```

Create a `.env` file:

```env
GEMINI_API_KEY=your_gemini_api_key

PINECONE_API_KEY=your_pinecone_api_key
PINECONE_INDEX_NAME=devdocs-ai-vectors

DATABASE_URL=sqlite:///./data/devdocs.db
```

Use the exact environment variable names expected by your `config.py`. The names above are examples if your configuration differs.

Create a Pinecone index with:

- Index name: `devdocs-ai-vectors`
- Dimension: `768`
- Metric: `cosine`

Ensure the index's embedding dimension matches your Gemini embedding configuration.

Start the backend:

```bash
uv run uvicorn server.main:app --reload --port 5000
```

Backend API:

```text
http://localhost:5000
```

API documentation:

```text
http://localhost:5000/docs
```

### 3. Frontend Setup

Open another terminal:

```bash
cd client
```

Install dependencies:

```bash
npm install
```

Create a `.env` file:

```env
VITE_API_BASE_URL=http://localhost:5000/api/v1
```

Start the development server:

```bash
npm run dev
```

Open the frontend URL printed by Vite.

## API Endpoints

Base URL: `/api/v1`

| Method | Endpoint          | Description                             |
| ------ | ----------------- | --------------------------------------- |
| POST   | `/documents`      | Upload and process a document           |
| GET    | `/documents`      | List uploaded documents                 |
| GET    | `/documents/{id}` | Retrieve document details               |
| DELETE | `/documents/{id}` | Delete a document                       |
| POST   | `/chat/ask`       | Ask a question about selected documents |

Health check:

```http
GET /health
```

### Example: Ask a Question

Request:

```json
{
    "question": "How does dependency injection work in FastAPI?",
    "document_ids": ["your-document-id"]
}
```

Response:

```json
{
    "answer": "FastAPI provides dependency injection through Depends...",
    "sources": [
        {
            "document_id": "your-document-id",
            "document_name": "fastapi-guide.md",
            "page_number": 1,
            "chunk_index": 0,
            "content": "FastAPI provides a dependency injection system..."
        }
    ]
}
```

## RAG Pipeline

The application follows this workflow:

### Document Ingestion

1. User uploads a document.
2. FastAPI validates and stores the file.
3. PyMuPDF or the appropriate loader extracts document content.
4. Recursive character-based text splitting creates smaller chunks.
5. Gemini generates embeddings for each chunk.
6. Chunks and their metadata are stored in Pinecone.
7. Document metadata and processing status are stored in SQLite.

### Question Answering

1. User selects one or more documents and submits a question.
2. The question is converted into an embedding.
3. Pinecone retrieves semantically relevant chunks, filtered by selected document IDs.
4. Retrieved chunks are passed to Gemini as context.
5. Gemini generates an answer based on the retrieved context.
6. The API returns the answer along with source references.

## Design Considerations

- **Context-grounded generation:** The LLM is instructed to answer using retrieved documentation rather than inventing unsupported information.
- **Document-level filtering:** Retrieval is restricted to documents selected by the user.
- **Source attribution:** Retrieved chunks retain document and page metadata.
- **Separation of concerns:** API routes, services, document processing and RAG components are maintained separately.
- **Metadata and vector separation:** SQLite stores document metadata, while Pinecone stores vector representations and associated chunk metadata.

## Future Improvements

- Streaming responses for the chat interface.
- Conversation history and persistent sessions.
- Background document ingestion for larger files.
- Improved retrieval using reranking and hybrid search.
- Automated RAG evaluation and retrieval-quality testing.
- Docker Compose deployment.
- LLM observability and tracing with LangSmith.

## License

This project is developed for educational and portfolio purposes.
