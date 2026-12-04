# Prompts and judge protocol

Every prompt used in the paper's experiments, verbatim. The system prompts are
rendered from `docresolve/core.py` (the same constants the package runs with), so
the text here is what the generators saw.

| File | Used by |
|---|---|
| `system_docresolve.txt` | DocResolve (hybrid retrieval, answer-and-flag). The resolution policy is the numbered order inside it. |
| `system_ablation_without_commitment.txt` | Ablation "without commitment (first prompt)", hybrid and dense rows |
| `system_ablation_factual_only_corroboration.txt` | Ablation "factual-only corroboration (A)" |
| `system_ablation_refuse_on_conflict.txt` | Ablations "refuse-on-conflict", hybrid and dense rows, and the policy-pack row of the same name |
| `system_control_vanilla_and_hybrid_rag.txt` | Controls "Vanilla RAG" and "Hybrid RAG" (same retriever and generator, no resolution policy) |
| `system_control_direct_cot.txt` | Control "Direct CoT (no retrieval)" |
| `system_verify.txt` | The audit pass that checks a draft against the evidence |
| `user_turn_template.py` | The user turn, as source: evidence formatting (with and without governance signals), the corroboration summary and the final template |
| `repair_turn.txt` | The text appended to the user turn for the single repair call after a validator rejection |
| `judge_system.txt` | System prompt of the three-way judge (FC / PC / Inc) |
| `judge_three_way.py` | The judge script, self-contained. It builds the per-item grading prompt (question, gold answers, the dataset's rubric or the conflict type's required behaviour, the system's decision and answer) and writes labels and a summary per run. |

Two rows have no prompt file of their own. "signals off" uses `system_docresolve.txt`
with the governance signals removed from the evidence block (`include_signals=False`
in `user_turn_template.py`). "cues paraphrased" uses the same prompts on a corpus whose
governance phrases were paraphrased. LlamaIndex and Rankify run with their stock
prompts; only the embedding model and the generator were swapped in, as the baseline
modules' docstrings describe.

Judge usage:

```bash
export NVIDIA_API_KEY=...   # or any OpenAI-compatible endpoint via --base-url
python prompts/judge_three_way.py results/public_benchmarks/<run>_details_<stamp>.csv --judge-model openai/gpt-oss-120b
```

The paper's labels were produced by gpt-oss-120b, self-hosted with vLLM at
temperature 0.
