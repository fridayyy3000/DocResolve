# DocResolve

[![PyPI](https://img.shields.io/pypi/v/docresolve.svg)](https://pypi.org/project/docresolve/)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://github.com/fridayyy3000/DocResolve/blob/main/pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://github.com/fridayyy3000/DocResolve/blob/main/LICENSE)
[![Project page](https://img.shields.io/badge/project-page-245c49.svg)](https://fridayyy3000.github.io/DocResolve/)

Conflict-aware question answering over documents that disagree. DocResolve retrieves,
notices when the sources give different values, **commits to one answer under a stated
resolution order, flags the dissent**, and cites every claim as a verbatim quote you can
open at the sentence in the original PDF, Word or text file.

By Gaurav Najpande and Vivek Gupta.

![DocResolve demo: load twelve disagreeing documents, get a committed answer with the dissent flagged, mark the governing bulletin superseded, and watch the answer re-evaluate](https://raw.githubusercontent.com/fridayyy3000/DocResolve/main/assets/demo.gif)

Vanilla RAG follows the most repeated value, which is how superseded and copied documents
beat the one authoritative source. Refuse-on-conflict systems abstain on exactly the
questions people ask. DocResolve does neither. Governance signals come first (status,
authority, scope), then corroboration counted in distinct documents, then consistency.
Factual disagreements are always resolved, the rejected value is named as rejected, and a
reviewer can override a document's status and watch the answer re-evaluate.

## Install and try it

```bash
pip install docresolve
```

Or the latest commit straight from this repository:

```bash
pip install git+https://github.com/fridayyy3000/DocResolve
```

Then ask the bundled policy pack the question from the demo. The pack ships in this
repository, so clone it for the documents. Generation needs one OpenAI-compatible chat
endpoint. The default is the NVIDIA API catalogue, read from `NVIDIA_API_KEY`. For any
other provider set `OPENAI_API_KEY` plus `DOCRESOLVE_BASE_URL` and `NEMOTRON_MODEL`. A
local model needs only the base URL and the model name (the next section has the exact lines).

```bash
git clone https://github.com/fridayyy3000/DocResolve
export NVIDIA_API_KEY=...
docresolve ask --docs DocResolve/policy_pack "Which defect-rate limit applies to Q4-certified suppliers?"
```

The twelve Q009 documents disagree (0.72%, 0.85%, 1.00%, 1.25%). DocResolve ranks the
active and authoritative bulletin above the three governing policies that repeat 1.00%,
answers 0.72%, and quotes the sentence it came from:

```
FILE                 CLAIM    STATUS             TYPE               SEM     AUTH    FINAL
Q009_source_12.md    0.72%    active_authorit.   policy_bulletin    0.814   1.000   0.577
Q009_source_08.md    1.00%    active             governing_policy   0.864   0.140   0.502
...
Decision : answered
Answer   : The defect-rate limit that applies to Q4-certified suppliers is 0.72%, as stated
           in Meridian Forge's active and authoritative Policy Bulletin ...
Short    : 0.72%
Citations:
  [governing] Q009_source_12.md: "For Q4-certified suppliers, the current requirement is 0.72%."
```

Python 3.10 or newer. Embeddings run locally (`BAAI/bge-small-en-v1.5`, downloaded on
first use, about 130 MB). Generation goes to any OpenAI-compatible chat endpoint, so you
bring either **your own API key** or **a locally hosted model**. Nothing is bundled.

## Bring your own key, or your own model

**Option A, a hosted endpoint with your key.** The default endpoint is the NVIDIA API
catalogue; any OpenAI-compatible provider works.

```bash
export NVIDIA_API_KEY=...                      # NVIDIA API catalogue (default endpoint)
# or
export OPENAI_API_KEY=... DOCRESOLVE_BASE_URL=https://api.openai.com/v1 NEMOTRON_MODEL=gpt-4o-mini
```

**Option B, a model running on your machine.** No key is needed. Point the base URL at
the server and name the model it serves.

```bash
# vLLM
export DOCRESOLVE_BASE_URL=http://localhost:8001/v1 NEMOTRON_MODEL=Qwen/Qwen3-32B
# Ollama
export DOCRESOLVE_BASE_URL=http://localhost:11434/v1 NEMOTRON_MODEL=qwen3:32b
# llama.cpp server
export DOCRESOLVE_BASE_URL=http://localhost:8080/v1 NEMOTRON_MODEL=default
```

`NEMOTRON_THINKING=0` asks the server to turn the model's reasoning mode off (sent as
`chat_template_kwargs`, which vLLM honours and other servers ignore). The same
variables can live in a file: copy [`.env.example`](.env.example) to `demo/.env` for the
browser demo, or pass `--env-file path/to/.env` to the CLI. `.env` files are gitignored.

| Variable | Default | What it does |
|---|---|---|
| `NVIDIA_API_KEY` or `OPENAI_API_KEY` | none | key for a hosted endpoint (not needed for a local server) |
| `DOCRESOLVE_BASE_URL` | `https://integrate.api.nvidia.com/v1` | OpenAI-compatible chat endpoint |
| `NEMOTRON_MODEL` | `nvidia/nemotron-3.5-super-vl-120b-a12b` | chat model name at that endpoint |
| `NEMOTRON_THINKING` | `1` | `0` asks the server to turn the model's reasoning mode off |
| `NEMOTRON_TIMEOUT_S` | `300` | per-request timeout |
| `GOVRAG_EMBED_MODEL` | `BAAI/bge-small-en-v1.5` | local sentence-transformers embedder |
| `GOVRAG_RETRIEVAL` | `hybrid` | `hybrid` (BM25 + dense, RRF) or `dense` |
| `GOVRAG_POLICY` | `answer_and_flag_final` | `answer_and_flag_final`, `answer_and_flag` (first prompt), `strict` (refuse on conflict) |

## Ask a question over a folder

```bash
docresolve ask --docs ./my_policies "Which defect-rate limit applies to Q4-certified suppliers?"
```

```
Decision : answered   (conflict flagged)
Answer   : 0.72%, per the active and authoritative Policy Bulletin ...
Short    : 0.72%
Citations:
  [governing  ] Policy Bulletin.md: "For Q4-certified suppliers, the current requirement is 0.72%."
  [conflicting] FAQ.md: "It answers that Q4-certified suppliers uses 1.00%"
```

`--docs` is searched recursively for `.md`, `.txt`, `.pdf` and `.docx`. `--json` prints the
full result (decision, answer, citations with chunk ids and treatments, competing values,
explanation). `--model`, `--base-url`, `--embed-model`, `--retrieval` and `--policy`
override the environment for one call.

From Python:

```python
from docresolve import load_folder, build_pipeline

pipe = build_pipeline(load_folder("./my_policies"))            # key / base URL from the environment
# pipe = build_pipeline(docs, base_url="http://localhost:11434/v1", model="qwen3:32b")
result = pipe.query("Which defect-rate limit applies to Q4-certified suppliers?")
result["decision"], result["answer"], result["citations"]
```

Ablations are arguments: `policy="answer_and_flag"` (first prompt), `policy="strict"`
(refuse on conflict), `retrieval="dense"`.

## The browser demo

The evidence-review interface (result card, corroboration strip, reader with sentence
highlights in the original file, governance overrides, audit record) is a FastAPI server
in [`demo/`](https://github.com/fridayyy3000/DocResolve/tree/main/demo/).

```bash
git clone https://github.com/fridayyy3000/DocResolve && cd DocResolve
pip install -e ".[server]" -r demo/requirements.txt
cp .env.example demo/.env            # then put your key after NVIDIA_API_KEY=, or set a local base URL
python -m uvicorn main:app --app-dir demo --port 8000
```

A fresh virtual environment is the safest place for the install (`python -m venv .venv`,
then activate it). The server reads `demo/.env` on start, so there is nothing to export.

Open http://localhost:8000/app. Create a workspace, drop in files or a whole folder, ask.
The server ships with the paper's governed policy pack ([`policy_pack/`](https://github.com/fridayyy3000/DocResolve/tree/main/policy_pack/),
30 questions over 360 documents). On first start it also downloads the RAMDocs (MIT) and
CONFLICTS (Apache-2.0) benchmark files from their original hosts into `data/external/`
(about 50 MB, a minute or two), after which the picker loads any of their questions in one
click. Set `DOCRESOLVE_FETCH_BENCHMARKS=0` to skip that, or fetch them yourself:

```bash
python demo/fetch_benchmarks.py
```

| Result card | Reader with the cited sentence highlighted |
|---|---|
| ![Result card](https://raw.githubusercontent.com/fridayyy3000/DocResolve/main/docs/images/fig_result_card.png) | ![Reader](https://raw.githubusercontent.com/fridayyy3000/DocResolve/main/docs/images/fig_reader.png) |

The same question before and after a reviewer marks the policy bulletin superseded. On the
left the bulletin wins under the governance rule, one document against four. On the right it
no longer competes, the four agreeing documents decide under corroboration, and a fifth value
appears as the dissent.

![Resolution panel before and after the override](https://raw.githubusercontent.com/fridayyy3000/DocResolve/main/docs/images/fig_override.png)

Instead of uploading, a folder path typed in the UI is indexed in place. By default only
folders inside the checkout qualify, so the policy pack's path works out of the box. Widen
that with `DOCRESOLVE_ALLOWED_ROOTS=/path/that/may/be/indexed` (comma-separated), or set it
to `off` on a shared server. Offline tests (pytest is in the `dev` extra):

```bash
pip install -e ".[dev]"
python -m pytest -q demo/test_inspectable_evidence.py
```

A Dockerfile is included: `docker build -f demo/Dockerfile -t docresolve-demo .` then
`docker run -p 8000:8000 -e NVIDIA_API_KEY=... docresolve-demo`.

## How it works

![DocResolve pipeline: the documents with their governance cues, the four stages (find the candidates, read off each claim, answer and say why, check the receipts), and the review card where a person can overrule the call](https://raw.githubusercontent.com/fridayyy3000/DocResolve/main/docs/images/pipeline.png)

| Stage | Setting |
|---|---|
| First-stage retrieval | BM25 + dense (`bge-small`), reciprocal-rank fusion, top 30 chunks |
| Reranking | 0.30 semantic + gate × (0.50 authority + 0.20 scope); status, authority and scope read from the documents |
| Conflict diversification | claim values extracted per chunk; duplicates collapsed so every competing value survives; 8 chunks kept |
| Resolution policy | answer-and-flag: governance first, then corroboration counted in distinct documents, then consistency; factual disagreements always resolved; the rejected value named as rejected |
| Validation | every citation must be a retrieved chunk and a verbatim quote, and the answer must not carry a rejected value; one repair, then salvage |

The package in [`docresolve/`](https://github.com/fridayyy3000/DocResolve/tree/main/docresolve/) is the pipeline exactly as evaluated:
`core.py` (ranking, diversification, prompts, validation), `providers.py` (local embedder,
OpenAI-compatible generator), `chunker.py`, `document_parser.py`, `cli.py`.

## Results

Fully correct (FC, higher is better) and incorrect (Inc, lower is better) answer rates
judged by an LLM judge, mean over three generators on two public conflict benchmarks
(RAMDocs test set, CONFLICTS). Same retriever and generator for every row except the
frameworks.

| System | FC ↑ | Inc ↓ |
|---|---|---|
| **DocResolve** (hybrid, answer-and-flag) | **59.2** | **23.8** |
| Hybrid RAG (no resolution policy) | 53.9 | 25.0 |
| Vanilla RAG (dense retrieval) | 51.3 | 27.0 |
| Direct CoT (no retrieval) | 27.3 | 60.0 |
| LlamaIndex, k=8 | 53.8 | 25.9 |
| LlamaIndex, k=2 | 38.2 | 36.9 |
| Rankify | 53.4 | 27.2 |

On the governed policy pack (30 questions, each with one authoritative document against
superseded, draft, out-of-scope and copied ones), DocResolve answers 100% correctly against
56.7% for Hybrid RAG and 70.0% for Vanilla RAG; with the governance signals removed it
falls to 76.7%, which is what the signals are worth. Full tables, per-cell significance
tests and the judge-agreement study are in the paper and under `results/`.

## Prompts and results

Everything behind the paper's tables is in the repository:

- [`prompts/`](https://github.com/fridayyy3000/DocResolve/tree/main/prompts) has every system prompt verbatim, the user turn, the repair turn, the judge prompt and a self-contained judge script.
- [`results/`](https://github.com/fridayyy3000/DocResolve/tree/main/results) has per-item outputs and judge labels for every row, the policy-pack runs, the dev split and the scripts that regenerate the tables.

## Repository layout

```
docresolve/            the pip package: the pipeline as evaluated (CLI: docresolve ask)
demo/                  FastAPI server and browser UI
  main.py              routes, workspaces, overrides, audit record
  demo_benchmarks.py   RAMDocs / CONFLICTS loaders for the picker
  fetch_benchmarks.py  downloads the two benchmarks from their original hosts
  pipeline/            the harness copy of the pipeline plus corpus store and evidence locator
  static/              the UI (plain HTML, CSS, JS)
policy_pack/           the governed policy pack: 30 questions, 360 documents, manifest
prompts/               every prompt verbatim, the judge prompt and the judge script
results/               per-item outputs and judge labels for every table row, table scripts
docs/                  project website (GitHub Pages)
.env.example           every variable the CLI and the demo read
```

## Data and licences

Code is MIT. The policy pack is synthetic (fictional companies and policies) and released
under the same licence. RAMDocs (MIT) and CONFLICTS (Apache-2.0) are downloaded from their
original hosts by `demo/fetch_benchmarks.py` and keep their own licences; the benchmark
files are not redistributed here, though the result files under `results/` carry the
questions and gold answers of the evaluated items.
