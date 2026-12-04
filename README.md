# Polish Neuro-Symbolic Contract Auditor (`audytor_kancelaryjny`)

**100% Local (Offline) Neuro-Symbolic Contract Auditing & Kleene Three-Valued Verification for Polish Law and the EU AI Act**  
Author: **Paweł Włodarczyk** — Independent Researcher | [CodeWorks](https://codeworks-it.pl)

[![Zenodo Preprint](https://img.shields.io/badge/Zenodo-Preprint%20(EN%20%2B%20PL)-1682D4.svg)](https://zenodo.org/records/24833816)
[![Hugging Face Model](https://img.shields.io/badge/Hugging%20Face-Bielik--4.5B%20GGUF-FFD21E.svg)](https://huggingface.co/empios/bielik-4.5b-neuro-audytor-q4_k_m)
[![Code License: MIT](https://img.shields.io/badge/Code%20License-MIT-blue.svg)](LICENSE)
[![Model License: Apache 2.0](https://img.shields.io/badge/Model%20License-Apache%202.0-green.svg)](https://huggingface.co/empios/bielik-4.5b-neuro-audytor-q4_k_m)
[![CodeWorks](https://img.shields.io/badge/CodeWorks-codeworks--it.pl-1E3A5F.svg)](https://codeworks-it.pl)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB.svg)](#quick-start)

📄 **Published Preprint & Model Artifacts:**
- **Preprint on Zenodo (EN + PL PDF):** [https://zenodo.org/records/24833816](https://zenodo.org/records/24833816)
  - Local mirror — **English Preprint (6 pp.):** [`paper/neuro_symbolic_legal_ai_arxiv_paper.pdf`](paper/neuro_symbolic_legal_ai_arxiv_paper.pdf) ([Typst source](paper/neuro_symbolic_legal_ai_arxiv_paper.typ))
  - Local mirror — **Polish Article (8 pp., pełny artykuł PL):** [`paper/artykul_pl.pdf`](paper/artykul_pl.pdf) ([Typst source](paper/artykul_pl.typ))
- **Model Weights on Hugging Face (`Q4_K_M` GGUF, 2.88 GB, Apache 2.0):** [`empios/bielik-4.5b-neuro-audytor-q4_k_m`](https://huggingface.co/empios/bielik-4.5b-neuro-audytor-q4_k_m) (`bielik_neuro_audytor_q4_k_m.gguf`, derived from [`speakleash/Bielik-4.5B-v3.0-Instruct`](https://huggingface.co/speakleash/Bielik-4.5B-v3.0-Instruct))

---

## Overview

Deploying Small Language Models (SLMs) locally preserves legal privilege (*tajemnica zawodowa*), yet standalone quantized 4B-class models frequently invert numerical bounds (`48h < 72h`), lose track of civil-code double negations, suffer non-ASCII JSON key drift under generic `dict` GBNF grammars (`50.0%–54.2%` valid keys), and hallucinate illegal carve-outs (*"chyba że strony postanowią inaczej"*) during Auto-Redlining.

This repository provides a **100% offline, end-to-end neuro-symbolic contract review pipeline** (`DOCX` / `PDF` / `TXT` -> `HTML` + `JSON` + native Microsoft Word margin comments `.docx`) combining:
1. **[`empios/bielik-4.5b-neuro-audytor-q4_k_m`](https://huggingface.co/empios/bielik-4.5b-neuro-audytor-q4_k_m) (`Q4_K_M` GGUF, 2.88 GB, Apache 2.0)** — DAPO-GRPO adaptation of [`speakleash/Bielik-4.5B-v3.0-Instruct`](https://huggingface.co/speakleash/Bielik-4.5B-v3.0-Instruct) served locally via `llama.cpp` (`/completion`) with **Flat Dynamic Per-Rule GBNF Schemas** (`100.0%` ASCII key fidelity, zero C++ `$defs` stack faults, CoT-first field ordering).
2. **16 Codified Polish & EU Statutory Rules (*Rules-as-Code*)** spanning the Polish Civil Code (`KC`), Copyright Law (`PrAut`), Payment Delays Act (`art. 7 ust. 2a` & `art. 9a`), GDPR (`RODO`), the `EU AI Act` (`Arts. 12, 25, 50`), Labor Code (`KP`), and `UOKiK` abusive clauses (`art. 385^3 KC`).
3. **Kleene Strong Three-Valued Statutory Compiler ($K_3 = \{0, 1, \bot\}$):** Instead of guessing unstated facts (e.g., SME vs. large-enterprise status or employee tenure), the compiler evaluates `ZGODNE` / `NARUSZENIE` / `WYMAGA_UZUPELNIENIA_FAKTOW` and emits targeted control questions for legal counsel.
4. **Oracle-Free Two-Stage Multi-Label Router + Cross-Reference Resolver (`§ X / ust. Y`):** Rejects `~89%` neutral clauses at zero GPU cost and injects referenced subclauses before neural extraction.
5. **Closed-Loop `Verify-the-Redline` Guard:** Re-audits every proposed replacement clause through an *ius cogens* waiver detector and the symbolic compiler, falling back to curated statutory templates whenever a neural rewrite fails verification.

---

## Key Empirical Results (RTX 3090, `Q4_K_M`)

### 1. Clause-Level Controlled Ablations (`N=120` In-Dist & `N=48` Disjoint OOD)
| Model & Decoding Regime | Hybrid Acc. | Exact JSON Keys | Num. Compiler Acc. | Mean Latency |
|---|---:|---:|---:|---:|
| Base `Bielik-4.5B` — Mode A (generic `dict`) | 70.0% (In-Dist) / 79.2% (OOD) | 50.0% / 52.1% | 64.0% / 80.0% | 1205 / 1149 ms |
| **Base `Bielik-4.5B` — Mode C (Flat GBNF + CoT)** | **91.7%** / **91.7%** | **100.0%** | 98.0% / 95.0% | 2243 / 1693 ms |
| **DAPO-GRPO `Bielik-4.5B` — Mode C (150 steps, 0 human labels)** | **91.7%** / **91.7%** | **100.0%** | **98.0% / 100.0%** | **1488 / 1517 ms** (`1.51x` faster) |

### 2. Full-Document Oracle-Free & In-the-Wild Evaluation
| Evaluation Suite (No `rule_id` Oracle) | Segmented Clauses | Neutral Filtered | Primary Result | Wall Time |
|---|---:|---:|---|---:|
| **Controlled 4-Contract E2E Suite** (`DOCX`/`PDF`/`TXT`, 16 rules) | 28 | 100.0% (`6/6`) | **100.0%** router recall (`22/22`), **90.9%** exact $K_3$ (`20/22`) | 89.7 s |
| **`gov.pl` `fe_design_system.pdf`** *(14 pp., no cross-ref resolver)* | 118 | 88.1% (`104`) | `8` false-positive violations on split `§ 10` subclauses | 58.2 s |
| **`gov.pl` `fe_design_system.pdf`** *(14 pp., +`§/ust.` resolver)* | 124 | 88.7% (`110`) | **0 false violations**, `13` OK, `1` `DO_WERYF.` (5+5 yr auto-renewal) | **39.2 s** |
| **All 4 Authentic `gov.pl` IT & DPA Contracts** (`74` pages PDF) | 528 | **88.6%** (`468`) | `37` OK, `16` `DO_WERYF.` (incl. Art. 9a assignment ban), `7` flagged | **167.3 s** |
| **`PAC / UOKiK` Consumer Transfer** (`n=28`, `abusive-clauses-pl`) | 28 | — | `40.0%` recall / `69.2%` safe specificity (B2C negligence & role-flip limits) | 44.1 s |

---

## Repository Structure

```text
audytor_kancelaryjny/
├── paper/                         # Preprint PDFs (Zenodo mirror), Typst sources (.typ), BibTeX & HF model card
├── src/audytor/
│   ├── config.py                  # Configurable paths (env vars AUDYTOR_MODEL_PATH / AUDYTOR_SERVER_EXE) & decoding settings
│   ├── llm/                       # Managed llama-server (/completion) & flat ASCII GBNF schemas
│   ├── ingestion/                 # DOCX/PDF parsers, §/ust. segmenter & global preamble extractor
│   ├── rules/                     # 16 statutory rules, Kleene K3 compiler & 2-stage multi-label router
│   ├── audit/                     # Orchestrator, cross-reference resolver & Verify-the-Redline loop
│   ├── reporting/                 # HTML, JSON, native Word (.docx) margin comments & batch summaries
│   └── cli.py                     # CLI entrypoint (audytor-umow)
├── data/
│   ├── clause_benchmarks/         # legal_dataset_600.jsonl (N=600) & ood_realistic_48.jsonl (N=48 OOD)
│   └── benchmark_contracts/       # Multi-clause E2E contract generator & ground_truth.json
├── scripts/                       # Reproducible E2E & real-world PAC/UOKiK evaluation runners
└── tests/                         # Unit tests (Kleene K3 compiler, flat GBNF, DOCX/PDF, redline guard)
```

---

## Quick Start

### 1. Installation
```powershell
python -m venv .venv
.\.venv\Scripts\pip install -e ".[dev]"
```

### 2. Download the Quantized Model from Hugging Face (`Q4_K_M`, 2.88 GB)
Install the [Hugging Face CLI](https://huggingface.co/docs/huggingface_hub/guides/cli) (`pip install huggingface_hub`) and download `bielik_neuro_audytor_q4_k_m.gguf` from [`empios/bielik-4.5b-neuro-audytor-q4_k_m`](https://huggingface.co/empios/bielik-4.5b-neuro-audytor-q4_k_m):

```powershell
hf download empios/bielik-4.5b-neuro-audytor-q4_k_m bielik_neuro_audytor_q4_k_m.gguf --local-dir ./models
```

### 3. CLI Usage (100% Offline)
Provide a local [`llama.cpp`](https://github.com/ggml-org/llama.cpp) server binary (`llama-server` on `PATH`, via `--server-exe`, or via `AUDYTOR_SERVER_EXE`) and the downloaded GGUF model (defaults to `./models/bielik_neuro_audytor_q4_k_m.gguf` or `AUDYTOR_MODEL_PATH`):

```powershell
# List all 16 codified Polish & EU statutory rules
.\.venv\Scripts\audytor-umow rules

# Audit a single contract (.docx / .pdf / .txt) -> HTML + JSON + Word .docx with margin comments
.\.venv\Scripts\audytor-umow audit "contract.docx" `
  --model ".\models\bielik_neuro_audytor_q4_k_m.gguf" `
  --server-exe "llama-server" `
  --out-dir ".\results"

# Batch-audit an entire matter folder on a single warm GPU server -> podsumowanie_sprawy.html/csv
.\.venv\Scripts\audytor-umow batch ".\contracts_folder" --priority-b2b-only --out-dir ".\matter_report"
```

You can also connect to an already running `llama-server` instance with `--endpoint http://127.0.0.1:8089`.

### 4. Tests & Benchmarks
```powershell
.\.venv\Scripts\pytest -v
.\.venv\Scripts\python scripts\run_e2e_benchmark.py --model ".\models\bielik_neuro_audytor_q4_k_m.gguf"
```

---

## Model Attribution & Licenses

- **Repository Code & Symbolic Compiler:** Released under the **MIT License** ([`LICENSE`](LICENSE)).
- **Quantized Model Weights (`bielik_neuro_audytor_q4_k_m.gguf`, `Q4_K_M`, 2.88 GB):** Released on Hugging Face at [`empios/bielik-4.5b-neuro-audytor-q4_k_m`](https://huggingface.co/empios/bielik-4.5b-neuro-audytor-q4_k_m) under the **Apache License 2.0**, derived from the upstream base model **[`speakleash/Bielik-4.5B-v3.0-Instruct`](https://huggingface.co/speakleash/Bielik-4.5B-v3.0-Instruct)** (Apache License 2.0, SpeakLeash & ACK Cyfronet AGH). Modifications by Paweł Włodarczyk (CodeWorks): 150-step zero-human-data DAPO-GRPO QLoRA adaptation on deterministic statutory compiler rewards, BF16 merge, and `Q4_K_M` GGUF quantization.

---

## Legal Disclaimer (*Zastrzeżenie prawne*)
This software and accompanying model are intended **exclusively as a technical research and contract-triage support tool** (*wsparcie techniczne*) and do **not** constitute legal advice (*nie stanowią porady prawnej*). Outputs may contain errors or omissions. Every finding, control question, and suggested replacement clause requires independent verification and approval by a qualified lawyer (*radca prawny* or *adwokat*).

---

## Citation
If you use this software, the symbolic compiler, the benchmark suite, or the quantized model, please cite the Zenodo preprint:

```bibtex
@misc{wlodarczyk2026neurosymbolic,
  title={Neuro-Symbolic Legal AI with Verifiable Rewards: Zero-Human-Data Contract Auditing and Three-Valued Full-Document Verification for Polish Law and the EU AI Act},
  author={W{\l}odarczyk, Pawe{\l}},
  year={2026},
  publisher={Zenodo},
  url={https://zenodo.org/records/24833816},
  note={Preprint (EN \& PL) on Zenodo. Code: https://github.com/empios/polish-neuro-symbolic-contract-auditor; Model (Apache 2.0): https://huggingface.co/empios/bielik-4.5b-neuro-audytor-q4_k_m. CodeWorks (https://codeworks-it.pl)}
}
```
