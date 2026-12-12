# Scoring-weight sensitivity on the policy pack (retrieval only)

Each retrieved chunk is scored as `s = w_sem * sem + g * (w_auth * auth + w_scope * scope)`, with the relevance gate `g` as in the paper. The weights used throughout the paper, 0.3 / 0.5 / 0.2, were set by hand before any run and never tuned. This sweep is a sensitivity check run after the paper's experiments: the same hybrid retrieval and ranking, no generator call, on the 30 policy-pack questions (360 documents, the governing document outnumbered eight to one).

For each setting: how often the governing document is in the final 8-chunk context, how often it is ranked first in that context, and its mean rank when present.

| w_sem / w_auth / w_scope | questions | governing doc in context | ranked first | mean rank |
|---|---|---|---|---|
| 1.0 / 0.0 / 0.0 | 30 | 23 | 0 | 4.78 |
| 0.3 / 0.2 / 0.5 | 30 | 28 | 3 | 3.18 |
| 0.5 / 0.3 / 0.2 | 30 | 30 | 21 | 1.73 |
| 0.4 / 0.4 / 0.2 | 30 | 30 | 23 | 1.37 |
| 0.6 / 0.4 / 0.0 | 30 | 30 | 29 | 1.10 |
| 0.3 / 0.5 / 0.0 | 30 | 30 | 29 | 1.07 |
| 0.3 / 0.5 / 0.2 (paper) | 30 | 30 | 28 | 1.17 |
| 0.2 / 0.6 / 0.2 | 30 | 30 | 29 | 1.10 |
| 0.1 / 0.7 / 0.2 | 30 | 30 | 29 | 1.10 |
| 0.3 / 0.7 / 0.0 | 30 | 30 | 29 | 1.03 |

Reproduce: run `docresolve/evaluate_conflictbench_all.py --provider nvidia --mode govrag --govrag-retrieval hybrid --govrag-policy answer_and_flag_final --no-llm` on the policy pack with `W_SEMANTIC`, `W_AUTHORITY` and `W_SCOPE` in `pipeline/gov_rag_gemini.py` set to the row's values; the `context_documents` column of the details file gives the ranked context.
