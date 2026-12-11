# Extra result files behind numbers in the paper

These files back statements in the paper that the per-run tables in `public_benchmarks/` and `policy_pack/` do not cover.

- `diversification_stats.json`: for the test split of each benchmark, how many questions carry two or more distinct values among the retrieved chunks, and on how many questions the diversified context differs from the plain top-8. Per-question rows are under `items`.
- `latency_profile_ramdocs.json`: a 20-question profile of the hosted Nemotron run with retrieval, ranking and generation timed separately.
- `final_heldout_table.md`: the system row scored on the questions that nobody inspected during prompt revision, that is the test split minus the 127 Gemma RAMDocs answers and 40 CONFLICTS opinion items that were read while the prompt was revised. The counts per cell are in the table. The list of inspected question ids was kept in the authors' run notes and is not part of this release.
- `second_judge/`: the 100-answer agreement sample graded by a second LLM judge from another model family. `sample.csv` is what the second judge saw (question, gold and planted answers, required behaviour, the system's decision and answer), `claude_labels.csv` holds its labels, and `key.csv` maps each item back to the dataset, question, generator, system and the first judge's label. The second judge saw neither the system name nor the first judge's label.

No file here contains personal data.
