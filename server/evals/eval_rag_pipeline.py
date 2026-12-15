"""Evaluate the application's chat RAG flow against the faithfulness goldens.

Run from the project root with:
    uv run python -m evals.eval_rag_pipeline
"""

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

# DeepEval reads this setting during import.
os.environ["DEEPEVAL_PER_ATTEMPT_TIMEOUT_SECONDS_OVERRIDE"] = "600"

from deepeval import evaluate
from deepeval.metrics import (
    AnswerRelevancyMetric,
    ContextualRelevancyMetric,
    FaithfulnessMetric,
)
from deepeval.models.llms import OllamaModel
from deepeval.test_case import LLMTestCase
from sqlalchemy import select

from evals.harness import load_goldens, print_summary, summarize_by_metric
from server.database import SessionLocal, create_db_tables
from server.models.document import Document
from server.services.chat_service import chat

GOLDEN_PATH = PROJECT_ROOT / "goldens/faithfulness_dataset.json"
THRESHOLD = 0.7
MAX_CASES = int(os.getenv("EVAL_MAX_CASES", "11"))

JUDGE_MODEL = OllamaModel(
    model=os.environ["DEEPEVAL_OLLAMA_MODEL"],
    base_url=os.environ["DEEPEVAL_OLLAMA_BASE_URL"],
)


def run() -> dict:
    if MAX_CASES <= 0:
        raise ValueError("EVAL_MAX_CASES must be greater than zero")

    goldens = load_goldens(str(GOLDEN_PATH))
    if not isinstance(goldens, list) or not goldens:
        raise RuntimeError(f"No goldens found in {GOLDEN_PATH}")

    create_db_tables()
    test_cases = []
    with SessionLocal() as db:
        # The chat service requires selected, completed application documents.
        documents = db.scalars(
            select(Document).where(Document.status == "completed")
        ).all()
        document_ids = [document.id for document in documents]
        if not document_ids:
            raise RuntimeError(
                "No completed application documents found in the database. "
                "Upload/ingest documents before evaluating the RAG pipeline."
            )

        print(f"Evaluating against {len(document_ids)} completed application documents")
        for golden in goldens[:MAX_CASES]:
            query = golden.get("query")
            if not isinstance(query, str) or not query.strip():
                print(
                    f"Skipping golden with missing query: {golden.get('id', '<unknown>')}"
                )
                continue

            print(f"\nGolden {golden.get('id', '<unknown>')}: {query}")
            if golden.get("source_sessions"):
                print(f"Expected source sessions: {golden['source_sessions']}")

            # Use the same service path as the chat endpoint. Its returned
            # sources contain the actual chunks used to produce the answer.
            result = chat(db=db, question=query, document_ids=document_ids)
            retrieved_sources = result["sources"]
            if not retrieved_sources:
                raise RuntimeError(
                    f"Chat returned no retrieved sources for golden "
                    f"{golden.get('id', '<unknown>')}: {query}"
                )

            for rank, source in enumerate(retrieved_sources, start=1):
                print(
                    f"Retrieved {rank}: {source.get('document_name')} "
                    f"(page={source.get('page_number')}, "
                    f"chunk={source.get('chunk_index')})"
                )

            retrieval_context = [
                source["content"]
                for source in retrieved_sources
                if isinstance(source.get("content"), str) and source["content"].strip()
            ]
            if not retrieval_context:
                raise RuntimeError(
                    f"Chat returned no chunk content for golden "
                    f"{golden.get('id', '<unknown>')}"
                )

            test_cases.append(
                LLMTestCase(
                    input=query,
                    actual_output=result["answer"],
                    retrieval_context=retrieval_context,
                )
            )

    if not test_cases:
        raise RuntimeError("No valid test cases were created")

    metrics = [
        ContextualRelevancyMetric(
            threshold=THRESHOLD,
            model=JUDGE_MODEL,
            include_reason=True,
            async_mode=False,
        ),
        FaithfulnessMetric(
            threshold=THRESHOLD,
            model=JUDGE_MODEL,
            include_reason=True,
            async_mode=False,
        ),
        AnswerRelevancyMetric(
            threshold=THRESHOLD,
            model=JUDGE_MODEL,
            include_reason=True,
            async_mode=False,
        ),
    ]

    result = evaluate(test_cases=test_cases, metrics=metrics)
    return summarize_by_metric(result)


if __name__ == "__main__":
    print_summary("rag_pipeline", run())
