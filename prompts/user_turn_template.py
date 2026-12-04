# The user turn, exactly as built by docresolve/core.py (verbatim source).

def format_evidence(candidates, include_signals=True):
    """Format candidates as numbered evidence blocks.

    ``include_signals=False`` omits the inferred status/type/authority/scope
    lines so a plain-RAG baseline sees only the passages themselves.
    """
    parts = []

    for i, c in enumerate(candidates, 1):
        chunk_label = f" (chunk {c.chunk_index + 1})" if c.chunk_index is not None else ""
        text = c.text if len(c.text) <= 6000 else c.text[:6000] + "..."
        signal_lines = ""
        if include_signals:
            signal_lines = (
                f"Inferred status: {c.status}\n"
                f"Inferred type: {c.doc_type}\n"
                f"Inferred authority signal: {c.authority_score:.3f}\n"
                f"Scope similarity (not proof of applicability): {c.scope_score:.3f}\n"
            )
        parts.append(f"""Evidence {i}{chunk_label}:
Chunk ID: {c.chunk_id}
Document ID: {c.document_id}
Filename: {c.filename}
{signal_lines}Location: {format_location(c.page_start, c.page_end, c.section)}

Content:
{text}

{'-'*80}
""")

    return "\n".join(parts)


def corroboration_summary(candidates):
    """Count, per extracted numeric claim, how many distinct documents carry it.

    A cheap, deterministic corroboration aid for the answer-and-flag policy:
    only claim-bearing (numeric) passages are counted, by filename, so the model
    can see e.g. "3,559: 2 documents; 10,000: 1 document". Returns "" when no
    claim appears in more than one competing form.
    """
    by_claim = defaultdict(set)
    for c in candidates:
        key = normalize_claim(c.claim)
        if key != "NO_CLAIM":
            by_claim[key].add(c.filename)
    if len(by_claim) < 2:
        return ""
    lines = sorted(((len(fs), claim) for claim, fs in by_claim.items()), reverse=True)
    return "Corroboration (numeric claims, distinct documents; count aid only):\n" + "\n".join(
        f"- {claim}: {n} document{'s' if n != 1 else ''}" for n, claim in lines
    )


def build_user_prompt(question, candidates, context=None, include_signals=True, corroboration=False):
    """Build the user turn sent to the generator (shared across providers)."""
    evidence_text = format_evidence(candidates, include_signals=include_signals)
    return f"""Question: {question}

Case context (user-provided, potentially incomplete):
{json.dumps(context or {}, ensure_ascii=True)}

Retrieved Evidence:

{evidence_text}
{(corroboration_summary(candidates) + chr(10) + chr(10)) if corroboration else ""}Analyze the evidence and provide your answer in JSON format."""
