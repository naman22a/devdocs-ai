# DevDocs AI

DevDocs AI is a documentation Q&A application. Upload PDF, Markdown, or text files, select documents, and ask questions answered from retrieved passages with source references.

![DevDocs AI application](./assets/project.png)

## Demo and links

- Live application: [devdocs.namanarora.xyz](https://devdocs.namanarora.xyz)
- Repository: [github.com/naman22a/devdocs-ai](https://github.com/naman22a/devdocs-ai)
- Interactive API documentation (local): `http://localhost:5000/docs`

## Features

- Upload, list, inspect, and delete PDF, TXT, and Markdown documents (uploads are limited to 10 MB).
- Extract and chunk document text, store embeddings in Pinecone, and keep document metadata and processing status in SQLite.
- Ask questions scoped to selected documents; responses include retrieved document names, page numbers, chunk indexes, and content.
- Choose Ollama or Google Gemini for answer generation. The current default is Ollama.
- Evaluate retrieval, generation, and the full RAG path with DeepEval and Ollama-based LLM judges.

## Architecture

```mermaid
flowchart LR
    U[User] --> UI[React + TypeScript client]
    UI -->|HTTP /api/v1| API[FastAPI]
    API --> DS[Document service]
    API --> CS[Chat service]
    DS --> DB[(SQLite document metadata)]
    DS --> FS[(Local uploaded files)]
    DS --> ING[Loader and recursive text splitter]
    ING --> EMB[Google Generative AI embeddings]
    EMB --> VS[(Pinecone vector index)]
    CS --> RET[Similarity retriever, k=4]
    RET --> VS
    RET --> CTX[Retrieved passages]
    CTX --> LLM[Ollama or Google Gemini chat model]
    LLM --> CS
    CS --> UI
    EVAL[DeepEval scripts + Ollama judge] --> VS
    EVAL --> CS
```

The browser calls the FastAPI service. SQLite and the local filesystem hold document records and uploaded files; Pinecone holds embedded chunks. The evaluation scripts use the same loader, splitter, vector index, and chat service where appropriate.

## Technology

| Area       | Technologies                                                                                   |
| ---------- | ---------------------------------------------------------------------------------------------- |
| Client     | React 19, TypeScript, Vite, Tailwind CSS, TanStack Query, Axios                                |
| API        | Python 3.14, FastAPI, Pydantic Settings, SQLAlchemy, SQLite, uv                                |
| RAG        | LangChain, PyMuPDF, Google Generative AI embeddings, Pinecone; Ollama or Gemini chat model     |
| Evaluation | DeepEval, synthetic golden datasets, Ollama judge models                                       |
| Deployment | Docker multi-stage image, Docker Compose, GitHub Actions, Docker Hub, self-hosted Linux runner |

## RAG pipeline

### Ingestion and retrieval

1. The document endpoint validates the extension and enforces a 10 MB request limit. Supported formats are PDF, TXT, and Markdown.
2. PyMuPDF extracts PDF text page by page. Text and Markdown are read as UTF-8 and treated as one page.
3. `RecursiveCharacterTextSplitter` creates chunks of 1,000 characters with 200 characters of overlap. It prefers paragraph, line, sentence, then whitespace boundaries.
4. The embedding adapter calls Google Generative AI embeddings (`google_embedding_model`, output dimensionality 768). Chunks and metadata are written to the configured Pinecone index.
5. Chat uses similarity search with `k=4`, optionally filtered by the selected document IDs.
6. Retrieved passages are sent to the configured chat model with a prompt to answer from context, acknowledge missing information, and cite document and page. The API returns the answer and source chunk details.

### Storage and provider configuration

SQLite stores document metadata and status; uploaded files are stored under `UPLOAD_DIR` (default `./data/uploads`). Pinecone stores vectors and chunk metadata. The current embedding implementation always uses Google Generative AI, including when the chat model provider is Ollama, so `GOOGLE_API_KEY` is required for ingestion and retrieval embeddings. `MODEL_PROVIDER=google` additionally uses `GOOGLE_MODEL` for answer generation. The checked-in `.env.example` documents the supported settings.

## RAG evaluation

The evaluation suite uses DeepEval metrics with a local Ollama model as judge. The repository includes synthetic goldens and scripts for isolated retriever evaluation, isolated generator evaluation, and evaluation of the application chat path. The scores below are the initial baseline supplied for this project. Each section is a separate run; scores and pass rates are reported independently.

### Golden dataset generation

- `goldens/goldens_generator.py` samples chunks from `data/docs/*.md` and uses DeepEval's synthesizer to create question, expected-answer, source, and context records in `goldens/retriever_deepeval_goldens.json`. It prints a reminder to manually review generated examples.
- `goldens/faithfulness_generator.py` builds two-chunk context windows from Markdown session transcripts and generates questions for `goldens/faithfulness_dataset.json`.
- `evals/ingest_eval_corpus.py` ingests `data/docs/*.md` into a dedicated Pinecone evaluation namespace using stable vector IDs.

### Methodology and results

Retriever evaluation searches the evaluation namespace with the production retriever's default `k=4`. Source Hit Rate and Source Precision compare retrieved source filenames against each golden's expected source; these are custom **source-level** measures, not chunk-level precision and recall. Contextual Recall and Contextual Precision are DeepEval judge metrics.

| Retriever metric     | Average score |
| -------------------- | ------------: |
| Source Hit Rate      |        1.0000 |
| Source Precision     |        0.9688 |
| Contextual Recall    |        0.8125 |
| Contextual Precision |        0.8750 |

Generator evaluation supplies the known-good golden context directly to the answer generator, isolating generation from retrieval. Pass rate is computed against the scripts' 0.7 metric thresholds.

| Generator metric | Average score | Pass rate | Test cases |
| ---------------- | ------------: | --------: | ---------: |
| Faithfulness     |          0.86 |       73% |         11 |
| Answer Relevancy |          0.93 |       91% |         11 |

The RAG Triad run exercises the application chat service and judges its retrieved context and generated answer. It uses its own 11-case run and threshold; these figures should not be combined with generator-only results.

| RAG Triad metric     | Average score | Pass rate | Test cases |
| -------------------- | ------------: | --------: | ---------: |
| Contextual Relevancy |          0.33 |     9.09% |         11 |
| Faithfulness         |          0.86 |    81.82% |         11 |
| Answer Relevancy     |          0.88 |    81.82% |         11 |

### Limitations and next steps

This is an initial baseline on a relatively small dataset. Contextual relevancy is the clearest area for improvement: only 1 of 11 RAG Triad cases passed. Synthetic examples and LLM-as-judge scores are useful signals, not a substitute for a larger manually verified benchmark. The generator-only and end-to-end scores come from different runs and contexts.

Potential improvements, not yet implemented or measured, include:

- Optimize top-K retrieval and tune chunk size and overlap against the evaluation set.
- Try Markdown-aware chunking and similarity-score filtering.
- Evaluate cross-encoder reranking and hybrid search.
- Expand the benchmark with larger, manually verified evaluation datasets.

### Running evaluation

From `server/`, first configure `.env`, ensure Ollama is reachable with the configured judge model, and provide the required Pinecone, Google embedding, and LangSmith settings. For retriever evaluation, ingest the evaluation corpus first. For the end-to-end evaluation, upload and complete documents in the application database that cover the golden questions.

```bash
cd server
uv sync
uv run python -m evals.ingest_eval_corpus
uv run python -m evals.eval_retriever
uv run python -m evals.eval_generator
uv run python -m evals.eval_rag_pipeline
```

`EVAL_MAX_CASES` controls retriever and RAG Triad case limits; retriever evaluation defaults to 2 and RAG Triad to 11. The generator evaluates the complete faithfulness dataset. The supplied retriever averages do not state their case count and cannot be reproduced by the retriever script's default two-case run (the source precision average is in increments of 0.0625 with two cases). Set `EVAL_MAX_CASES` to the case count used for the baseline when reproducing it. Dataset generation commands are:

```bash
uv run python -m goldens.goldens_generator
uv run python -m goldens.faithfulness_generator --source-dir data/sessions
```

## API

The API prefix is `/api/v1`. FastAPI's interactive schema is available at `/docs`.

| Method | Endpoint                   | Description                                                                               |
| ------ | -------------------------- | ----------------------------------------------------------------------------------------- |
| POST   | `/documents`               | Upload a file as multipart field `file`; returns document metadata and processing status. |
| GET    | `/documents`               | List documents.                                                                           |
| GET    | `/documents/{document_id}` | Get one document or return 404.                                                           |
| DELETE | `/documents/{document_id}` | Delete the document, local file, and associated vectors.                                  |
| POST   | `/chat/ask`                | Ask a question scoped to one or more document IDs.                                        |
| GET    | `/health`                  | Return `{"status":"healthy"}`.                                                            |

Example chat request:

```json
{
    "question": "How does dependency injection work in FastAPI?",
    "document_ids": ["document-id"]
}
```

The response contains `answer` and `sources` with `document_id`, `document_name`, `page_number`, `chunk_index`, and retrieved `content`.

## Local development

Prerequisites: Python 3.14, [uv](https://docs.astral.sh/uv/), Node.js, pnpm, a Pinecone index, a Google API key for embeddings, and an Ollama server/model or Google Gemini chat credentials. LangSmith tracing is enabled by default and the current settings validator requires `LANGSMITH_API_KEY` while tracing is enabled. Set `LANGSMITH_TRACING=false` if you do not want tracing locally.

Backend (terminal one):

```bash
cd server
uv sync
cp .env.example .env
```

Edit `server/.env`: set `PINECONE_API_KEY`, `GOOGLE_API_KEY`, and `LANGSMITH_API_KEY` (or disable tracing). Ensure the configured Pinecone index uses 768-dimensional vectors. For a local Ollama chat model, use `OLLAMA_BASE_URL=http://localhost:11434`; when using Google chat, set `MODEL_PROVIDER=google` and `GOOGLE_API_KEY`.

```bash
uv run uvicorn server.main:app --reload --port 5000
```

Frontend (terminal two):

```bash
cd client
pnpm install --frozen-lockfile
pnpm dev
```

The client `.env.example` sets `VITE_API_BASE_URL=http://localhost:5000/api/v1`. Vite prints the local frontend URL when it starts. To build the client, run `pnpm build`.

## Docker deployment

The backend Dockerfile uses a Python 3.14 slim base and a multi-stage `uv` install, then runs Uvicorn as an unprivileged user on port 5000. The repository Compose file pulls `naman22a/devdocs-api:latest`, maps host port 8080 to container port 5000, reads configuration from `server/.env`, and mounts a named volume at `/app/data` for uploads.

On a host with Docker Compose configured and `server/.env` present:

```bash
docker compose pull api
docker compose up -d --no-build
docker compose ps
```

The API is exposed on `http://localhost:8080`; check `http://localhost:8080/health`. The Compose volume persists uploads; the SQLite URL in the example is `sqlite:///./devdocs.db`, which resolves under the container working directory and is not mounted by this Compose configuration.

## CI/CD and self-hosted infrastructure

`.github/workflows/cicd.yml` runs on pushes to `master` affecting the workflow or `server/**`, and supports manual dispatch. GitHub-hosted Actions builds the backend Docker image from `server/` and pushes `naman22a/devdocs-api:latest` to Docker Hub using repository secrets. A subsequent job runs on a self-hosted Linux x64 runner labeled `devdocs`, pulls the image and restarts the API with Docker Compose on the ThinkPad host. The workflow then lists service status and prints recent API logs if deployment fails. This is a single-host deployment; the workflow does not build or deploy the frontend.

## Repository structure

```text
.
├── .github/workflows/cicd.yml   # Build, publish, and deploy workflow
├── docker-compose.yml           # API container deployment
├── client/                      # React and TypeScript application
├── server/
│   ├── evals/                   # Retriever, generator, and RAG pipeline evals
│   ├── goldens/                 # Synthetic datasets and generators
│   ├── data/docs/               # Evaluation corpus source documents
│   └── src/server/
│       ├── api/                 # FastAPI routes
│       ├── rag/                 # Loading, splitting, embeddings, retrieval, chain
│       ├── services/            # Document and chat orchestration
│       ├── models/              # SQLAlchemy models
│       ├── schemas/             # Request/response schemas
│       ├── config.py            # Environment-backed settings
│       └── main.py              # FastAPI application
└── assets/project.png           # Application screenshot
```
