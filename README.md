# Polish Neuro-Symbolic Contract Auditor (`audytor_kancelaryjny`)

**100% Local (Offline) Neuro-Symbolic Contract Auditing & Kleene Three-Valued Verification for Polish Law and the EU AI Act**  
Author: **Paweł Włodarczyk** — Independent Researcher | [CodeWorks](https://codeworks-it.pl)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB.svg)](#quick-start)
[![Model: Bielik-4.5B GGUF](https://img.shields.io/badge/Model-Bielik--4.5B%20Q4__K__M-6c4b8e.svg)](#architecture)

📄 **Accompanying Preprint (EN & PL):**
- **English (arXiv preprint):** [`paper/neuro_symbolic_legal_ai_arxiv_paper.pdf`](paper/neuro_symbolic_legal_ai_arxiv_paper.pdf) ([Typst source](paper/neuro_symbolic_legal_ai_arxiv_paper.typ))
- **Polish (pełny artykuł PL):** [`paper/artykul_pl.pdf`](paper/artykul_pl.pdf) ([Typst source](paper/artykul_pl.typ))

---

## Overview

Deploying Small Language Models (SLMs) locally preserves legal privilege (*tajemnica zawodowa*), yet standalone quantized 4B-class models frequently invert numerical bounds (`48h < 72h`), lose track of civil-code double negations, suffer non-ASCII JSON key drift under generic `dict` GBNF grammars (`50.0%–54.2%` valid keys), and hallucinate illegal carve-outs (*"chyba że strony postanowią inaczej"*) during Auto-Redlining.

This repository provides a **100% offline, end-to-end neuro-symbolic contract review pipeline** (`DOCX` / `PDF` / `TXT` -> `HTML` + `JSON` + native Microsoft Word margin comments `.docx`) combining:
1. **`speakleash/Bielik-4.5B-v3.0-Instruct` (`Q4_K_M` GGUF, ~2.88 GB VRAM)** served locally via `llama.cpp` (`/completion`) with **Flat Dynamic Per-Rule GBNF Schemas** (`100.0%` ASCII key fidelity, zero C++ `$defs` stack faults, CoT-first field ordering).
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
├── paper/                         # Preprint PDFs, Typst sources (.typ), and BibTeX (references.bib)
├── src/audytor/
│   ├── config.py                  # Paths to GGUF model, llama-server, context & decoding settings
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

### 2. CLI Usage (100% Offline)
Provide a local `llama.cpp` server binary (`llama-server`) and `Bielik-4.5B` GGUF (`Q4_K_M`):

```powershell
# List all 16 codified Polish & EU statutory rules
.\.venv\Scripts\audytor-umow rules

# Audit a single contract (.docx / .pdf / .txt) -> HTML + JSON + Word .docx with margin comments
.\.venv\Scripts\audytor-umow audit "contract.docx" `
  --model "E:\polski_audytor_neuro_gguf\bielik_neuro_audytor_q4_k_m.gguf" `
  --server-exe "E:\llama.cpp\build\cuda-rtx3090\bin\llama-server.exe" `
  --out-dir ".\results"

# Batch-audit an entire matter folder on a single warm GPU server -> podsumowanie_sprawy.html/csv
.\.venv\Scripts\audytor-umow batch ".\contracts_folder" --priority-b2b-only --out-dir ".\matter_report"
```

### 3. Tests & Benchmarks
```powershell
.\.venv\Scripts\pytest -v
.\.venv\Scripts\python scripts\run_e2e_benchmark.py
```

---

## Legal Disclaimer (*Zastrzeżenie prawne*)
This software is a research and technical triage tool designed to assist legal professionals. Outputs do **not** constitute legal advice (*porada prawna*). Every finding, control question, and suggested clause requires review and approval by a qualified lawyer (*radca prawny* or *adwokat*).

## Citation
```bibtex
@misc{wlodarczyk2026neurosymbolic,
  title={Neuro-Symbolic Legal AI with Verifiable Rewards: Zero-Human-Data Contract Auditing and Three-Valued Full-Document Verification for Polish Law and the EU AI Act},
  author={W{\l}odarczyk, Pawe{\l}},
  year={2026},
  url={https://github.com/empios/polish-neuro-symbolic-contract-auditor},
  note={Preprint. CodeWorks Independent Research (https://codeworks-it.pl)}
}
```
