# FiQA token length stats

Generated 2026-12-23 by `python -m hybrid_search.commands.fiqa_length_stats`.
Tokenizer: `BAAI/bge-small-en-v1.5`, special tokens counted, no truncation.
Percentiles: linear interpolation between closest ranks (numpy "linear").

| Metric | Value |
|---|---|
| Documents | 57,638 |
| Median tokens | 120.0 |
| p95 tokens | 481.0 |
| Max tokens | 3,599 |
| Over 512 tokens | 2,417 (4.19%) |

**D8:** 4.19% of documents exceed 512 tokens,
below 5 %: no chunking (each document is one chunk).

## Source
FiQA-2018 (Maia et al., 2018) via the BEIR benchmark (Thakur et al., 2021),
https://github.com/beir-cellar/beir. Used for non-commercial, educational purposes only.
The dataset is downloaded by a script and is not part of this repository.
