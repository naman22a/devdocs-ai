# How to run

```bash
uv run uvicorn server.main:app --reload --port 5000
```

## Retriever Evaluation Results

```bash
source_hit: 1.0000
source_precision: 0.9688
ContextualRecallMetric: 0.8125
ContextualPrecisionMetric: 0.8750
```

## Generator Evaluation Results

```bash
============================================================
generator  (per-metric summary)
============================================================
  Faithfulness               pass_rate=   73%  avg=0.86  n=11
  Answer Relevancy           pass_rate=   91%  avg=0.93  n=11
============================================================
```

## RAG Traid

```bash
╭──────────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ Aggregate Metrics                                                                                        │
│                                                                                                          │
│  Metric                        ┃ Average Score       ┃ Pass Rate                              ┃ Total    │
│ ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━ │
│  Contextual Relevancy          │ 0.33                │ 9.09% | passed=1 | failed=10           │ 11       │
│  Faithfulness                  │ 0.86                │ 81.82% | passed=9 | failed=2           │ 11       │
│  Answer Relevancy              │ 0.88                │ 81.82% | passed=9 | failed=2           │ 11       │
╰──────────────────────────────────────────────────────────────────────────────────────────────────────────╯
```
