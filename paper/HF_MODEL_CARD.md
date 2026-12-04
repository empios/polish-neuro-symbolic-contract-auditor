---
language:
  - pl
license: apache-2.0
base_model: speakleash/Bielik-4.5B-v3.0-Instruct
base_model_relation: quantized
library_name: gguf
pipeline_tag: text-generation
tags:
  - legal
  - polish
  - bielik
  - neuro-symbolic
  - grpo
  - rlvr
  - gguf
  - llama-cpp
  - eu-ai-act
  - gdpr
---

# Bielik-4.5B-Neuro-Audytor-GGUF (`Q4_K_M`)

**Author:** Paweł Włodarczyk — Independent Researcher | [CodeWorks](https://codeworks-it.pl)  
**Preprint (Zenodo, EN & PL PDF):** [https://zenodo.org/records/24833816](https://zenodo.org/records/24833816)  
**Hugging Face Model:** [`empios/bielik-4.5b-neuro-audytor-q4_k_m`](https://huggingface.co/empios/bielik-4.5b-neuro-audytor-q4_k_m)  
**Code & Full Pipeline (GitHub):** [`empios/polish-neuro-symbolic-contract-auditor`](https://github.com/empios/polish-neuro-symbolic-contract-auditor)  
**Base Model:** [`speakleash/Bielik-4.5B-v3.0-Instruct`](https://huggingface.co/speakleash/Bielik-4.5B-v3.0-Instruct) (Apache-2.0, SpeakLeash & ACK Cyfronet AGH)  
**Format:** `GGUF` (`Q4_K_M`, `2.88 GB` — runs locally in `< 4 GB VRAM` via `llama.cpp`)

## Model Description

`bielik_neuro_audytor_q4_k_m.gguf` is a 4-bit quantized (`Q4_K_M`) neuro-symbolic legal extraction and contract-auditing model derived from `speakleash/Bielik-4.5B-v3.0-Instruct`.

Rather than relying on human preference labels (RLHF), the model was post-trained via **Zero-Human-Data KL-Free DAPO-GRPO** (*Reinforcement Learning with Verifiable Rewards*, `loss_type="dapo"`, `beta=0.0`, `G=4` rollouts, `150` steps, `r=32, alpha=32` QLoRA on NVIDIA L4 in 27 min 53 s) using a deterministic Python statutory compiler (`weryfikuj_przepis`) as the reward oracle across 12 Polish and EU statutory norms (*Kodeks cywilny*, *Prawo autorskie*, *Kodeks pracy*, *RODO / GDPR*, *B2B Payment Delays Act*, and *EU AI Act*).

In production (`audytor_kancelaryjny`), the model is paired with:
1. **Flat Dynamic Per-Rule GBNF Grammars** in `llama.cpp` (`/completion`), guaranteeing `100.0%` ASCII key fidelity and eliminating C++ `$defs` segfaults.
2. **Kleene Strong Three-Valued Statutory Compiler ($K_3$)** (`ZGODNE` / `NARUSZENIE` / `WYMAGA_UZUPELNIENIA_FAKTOW`) across **16 Polish & EU rules**.
3. **Closed-Loop `Verify-the-Redline`** re-verification for safe statutory clause replacement.

## Key Benchmark Highlights (RTX 3090, `llama.cpp` CUDA)

- **Clause-Level Hybrid Accuracy (`N=120` In-Dist & `N=48` Disjoint OOD):** `91.7%` (up from `71.7%` under untyped `dict` decoding, McNemar `p < 0.0001`), with `100.0%` (`20/20`) OOD numerical statutory extraction and **`1.51x` faster CoT inference** (`1488 ms` vs. `2243 ms`, `p < 10^-20`) compared to zero-shot base `Bielik-4.5B`.
- **Full-Contract Oracle-Free E2E Suite (16 rules, no `rule_id` input):** `100.0%` (`22/22`) routing recall and `90.9%` (`20/22`) exact three-valued accuracy.
- **In-the-Wild `gov.pl` Procurement Contracts (`74` pages PDF, `528` clauses):** `167.3 s` total wall time, `88.6%` neutral boilerplate filtered, `0` false-positive violations on a 14-page IT contract with cross-reference resolution enabled.

## Recommended Usage (`llama.cpp`)

> **Important:** Use the `/completion` endpoint with ChatML formatting and flat per-rule `json_schema` (see the companion GitHub repository `audytor_kancelaryjny`), avoiding `/v1/chat/completions` grammar-stack issues on pipe tokens.

```powershell
hf download empios/bielik-4.5b-neuro-audytor-q4_k_m bielik_neuro_audytor_q4_k_m.gguf --local-dir ./models
llama-server -m ./models/bielik_neuro_audytor_q4_k_m.gguf --host 127.0.0.1 --port 8089 -ngl 99 -c 8192 -np 1
```

## Limitations & Legal Disclaimer

- **Not Legal Advice:** Outputs are strictly technical triage aids for qualified legal professionals (*radca prawny* / *adwokat*). Never use raw model outputs or unverified redlines without lawyer review.
- **4.5B Syntactic Limits:** While numerical bounds (`72h`, `60 days`, `25%`, `100%`) are verified deterministically by the Python compiler, 4.5B semantic extraction can still misread party-role inversions (e.g., Art. 827 § 1 KC insurance clauses) or complex fee-exhaustion phrasing, and does not cover uncodified B2C general fairness (`Art. 385^1 KC`) without explicit rules.

## License & Attribution

Released under the **Apache License 2.0**, matching the upstream [`speakleash/Bielik-4.5B-v3.0-Instruct`](https://huggingface.co/speakleash/Bielik-4.5B-v3.0-Instruct) license by SpeakLeash & ACK Cyfronet AGH. Modifications by Paweł Włodarczyk (CodeWorks): 150-step DAPO-GRPO QLoRA adaptation on synthetic statutory verification rewards, BF16 merge, and `Q4_K_M` GGUF quantization.
