import json
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

load_dotenv()

# DeepEval reads this during import, so set it before importing DeepEval modules.
os.environ["DEEPEVAL_PER_ATTEMPT_TIMEOUT_SECONDS_OVERRIDE"] = "600"

from deepeval.metrics import ContextualPrecisionMetric, ContextualRecallMetric
from deepeval.models.llms import OllamaModel
from deepeval.test_case import LLMTestCase

from server.config import settings
from server.rag.retriever import DEFAULT_RETRIEVAL_K, get_retriever

PROJECT_ROOT = Path(__file__).resolve().parents[1]
GOLDEN_PATH = PROJECT_ROOT / "goldens/retriever_deepeval_goldens.json"
MAX_CASES = int(os.getenv("EVAL_MAX_CASES", "2"))

JUDGE_MODEL = OllamaModel(
    model=os.environ["DEEPEVAL_OLLAMA_MODEL"],
    base_url=os.environ["DEEPEVAL_OLLAMA_BASE_URL"],
)


def load_goldens() -> list[dict[str, Any]]:
    with GOLDEN_PATH.open(encoding="utf-8") as file:
        goldens = json.load(file)

    if not isinstance(goldens, list):
        raise TypeError("Golden dataset must be a JSON list")

    complete = [golden for golden in goldens if is_complete_golden(golden)]
    if not complete:
        raise RuntimeError("Golden dataset contains no complete examples")
    if len(complete) != len(goldens):
        print(f"Skipping {len(goldens) - len(complete)} incomplete goldens")
    return complete


def is_complete_golden(golden: Any) -> bool:
    return (
        isinstance(golden, dict)
        and isinstance(golden.get("id"), str)
        and isinstance(golden.get("query"), str)
        and bool(golden["query"].strip())
        and isinstance(golden.get("ideal_answer"), str)
        and bool(golden["ideal_answer"].strip())
        and isinstance(golden.get("source"), str)
        and bool(golden["source"].strip())
        and isinstance(golden.get("context"), list)
        and bool(golden["context"])
        and all(isinstance(item, str) and item.strip() for item in golden["context"])
    )


def build_metrics():
    return [
        ContextualRecallMetric(
            threshold=None,
            model=JUDGE_MODEL,
            include_reason=True,
            async_mode=False,
        ),
        ContextualPrecisionMetric(
            threshold=None,
            model=JUDGE_MODEL,
            include_reason=True,
            async_mode=False,
        ),
    ]


def run_metrics(test_case: LLMTestCase, metrics=None) -> dict[str, float]:
    scores: dict[str, float] = {}
    for metric in metrics or build_metrics():
        metric.measure(test_case)
        scores[metric.__class__.__name__] = metric.score
        print(f"\n{metric.__class__.__name__}")
        print(f"Score: {metric.score}")
        print(f"Reason: {metric.reason}")
    return scores


def print_golden(golden: dict[str, Any]) -> None:
    print(f"Golden ID: {golden['id']}")
    print(f"Question: {golden['query']}")
    print(f"Expected answer: {golden['ideal_answer']}")
    print(f"Expected source: {golden['source']}")


def oracle_test(golden: dict[str, Any], metrics) -> dict[str, float]:
    """Check the judge against the original source context, without Pinecone."""
    print("\n" + "=" * 80)
    print("ORACLE TEST (ground-truth context only)")
    print("=" * 80)
    print_golden(golden)

    test_case = LLMTestCase(
        input=golden["query"],
        expected_output=golden["ideal_answer"],
        actual_output=golden["ideal_answer"],
        retrieval_context=golden["context"],
    )
    return run_metrics(test_case, metrics)


def evaluate_retriever(goldens: list[dict[str, Any]], metrics) -> list[dict[str, Any]]:
    retriever = get_retriever(
        k=DEFAULT_RETRIEVAL_K,
        namespace=settings.pinecone_eval_namespace,
    )
    results = []

    for golden in goldens:
        print("\n" + "=" * 80)
        print_golden(golden)
        retrieved_docs = retriever.invoke(golden["query"])
        print(f"Number of retrieved chunks: {len(retrieved_docs)}")

        if not retrieved_docs:
            raise RuntimeError(
                "Evaluation retriever returned no documents from namespace "
                f"{settings.pinecone_eval_namespace!r}. Ingest data/docs first."
            )

        retrieval_context = []
        source_matches = []
        for rank, doc in enumerate(retrieved_docs, start=1):
            print(f"\n--- Retrieved chunk {rank} ---")
            print(f"Metadata: {doc.metadata}")
            print(f"Content:\n{doc.page_content}")
            retrieval_context.append(doc.page_content)

            source = (
                doc.metadata.get("document_name")
                or doc.metadata.get("source")
                or doc.metadata.get("filename")
                or ""
            )
            source_matches.append(
                Path(str(source)).name.casefold() == golden["source"].casefold()
            )

        source_hit = int(any(source_matches))
        source_precision = sum(source_matches) / DEFAULT_RETRIEVAL_K
        print(f"\nSource Hit@{DEFAULT_RETRIEVAL_K}: {source_hit}")
        print(f"Source Precision@{DEFAULT_RETRIEVAL_K}: {source_precision:.2f}")

        test_case = LLMTestCase(
            input=golden["query"],
            expected_output=golden["ideal_answer"],
            actual_output="Retriever-only evaluation; generator was not run.",
            retrieval_context=retrieval_context,
        )
        scores = run_metrics(test_case, metrics)

        results.append(
            {
                "id": golden["id"],
                "query": golden["query"],
                "source_hit": source_hit,
                "source_precision": source_precision,
                **scores,
            }
        )

    return results


def main() -> None:
    if MAX_CASES <= 0:
        raise ValueError("EVAL_MAX_CASES must be greater than zero")

    goldens = load_goldens()
    metrics = build_metrics()

    # First establish whether the judge scores known-good source context sensibly.
    oracle_test(goldens[0], metrics)
    results = evaluate_retriever(goldens[:MAX_CASES], metrics)

    print("\n" + "=" * 80)
    print("FINAL RESULTS")
    print("=" * 80)
    for metric_name in (
        "source_hit",
        "source_precision",
        "ContextualRecallMetric",
        "ContextualPrecisionMetric",
    ):
        average = sum(result[metric_name] for result in results) / len(results)
        print(f"{metric_name}: {average:.4f}")


if __name__ == "__main__":
    main()
