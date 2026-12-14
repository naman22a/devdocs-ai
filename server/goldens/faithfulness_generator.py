"""Generate faithfulness examples from Markdown session transcripts.

Expected input layout: one Markdown transcript per session, with the filename
stem serving as the source session ID (for example, sessions/1.md).
"""

import argparse
import json
import os
import random
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

# DeepEval reads this during import, so set it before importing DeepEval modules.
os.environ["DEEPEVAL_PER_ATTEMPT_TIMEOUT_SECONDS_OVERRIDE"] = "600"

from deepeval.models.llms import OllamaModel
from deepeval.synthesizer import Synthesizer

from server.rag.loader import load_document
from server.rag.splitter import split_documents

OUTPUT_PATH = PROJECT_ROOT / "goldens/faithfulness_dataset.json"
MAX_CONTEXTS = 15
CONTEXT_WINDOW_CHUNKS = 2
RANDOM_SEED = 42


def is_complete_example(example: Any) -> bool:
    return (
        isinstance(example, dict)
        and isinstance(example.get("id"), str)
        and isinstance(example.get("query"), str)
        and bool(example["query"].strip())
        and isinstance(example.get("ideal_context"), list)
        and bool(example["ideal_context"])
        and all(
            isinstance(context, str) and context.strip()
            for context in example["ideal_context"]
        )
        and isinstance(example.get("source_sessions"), list)
        and bool(example["source_sessions"])
        and all(
            isinstance(session, str) and session.strip()
            for session in example["source_sessions"]
        )
    )


def read_checkpoint() -> list[dict[str, Any]]:
    if not OUTPUT_PATH.exists():
        return []
    with OUTPUT_PATH.open(encoding="utf-8") as file:
        examples = json.load(file)
    if not isinstance(examples, list):
        raise TypeError(f"Expected a JSON list in {OUTPUT_PATH}")
    return [example for example in examples if is_complete_example(example)]


def write_checkpoint(examples: list[dict[str, Any]]) -> None:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = OUTPUT_PATH.with_suffix(".json.tmp")
    temporary_path.write_text(
        json.dumps(examples, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    temporary_path.replace(OUTPUT_PATH)


def make_context_windows(source_dir: Path) -> list[dict[str, Any]]:
    if not source_dir.is_dir():
        raise FileNotFoundError(
            f"Transcript directory not found: {source_dir}\n"
            "Provide a directory containing one Markdown transcript per session."
        )

    windows = []
    for path in sorted(source_dir.glob("*.md")):
        session_id = path.stem
        documents = load_document(path, document_id=f"session-{session_id}")
        chunks = split_documents(documents)
        for start in range(0, len(chunks), CONTEXT_WINDOW_CHUNKS):
            context = [
                chunk.page_content
                for chunk in chunks[start : start + CONTEXT_WINDOW_CHUNKS]
                if chunk.page_content.strip()
            ]
            if context:
                windows.append(
                    {
                        "context": context,
                        "source_session": session_id,
                    }
                )

    return windows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--source-dir",
        type=Path,
        default=PROJECT_ROOT / "data/sessions",
        help="Directory of Markdown transcripts; each filename stem is its session ID.",
    )
    parser.add_argument(
        "--max-contexts",
        type=int,
        default=int(os.getenv("DEEPEVAL_MAX_CONTEXTS", str(MAX_CONTEXTS))),
    )
    args = parser.parse_args()
    if args.max_contexts <= 0:
        raise ValueError("--max-contexts must be greater than zero")

    source_dir = args.source_dir
    if not source_dir.is_absolute():
        source_dir = PROJECT_ROOT / source_dir

    windows = make_context_windows(source_dir)
    if not windows:
        raise RuntimeError(f"No transcript chunks found in {source_dir}")

    rng = random.Random(RANDOM_SEED)
    sample = rng.sample(windows, min(args.max_contexts, len(windows)))
    examples = read_checkpoint()
    completed = {
        (tuple(item["source_sessions"]), tuple(item["ideal_context"]))
        for item in examples
    }

    model = OllamaModel(
        model=os.environ["DEEPEVAL_OLLAMA_MODEL"],
        base_url=os.environ["DEEPEVAL_OLLAMA_BASE_URL"],
    )
    synthesizer = Synthesizer(model=model, async_mode=False)

    for index, item in enumerate(sample, start=1):
        context = item["context"]
        session_id = item["source_session"]
        checkpoint_key = ((session_id,), tuple(context))
        if checkpoint_key in completed:
            print(f"[{index}/{len(sample)}] Already checkpointed: session {session_id}")
            continue

        print(
            f"[{index}/{len(sample)}] Generating from session {session_id}", flush=True
        )
        try:
            goldens = synthesizer.generate_goldens_from_contexts(
                contexts=[context],
                include_expected_output=False,
                max_goldens_per_context=1,
            )
            for golden in goldens:
                example = {
                    "id": f"f{len(examples) + 1:03d}",
                    "query": golden.input,
                    "ideal_context": context,
                    "source_sessions": [session_id],
                }
                if not is_complete_example(example):
                    print("Skipping incomplete example")
                    continue
                examples.append(example)
                completed.add(checkpoint_key)
            write_checkpoint(examples)
        except Exception as exc:  # noqa: BLE001
            print(f"Failed to generate example {index}: {exc}", flush=True)

    print(f"Saved {len(examples)} examples to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
