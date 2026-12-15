import json
import os
import random
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

load_dotenv()

# DeepEval reads this during import, so set it before importing DeepEval modules.
os.environ["DEEPEVAL_PER_ATTEMPT_TIMEOUT_SECONDS_OVERRIDE"] = "600"

from deepeval.models.llms import OllamaModel
from deepeval.synthesizer import Synthesizer

from server.rag.loader import load_document
from server.rag.splitter import split_documents

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DOCS_DIR = PROJECT_ROOT / "data/docs"
OUTPUT_PATH = PROJECT_ROOT / "goldens/retriever_deepeval_goldens.json"
MAX_CONTEXTS = 15
RANDOM_SEED = 42


def load_chunks() -> list[dict[str, str]]:
    """Use the application's loader and splitter so goldens match ingestion."""
    chunks: list[dict[str, str]] = []

    for path in sorted(DOCS_DIR.glob("*.md")):
        documents = load_document(path, document_id=f"eval-{path.stem}")
        for chunk in split_documents(documents):
            if chunk.page_content.strip():
                chunks.append(
                    {
                        "text": chunk.page_content,
                        "source": path.name,
                    }
                )

    return chunks


def read_checkpoint() -> list[dict[str, Any]]:
    if not OUTPUT_PATH.exists():
        return []

    with OUTPUT_PATH.open(encoding="utf-8") as file:
        rows = json.load(file)

    if not isinstance(rows, list):
        raise TypeError(f"Expected a JSON list in {OUTPUT_PATH}")

    return [row for row in rows if is_complete_golden(row)]


def is_complete_golden(golden: Any) -> bool:
    return (
        isinstance(golden, dict)
        and isinstance(golden.get("query"), str)
        and bool(golden["query"].strip())
        and isinstance(golden.get("ideal_answer"), str)
        and bool(golden["ideal_answer"].strip())
        and isinstance(golden.get("source"), str)
        and bool(golden["source"].strip())
        and isinstance(golden.get("context"), list)
        and bool(golden["context"])
        and all(
            isinstance(context, str) and context.strip()
            for context in golden["context"]
        )
    )


def write_checkpoint(rows: list[dict[str, Any]]) -> None:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = OUTPUT_PATH.with_suffix(".json.tmp")
    temporary_path.write_text(
        json.dumps(rows, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    temporary_path.replace(OUTPUT_PATH)


def main() -> None:
    chunks = load_chunks()
    if not chunks:
        raise RuntimeError(f"No Markdown chunks found in {DOCS_DIR}")

    print(f"Loaded {len(chunks)} application chunks")

    rng = random.Random(RANDOM_SEED)
    sample = rng.sample(chunks, min(MAX_CONTEXTS, len(chunks)))
    rows = read_checkpoint()
    completed_contexts = {(row["source"], tuple(row["context"])) for row in rows}

    model = OllamaModel(
        model=os.environ["DEEPEVAL_OLLAMA_MODEL"],
        base_url=os.environ["DEEPEVAL_OLLAMA_BASE_URL"],
    )
    synthesizer = Synthesizer(model=model, async_mode=False)

    for index, chunk in enumerate(sample, start=1):
        context_key = (chunk["source"], (chunk["text"],))
        if context_key in completed_contexts:
            print(f"[{index}/{len(sample)}] Already checkpointed: {chunk['source']}")
            continue

        print(f"[{index}/{len(sample)}] Generating from {chunk['source']}", flush=True)
        try:
            goldens = synthesizer.generate_goldens_from_contexts(
                contexts=[[chunk["text"]]],
                include_expected_output=True,
                max_goldens_per_context=1,
            )
            for golden in goldens:
                row = {
                    "id": f"g{len(rows) + 1:03d}",
                    "query": golden.input,
                    "ideal_answer": golden.expected_output,
                    "source": chunk["source"],
                    "context": [chunk["text"]],
                }
                if not is_complete_golden(row):
                    print("Skipping incomplete golden")
                    continue
                rows.append(row)
                completed_contexts.add(context_key)

            # Write after each context, including a valid empty generation result.
            write_checkpoint(rows)
        except Exception as exc:  # noqa: BLE001
            print(f"Failed to generate golden for context {index}: {exc}", flush=True)

    print(f"\nSaved {len(rows)} complete goldens to {OUTPUT_PATH}")
    print("Manually review all goldens before evaluation.")


if __name__ == "__main__":
    main()
