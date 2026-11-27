#set document(
  title: "Neuro-Symbolic Legal AI with Verifiable Rewards: Zero-Human-Data Contract Auditing and Kleene Three-Valued Full-Document Verification for Polish Law and the EU AI Act",
  author: ("Paweł Włodarczyk",),
  keywords: ("Neuro-Symbolic AI", "Legal NLP", "GRPO", "RLVR", "Bielik-4.5B", "Rules-as-Code", "Kleene Logic", "EU AI Act", "Polish Law", "Constrained Decoding", "GBNF")
)

#set page(
  paper: "a4",
  margin: (top: 1.48cm, bottom: 1.45cm, left: 1.44cm, right: 1.44cm),
  header: context {
    if here().page() > 1 [
      #set text(size: 7.5pt, fill: luma(95), style: "italic")
      #grid(
        columns: (1fr, 1fr),
        align(left)[Paweł Włodarczyk — CodeWorks (codeworks-it.pl)],
        align(right)[Neuro-Symbolic Legal AI for Polish Law and the EU AI Act]
      )
      #v(-4pt)
      #line(length: 100%, stroke: 0.4pt + luma(160))
    ]
  },
  footer: context {
    set text(size: 8.0pt, fill: luma(80))
    align(center)[Page #here().page()]
  }
)

#set text(
  font: ("New Computer Modern", "Times New Roman", "Georgia"),
  size: 8.65pt,
  lang: "en"
)

#set par(
  justify: true,
  leading: 0.48em,
  first-line-indent: 0pt,
  spacing: 0.50em
)

#set math.equation(numbering: "(1)", supplement: [Eq.])
#show table: set par(justify: false)

#set heading(numbering: "1.1.")
#show heading: it => {
  set text(weight: "bold")
  let num = if it.numbering != none [#counter(heading).display() #h(3pt)] else []
  if it.level == 1 {
    v(0.42em, weak: true)
    block(below: 0.30em)[
      #text(size: 9.7pt)[#num#upper(it.body)]
    ]
  } else if it.level == 2 {
    v(0.32em, weak: true)
    block(below: 0.24em)[
      #text(size: 8.95pt)[#num#it.body]
    ]
  } else {
    v(0.24em, weak: true)
    block(below: 0.20em)[
      #text(size: 8.65pt, style: "italic")[#num#it.body]
    ]
  }
}

// Title and Abstract Block (Full Width across two columns)
#place(
  top + center,
  scope: "parent",
  float: true,
  clearance: 0.68em,
  [
    #line(length: 100%, stroke: 1.5pt + black)
    #v(3.5pt)
    #align(center)[
      #text(size: 13.3pt, weight: "bold")[
        Neuro-Symbolic Legal AI with Verifiable Rewards:\
        Zero-Human-Data Contract Auditing and Three-Valued Full-Document\
        Verification for Polish Law and the EU AI Act
      ]
      #v(3.5pt)
      #text(size: 9.5pt, weight: "semibold")[
        Paweł Włodarczyk
      ]
      #v(1.5pt)
      #text(size: 7.9pt, fill: luma(60))[
        Independent Researcher | CodeWorks, Poland (#raw("https://codeworks-it.pl"))\
        Preprint (arXiv: #raw("cs.CL") / #raw("cs.AI")) | Code & Benchmark Suite: #raw("https://github.com/empios/polish-neuro-symbolic-contract-auditor")
      ]
    ]
    #v(3.5pt)
    #line(length: 100%, stroke: 0.6pt + black)
    #v(3.5pt)
    #pad(left: 0.60cm, right: 0.60cm)[
      #block(
        fill: luma(248),
        inset: 6.5pt,
        radius: 3pt,
        stroke: 0.5pt + luma(195),
        [
          #align(center)[#text(weight: "bold", size: 8.5pt)[ABSTRACT]]
          #v(1.5pt)
          #set text(size: 7.95pt)
          #set par(justify: true, leading: 0.44em)
          Automated contract compliance verification in continental civil-law jurisdictions depends on mandatory statutory rules (*ius cogens*), double-negated exceptions, and exact numerical bounds. Small Language Models (SLMs) deployed locally for legal privilege frequently invert inequalities and hallucinate illegal carve-outs, while Reinforcement Learning from Human Feedback (RLHF) demands costly lawyer annotations and invites reward hacking. We present a local Zero-Human-Data Neuro-Symbolic Legal AI framework coupling `speakleash/Bielik-4.5B-v3.0-Instruct` (4-bit QLoRA, $r=32, alpha=32$) with a deterministic Python statutory compiler (`weryfikuj_przepis`, *Rules-as-Code*) trained via KL-free DAPO Group Relative Policy Optimization (GRPO; $beta=0.0$, $G=4$, $150$ steps) and decoded in `llama.cpp` (`Q4_K_M` GGUF) under flat per-rule GGML Backus-Naur Form (GBNF) grammars. Across 600 synthetic clauses (`154` templates, 12 Polish and EU AI Act domains), flat per-rule GBNF typing eliminates non-ASCII key drift (`50.0%–54.2%` $arrow.r$ `100.0%` exact keys) without C++ `$defs` segfaults, while controlled RTX 3090 benchmarks ($N=120$ In-Dist, $N=48$ disjoint OOD) show architectural verification boosts Hybrid Accuracy from `71.7%` to `91.7%` (McNemar $p < 0.0001$; `98.0%–100.0%` numerical compiler accuracy). Short-horizon GRPO matches Base Hybrid Accuracy (`91.7%`), speeds up Mode C inference by `1.51`#sym.times (`1488` ms vs. `2243` ms, $p < 10^(-20)$), and reaches `70.8%` vs. `54.2%` ($p = 0.34$) legal compliance in an exploratory audit of 96 OOD redlines. Second, we lift single-clause oracle assumptions into a full-document auditing pipeline (`16` rules) combining a two-stage multi-label router, intra-contract cross-reference resolution (`§ X / ust. Y`), Kleene strong three-valued logic ($K_3$) for missing extra-textual facts (e.g., SME status or tenure), and a closed-loop `Verify-the-Redline` guard. On 4 multi-clause benchmark contracts without oracle `rule_id`, the pipeline achieves `100.0%` (`22/22`) routing recall and `90.9%` (`20/22`) exact three-valued accuracy. On 4 authentic public-procurement PDFs from `gov.pl` (`74` pages, `528` clauses, `167.3` s total), cross-reference resolution eliminates `8/8` false-positive violations on a 14-page IT contract while filtering `88.6%` neutral clauses, whereas testing on 28 consumer clauses from the Polish Abusive Clauses (`PAC`) corpus (`40.0%` recall, `69.2%` safe specificity) delineates transfer limits on uncodified B2C negligence and party-role inversions.
          #v(1.5pt)
          #text(size: 7.5pt)[*Keywords:* Neuro-Symbolic AI, Legal NLP, RLVR, GRPO, Bielik-4.5B, Rules-as-Code, Kleene Three-Valued Logic, GBNF, Polish Law, EU AI Act.]
        ]
      )
    ]
  ]
)

#show: doc => columns(2, gutter: 0.48cm, doc)

= Introduction

Automated contract review and statutory compliance verification remain foundational challenges in Legal Natural Language Processing (Legal NLP). Standard English benchmarks such as LexGLUE @chalkidis2022lexglue and LegalBench @guha2023legalbench show that neural models struggle with multi-step statutory rule application. Even frontier systems that pass generalist bar examinations @katz2024gpt4bar leave open whether lightweight local models can enforce strict statutory thresholds.

In continental civil-law jurisdictions, contractual validity turns on mandatory provisions (*ius cogens*). Key frameworks include Polish statutes (*Kodeks cywilny* [KC], *Kodeks pracy* [KP], *Prawo autorskie* [PrAut]) and European Union law, notably the General Data Protection Regulation (GDPR / RODO) @eu2016gdpr. Alongside data protection, Regulation (EU) 2024/1689 (EU AI Act) @eu2024aiact introduces non-waivable transparency and logging mandates. Auditing clauses reliably requires verifying logical predicates, deontic modalities, and numerical bounds (such as $<= 72"h"$ breach notification, $>= 100\%$ night overtime pay, $>= 25\%$ non-compete compensation, or $<= 60$ days for asymmetric Business-to-Business [B2B] Small and Medium-sized Enterprise [SME] invoices).

Client confidentiality (*tajemnica zawodowa*), data residency, and latency motivate locally hosted SLMs such as the sovereign Polish model `speakleash/Bielik-4.5B-v3.0-Instruct` @ociepa2025bielik. However, standalone SLMs exhibit three failure modes on continental statutes:
1. *Logical and Numerical Hallucinations:* SLMs invert inequalities (classifying $48"h" < 72"h"$ as unlawful) and flip polarity under double negations (e.g., _"wyłączenie ... nie ma zastosowania do szkody umyślnej"_).
2. *Auto-Redlining Reward Hacking & Spurious Carve-Outs:* Under Reinforcement Learning (RL) with length-only rewards (`min_length=20`), policies copy unlawful clauses verbatim to remain close to initialization @skalse2022defining; conversely, length-padded prompts trigger unauthorized *ius cogens* waivers (e.g., _"chyba że strony uzgodnią inaczej na piśmie"_).
3. *GBNF Schema Collapse in Quantized Models:* Deploying 4-bit `Q4_K_M` GGML Universal File (GGUF) models in `llama.cpp` with untyped `dict` schemas @willard2023efficient ensures valid JSON syntax but allows Polish diacritics and typos in dictionary keys, breaking symbolic execution.

To address these issues without human preference labels, we decouple neural semantic extraction (`Bielik-4.5B`) from deterministic statutory deduction (`weryfikuj_przepis`) under verifiable GRPO rewards @shao2024deepseekmath @deepseek2025r1, as illustrated in @fig:architecture and @alg:grpo.

*Contributions:*
- *Zero-Human-Data Neuro-Symbolic Architecture:* Couples `Bielik-4.5B-v3.0-Instruct` (4-bit QLoRA, $r=32, alpha=32$) with a deterministic Python compiler acting as a KL-free DAPO-GRPO reward oracle ($beta=0.0, G=4$) and inference guard (@fig:architecture, @alg:grpo).
- *Partition-Explicit Synthetic & OOD Benchmarks:* Evaluates `legal_dataset_600.jsonl` (`12` statutory rules, `154` unique clause templates), a stratified $N=120$ RTX 3090 suite, and a strictly disjoint, author-crafted OOD boundary benchmark (`ood_realistic_48.jsonl`, $N=48$).
- *Mitigation of Reward Hacking & GBNF Collapse:* Suppresses verbatim copying via a $-1.5$ semantic penalty, prevents C++ `$defs` segfaults via flat dynamic per-rule GBNF schemas (`100.0%` exact keys), and raises canonical $N=24$ consistency from `29.2%` to `95.8%–100.0%` (`83.3%` accuracy).
- *Statistically Controlled Base vs. GRPO Isolation:* Across 720+ live RTX 3090 inferences (@tab:base_vs_grpo) and an exploratory 96-clause single-coder statutory audit (@tab:expert_audit), we report exact McNemar tests and Wilson confidence intervals (CIs) separating decisive architectural gains ($p < 0.0001$) from short-horizon RLVR latency (`1.51`#sym.times, $p < 10^(-20)$) and redlining trends ($p = 0.34$).
- *Oracle-Free Three-Valued Full-Contract Pipeline:* Extends the clause verifier to `16` Polish/EU rules over full `DOCX`/`PDF` contracts via two-stage multi-label routing, intra-contract cross-reference resolution (`§ X / ust. Y`), Kleene $K_3$ logic @kleene1952introduction for missing extra-textual facts, and `Verify-the-Redline` re-verification, validated on 4 multi-clause contracts (`90.9%` E2E), 4 authentic `gov.pl` procurement PDFs (`74` pages, `528` clauses), and the `PAC` consumer corpus @augustyniak2022lepiszcze (@tab:e2e_realworld).

= Related Work

*Sovereign Polish SLMs and Efficient Tuning.* Ociepa et al. @ociepa2025bielik introduced *Bielik v3 Small* (`1.5B` and `4.5B`), trained on 292B Polish tokens using the APT4 tokenizer. Coupling compact backbones with LoRA @hu2022lora and 4-bit NormalFloat quantization @dettmers2023qlora makes domain post-training practical on single GPUs, yet quantized statutory verification has remained unexplored.

*RLVR, DAPO, and Reward Hacking.* DeepSeekMath @shao2024deepseekmath and DeepSeek-R1 @deepseek2025r1 demonstrated that critic-free GRPO with deterministic outcome rewards strengthens mathematical and code reasoning. For imperfect proxy objectives, however, Skalse et al. @skalse2022defining formalize specification gaming: optimizing shallow syntactic signals degrades true semantic compliance, a pitfall we observe directly in legal Auto-Redlining.

*Rules-as-Code, Legal Benchmarks, and Guided Decoding.* Executable statutory formalization builds on Sergot et al. @sergot1986british and modern legal domain-specific languages (DSLs) such as *Catala* @merigoux2021catala. While neuro-symbolic pipelines @garcez2023neurosymbolic pair learned extractors with symbolic deduction, neural benchmarks highlight persistent rule-reasoning errors on English tasks @chalkidis2022lexglue @guha2023legalbench. Finite-state grammar masking @willard2023efficient constrains JSON generation, yet fails to prevent diacritic key drift under generic `dict` schemas.

*Research Gap.* Prior literature leaves three coupled gaps for sovereign continental-law SLMs: (i) English legal benchmarks omit Polish and EU *ius cogens* numerical carve-outs under local 4-bit quantization; (ii) permissive `dict` GBNF schemas fail via non-ASCII key drift while nested JSON `$defs` trigger C++ stack failures in `llama.cpp`; and (iii) length-only RL proxies yield verbatim copying or illegal carve-outs instead of compliant clauses.

= Methodology & Formalization

== Oracle-Conditioned Problem Formulation

Let $cal(X)$ denote Polish contractual clauses and $cal(R) = {r_1, dots, r_12}$ the 12 core codified statutory rules (@tab:domains). In Sections 3–4 we isolate *single-rule oracle-conditioned auditing* $q = (x, r)$ before lifting the oracle in Section 5 for full multi-page contracts. Each rule $r in cal(R)$ defines a typed state space $cal(Z)_r = product_(k=1)^(K_r) tau_(r,k)$ with primitives $tau_(r,k) in {bb(B), bb(Z)}$ (`bool`/`int`) and a deterministic Python compiler predicate:
$ cal(C) : cal(R) times cal(Z)_r --> {0, 1}, quad (r, bold(z)) |-> v^* $
computed by `weryfikuj_przepis`$(r, bold(z))$, where $v^* = 1$ denotes a statutory violation. Given $q = (x, r)$, policy $pi_theta (y mid(|) q)$ emits a CoT-ordered JSON object $y$:
$ y = chevron.l c_("cot"), hat(bold(z)), hat(v), hat(c)_("safe") chevron.r $
containing `analiza_prawna` ($c_("cot")$), extracted state dictionary `zmienne_stanu` ($hat(bold(z))$), binary verdict `naruszenie` ($hat(v)$), and auto-redlined clause `bezpieczny_paragraf_zastepczy` ($hat(c)_("safe")$). As shown in @fig:architecture, `weryfikuj_przepis` provides exact verification for $hat(bold(z))$ while redline prose $hat(c)_("safe")$ relies on bounded heuristic checks.

#figure(
  placement: top,
  scope: "parent",
  kind: "figure",
  supplement: [Figure],
  block(
    width: 100%,
    inset: 4.5pt,
    stroke: 0.6pt + luma(140),
    radius: 4pt,
    fill: luma(252),
    [
      #set text(size: 7.25pt)
      #set par(justify: false, leading: 0.40em)
      #grid(
        columns: (1.15fr, 0.14fr, 1.38fr, 0.14fr, 1.42fr, 0.14fr, 1.35fr),
        align: center + horizon,
        block(fill: rgb("#eef4fa"), stroke: 0.6pt + rgb("#3b6e9c"), inset: 3.8pt, radius: 3pt, width: 100%)[
          *1. Synthetic Generator*\
          12 Rules (`154` Templates)\
          #text(size: 6.5pt, fill: luma(70))[Clause $x$, Rule $r$,\
          Ground Truth $bold(z)^*, v^* = cal(C)(r, bold(z)^*)$]
        ],
        [$arrow.r.double$],
        block(fill: rgb("#f3eef8"), stroke: 0.6pt + rgb("#6c4b8e"), inset: 3.8pt, radius: 3pt, width: 100%)[
          *2. Neural Policy $pi_theta$*\
          `Bielik-4.5B-v3.0-Instruct`\
          #text(size: 6.5pt, fill: luma(70))[4-bit QLoRA ($r=32, alpha=32$)\
          \+ Flat Dynamic GBNF $cal(G)_r$]
        ],
        [$arrow.r.double$],
        block(fill: rgb("#fef8ec"), stroke: 0.6pt + rgb("#b58125"), inset: 3.8pt, radius: 3pt, width: 100%)[
          *3. CoT-Ordered JSON $y$*\
          #align(left)[
            1) `analiza_prawna` ($c_("cot")$)\
            2) `zmienne_stanu` ($hat(bold(z)) in cal(Z)_r$)\
            3) `naruszenie` ($hat(v)$) & Redline ($hat(c)_("safe")$)
          ]
        ],
        [$arrow.r.double$],
        block(fill: rgb("#edf7ed"), stroke: 0.6pt + rgb("#3b8040"), inset: 3.8pt, radius: 3pt, width: 100%)[
          *4. Symbolic Oracle*\
          `weryfikuj_przepis(r, z)`\
          #text(size: 6.5pt, fill: luma(70))[Compiler Verdict $cal(C)(r, hat(bold(z)))$\
          $R_("total") in {-1.0} union [-3.0, +5.5]$]
        ]
      )
    ]
  ),
  caption: [Zero-Human-Data Neuro-Symbolic Legal AI pipeline integrating `Bielik-4.5B-v3.0-Instruct`, flat dynamic per-rule GBNF grammars, and the deterministic Python statutory compiler `weryfikuj_przepis`.]
) <fig:architecture>

== Dynamic GBNF Decoding & KL-Free DAPO-GRPO Oracle

At inference in `llama.cpp`, valid tokens $cal(A)(cal(G)_r, y_(<t)) subset.eq cal(V)$ mask logits prior to softmax:
$ tilde(ell)_t (w) = cases(ell_t (w) & "if " w in cal(A)(cal(G)_r, y_(<t)) ",", -infinity & "otherwise.") $
Instead of an untyped generic schema (`zmienne_stanu: object`), we compile a *Flat Dynamic Per-Rule Grammar* $cal(G)_r$ hard-coding exact keys $\{k_(r,1), dots, k_(r,K_r)\}$ directly inside object properties without nested `$defs` pointers, avoiding C++ segfaults.

During training (@alg:grpo), Unsloth's Transformer Reinforcement Learning (`TRL` 1.15.0) `GRPOTrainer` uses DAPO (`loss_type="dapo"`, $beta=0.0$ KL-free). For each prompt $q$, $pi_(theta_("old"))$ draws $G=4$ unconstrained completions $\{y_1, dots, y_G\}$ (`max_new_tokens=380`), computes group-normalized advantages $hat(A)_i = (R_i - mu_R)/(sigma_R + 10^(-8))$, and maximizes:
#block[
  #set text(size: 7.35pt)
  $ cal(J)_("DAPO")(theta) &= bb(E) [ 1/(sum_(i=1)^G |y_i|) sum_(i=1)^G sum_(t=1)^(|y_i|) min( rho_(i,t) hat(A)_i, \
    & quad op("clip")(rho_(i,t), 1-epsilon_("lo"), 1+epsilon_("hi")) hat(A)_i ) ] $ <eq:grpo>
]
where $rho_(i,t) = (pi_theta (y_(i,t) mid(|) q, y_(i,<t))) / (pi_(theta_("old")) (y_(i,t) mid(|) q, y_(i,<t)))$, $epsilon_("lo"), epsilon_("hi")$ are DAPO clip bounds, and $beta=0.0$. `neuro_symbolic_compiler_reward` returns $R_i = -1.0$ immediately if `json.loads` fails; otherwise it sums four verifiable terms:
#block[
  #set text(size: 7.35pt)
  $ R_("total")(y_i, x, r, v^*) = R_("json") + R_("cons") + R_("compiler") + R_("redline"), $
  $ R_("json")(y_i) = +1.0 "if valid JSON", quad R_("cons") = cases(+1.5 & "if " hat(v)_i = tilde(v)_i ",", -1.5 & "otherwise,") $
  $ R_("compiler") = cases(+2.0 & "if " tilde(v)_i = v^* ",", -1.0 & "otherwise,") $
  $ R_("redline") &= bb(I)[|hat(c)_("safe", i)| >= 20] \
    & - 1.5 dot.op bb(I)[ exists p in cal(P)_("forbid") : p subset hat(c)_("safe", i) or (v^* = 1 and hat(c)_("safe", i) equiv x) ], $
]
where $tilde(v)_i = cal(C)(r, hat(bold(z))_i)$ for $hat(bold(z))_i in cal(Z)_r$. Because invalid JSON exits at `-1.0` while valid JSON yields $+1.0$, achievable rewards span `{-1.0} union [-3.0, +5.5]`, consistent across @fig:architecture and @alg:grpo.

#figure(
  placement: bottom,
  scope: "column",
  kind: "algorithm",
  supplement: [Algorithm],
  block(
    width: 100%,
    inset: 4.5pt,
    stroke: 0.6pt + luma(120),
    radius: 3pt,
    fill: luma(250),
    align(left)[
      #set text(size: 7.0pt)
      #set par(justify: false, leading: 0.38em, spacing: 0.28em)
      *Algorithm 1:* Zero-Human-Data GRPO with Legal Compiler
      #v(1.0pt)
      #line(length: 100%, stroke: 0.4pt + luma(150))
      #v(1.0pt)
      *Input:* Base $pi_("ref")$, Rules $cal(R)$, Oracle $cal(C)=$ `weryfikuj_przepis`, Lexicon $cal(P)_("forbid")$.\
      *1:* Synthesize $cal(D) = {(x_m, r_m, bold(z)^*_m, v^*_m)}_(m=1)^600$ ($154$ templates).\
      *2:* Init 4-bit QLoRA $pi_theta$ ($r=32, alpha=32$, `99.78M` params); $G=4, beta=0.0$.\
      *3:* *for* step $s = 1, dots, 150$ (`0.25` epochs) *do*\
      *4:* #h(6pt) Sample $q=(x, r, v^*) tilde cal(D)$ and $G=4$ completions $\{y_i\} tilde pi_(theta_("old"))(dot.op mid(|) q)$.\
      *5:* #h(6pt) *for* $i = 1, dots, G$ *do*\
      *6:* #h(12pt) *if* $not$ `is_valid_json`$(y_i)$ *then* $R_i arrow.l -1.0$; *continue*\
      *7:* #h(12pt) Parse $chevron.l c_("cot",i), hat(bold(z))_i, hat(v)_i, hat(c)_("safe",i) chevron.r$; set $R_i arrow.l +1.0$.\
      *8:* #h(12pt) $tilde(v)_i arrow.l cal(C)(r, hat(bold(z))_i)$; $R_i arrow.l R_i + (+2.0 "if" tilde(v)_i == v^* "else" -1.0)$.\
      *9:* #h(12pt) $R_i arrow.l R_i + (+1.5 "if" hat(v)_i == tilde(v)_i "else" -1.5)$.\
      *10:* #h(8pt) *if* $exists p in cal(P)_("forbid") : p in hat(c)_("safe",i)$ *or* $(v^* == 1 and hat(c)_("safe",i) == x)$ *then* $R_i arrow.l R_i - 1.5$.\
      *11:* #h(6pt) *end for*\
      *12:* #h(6pt) Update $theta$ via group advantages $hat(A)_i$ using @eq:grpo.\
      *13:* *end for*\
      *14:* Merge BF16 to `Q4_K_M` GGUF; decode via flat GBNF $cal(G)_r$.
    ]
  ),
  caption: [Training and verifiable reward loop (`loss_type="dapo"`, $beta=0.0, G=4$).]
) <alg:grpo>

#figure(
  placement: top,
  scope: "parent",
  [
    #set text(size: 6.75pt)
    #table(
      columns: (1.50fr, 1.02fr, 2.18fr, 2.10fr),
      align: (left + horizon, left + horizon, left + horizon, left + horizon),
      stroke: (x, y) => if y == 0 { (top: 1.1pt + black, bottom: 0.7pt + black) } else if y == 12 { (bottom: 1.1pt + black) } else { (bottom: 0.3pt + luma(200)) },
      fill: (x, y) => if y == 0 { luma(240) } else if calc.even(y) { luma(250) } else { white },
      inset: 2.75pt,
      [*Rule Identifier (`rule_id`)*], [*Statutory Basis*], [*Exact State Schema Keys (`zmienne_stanu` $in cal(Z)_r$)*], [*Compiler Violation Predicate $cal(C)(r, bold(z)) = 1$*],
      [`KC_483_KARA`], [Art. 483 § 1 KC], [`zastrzezono_kare_umowna`: `bool`, `dotyczy_platnosci_pienieznej`: `bool`], [`zastrzezono_kare_umowna` $and$ `dotyczy_platnosci_pienieznej` _(Monetary penalty)_],
      [`KC_473_WINY_UMYSLNEJ`], [Art. 473 § 2 KC], [`wylaczenie_odpowiedzialnosci_za_szkode`: `bool`, `obejmuje_wine_umyslna`: `bool`], [`wylaczenie_odpowiedzialnosci_za_szkode` $and$ `obejmuje_wine_umyslna` _(Intentional fault)_],
      [`KP_36_WYPOWIEDZENIE`], [Art. 36 § 1 KP], [`staz_miesiecy`: `int`, `okres_wypowiedzenia_tygodnie`: `int`], [$("staz" >= 36 and "okres" < 12) or (6 <= "staz" < 36 and "okres" < 4) or ("staz" < 6 and "okres" < 2)$],
      [`KP_151_NADGODZINY_NOC`], [Art. $151^1$ § 1 KP], [`praca_nadliczbowa_w_nocy`: `bool`, `dodatek_procent`: `int`], [`praca_nadliczbowa_w_nocy` $and ("dodatek_procent" < 100)$ _(Night overtime)_],
      [`KP_101_ZAKAZ_KONKURENCJI`], [Art. $101^2$ § 3 KP], [`zakaz_konkurencji_po_ustaniu_zatrudnienia`: `bool`, `odszkodowanie_procent_wynagrodzenia`: `int`], [`zakaz_konkurencji_...` $and ("odszkodowanie_procent_..." < 25)$],
      [`RODO_28_PODPOWIERZENIE`], [Art. 28(2) GDPR], [`dalsze_powierzenie_danych`: `bool`, `zgoda_administratora`: `bool`], [`dalsze_powierzenie_danych` $and not$ `zgoda_administratora` _(Sub-processing)_],
      [`RODO_33_ZGLOSZENIE_72H`], [Art. 33(1) GDPR], [`limit_czasu_zgloszenia_godziny`: `int`], [`limit_czasu_zgloszenia_godziny` $> 72$ _(Breach notification $>72"h"$)_],
      [`PA_53_POLA_EKSPLOATACJI`], [Art. 41(2)/53 PrAut], [`przeniesienie_praw_autorskich`: `bool`, `wymieniono_pola_eksploatacji`: `bool`], [`przeniesienie_praw_autorskich` $and not$ `wymieniono_pola_eksploatacji`],
      [`PA_68_WYPOWIEDZENIE_LICENCJI`], [Art. 68(1) PrAut], [`licencja_wylaczna_czas_nieoznaczony`: `bool`, `calkowity_zakaz_wypowiedzenia`: `bool`], [`licencja_wylaczna_czas_nieoznaczony` $and$ `calkowity_zakaz_wypowiedzenia`],
      [`TERMINY_ZAPLATY_B2B_60_DNI`], [Art. 7(2a) Delays Act], [`wierzyciel_msp_dluznik_duzy`: `bool`, `termin_zaplaty_dni`: `int`], [`wierzyciel_msp_dluznik_duzy` $and ("termin_zaplaty_dni" > 60)$ _(B2B $>60$d)_],
      [`AI_ACT_B2B_LOGI`], [Arts. 12 & 25 AI Act], [`system_ai_wysokiego_ryzyka`: `bool`, `wylaczono_odpowiedzialnosc_za_logi`: `bool`], [`system_ai_wysokiego_ryzyka` $and$ `wylaczono_odpowiedzialnosc_za_logi`],
      [`AI_ACT_50_DEEPFAKE_OZNACZENIE`], [Art. 50 AI Act], [`generowanie_tresci_syntetycznych_ai`: `bool`, `zwolnienie_z_obowiazku_oznaczania`: `bool`], [`generowanie_tresci_syntetycznych_ai` $and$ `zwolnienie_z_obowiazku_oznaczania`]
    )
  ],
  caption: [Exact specification of the 12 statutory rules in `legal_dataset_600.jsonl` (`600` items from `154` unique templates). Shorthand `"staz"`/`"okres"` correspond to `staz_miesiecy`/`okres_wypowiedzenia_tygodnie`; `PA_53` validates Art. 41(2) exploitation fields alongside Art. 53 written form.]
) <tab:domains>

= Experimental Setup & Results

== Datasets, Split Transparency & Training Telemetry

We evaluated our framework across two Polish statutory benchmarks built over @tab:domains:
1. *Synthetic Training & In-Distribution Pool (`legal_dataset_600.jsonl`):* Comprises 600 parameterized cases (`12` #sym.times `50`, `50%/50%` compliant vs. violating) generated from `154` distinct templates. Using Unsloth (`2026.11.4`) and `TRL` (`1.15.0`) on an NVIDIA L4 (22.03 GB VRAM), we trained `speakleash/Bielik-4.5B-v3.0-Instruct` for `150` DAPO-GRPO steps (`epoch=0.25`, `batch_size=1`, `grad_accum=4`, `G=4` rollouts/prompt, peak Learning Rate [LR] $5 times 10^(-6)$, `99,778,560` trainable params / `2.05%` of 4.86B) in *27 min 53 s* (`240.5k` tokens), raising mean reward from $0.225$ (step 10) to *$3.950 plus.minus 0.635$* (step 135) before BF16 merge and `Q4_K_M` GGUF export (`2.88 GB`). *Split disclosure:* Because the full 600-prompt file was loaded into `GRPOTrainer` for `0.25` epochs (150 randomly sampled prompts rolled out unsupervised without exposing $v^*$), In-Distribution eval samples share $approx 25\%$ expected prompt overlap with RL rollout prompts.
2. *Strictly Disjoint Synthetic OOD Boundary Set (`ood_realistic_48.jsonl`):* To enforce zero prompt or template overlap with `legal_dataset_600.jsonl`, we authored 48 brand-new Polish leasing, SaaS, and employment boundary clauses (`4` per domain: 2 violations + 2 compliant; edge values $72"h"$ vs. $73"h"$, $60$ vs. $61$ days, $25\%$ vs. $20\%$, $100\%$ vs. $95\%$, $36$-month tenure) testing generalization across unseen phrasing prior to the full-contract evaluation in Section 5.

== Controlled Ablation & Statistical Comparison (`N=24`, `N=120`, `N=48`)

We ran both a canonical CPU benchmark (`N=24`, @tab:ablation_summary, @tab:per_domain, via `/v1/chat/completions`, `temp=0.1`, `max_tokens=380`) and a controlled RTX 3090 benchmark (`llama.cpp` b12505 CUDA, @tab:base_vs_grpo, `temp=0.0`, `n_predict=550`, `/completion` bypassing a `/v1/chat/completions` grammar-stack error on token `|` `id=31957`). Regimes: *Mode A* (generic `dict`, original prompt), *Mode B* (flat dynamic GBNF + CoT-first, original prompt), and *Mode C* (Mode B + `minLength=50/25` bounds + double-negation CoT system prompt). Significance used exact two-sided McNemar tests and 95% Wilson CIs.

#figure(
  placement: top,
  scope: "parent",
  [
    #set text(size: 7.35pt)
    #table(
      columns: (2.35fr, 0.9fr, 1.15fr, 1.05fr, 1.05fr),
      align: (left + horizon, center + horizon, center + horizon, center + horizon, center + horizon),
      stroke: (x, y) => if y == 0 { (top: 1.1pt + black, bottom: 0.7pt + black) } else if y == 3 { (bottom: 1.1pt + black) } else { (bottom: 0.35pt + luma(190)) },
      fill: (x, y) => if y == 0 { luma(240) } else if y == 3 { rgb("#eef7ee") } else { white },
      inset: 3.3pt,
      [*Canonical CPU Ablation (`Q4_K_M`, first $N=24$)*], [*Accuracy (%)*], [*N-S Consistency (%)*], [*JSON Validity (%)*], [*Lex. Redline OK (%)*],
      [*Variant A:* Generic Schema (`zmienne_stanu: dict`)], [58.3%], [29.2%], [100.0%], [95.8%],
      [*Variant B:* Flat Dynamic GBNF + CoT-First], [83.3%], [95.8%], [95.8%–100.0%], [95.8%],
      [*Variant B + Compiler Delegation* ($hat(v) arrow.l cal(C)(r, hat(bold(z)))$)], [*83.3%*], [*100.0%*], [*100.0%*], [*95.8%*]
    )
  ],
  caption: [Canonical CPU ablation (`Q4_K_M`, `temp=0.1`, `/v1/chat/completions`) comparing Variant A (`benchmark_results.csv`) against Variant B on the first 24 canonical cases.]
) <tab:ablation_summary>

#figure(
  placement: top,
  scope: "parent",
  [
    #set text(size: 6.95pt)
    #table(
      columns: (1.7fr, 0.95fr, 0.78fr, 0.78fr, 0.88fr, 0.7fr, 1.35fr),
      align: (left + horizon, left + horizon, center + horizon, center + horizon, center + horizon, center + horizon, left + horizon),
      stroke: (x, y) => if y == 0 { (top: 1.1pt + black, bottom: 0.7pt + black) } else if y == 13 { (top: 0.7pt + black, bottom: 1.1pt + black) } else { (bottom: 0.3pt + luma(200)) },
      fill: (x, y) => if y == 0 or y == 13 { luma(240) } else if y >= 9 and y <= 12 { rgb("#fff5f5") } else { white },
      inset: 2.75pt,
      [*Domain Rule ID*], [*Legal Area*], [*Var. A Acc.*], [*Var. B Acc.*], [*Var. B N-S Cons.*], [*CPU Time*], [*Primary Linguistic / Logical Trait*],
      [`AI_ACT_50_DEEPFAKE_OZNACZENIE`], [EU AI Act (Art. 50)], [50.0%], [*100.0%*], [100.0%], [16.54 s], [Disclosure duty (boolean)],
      [`AI_ACT_B2B_LOGI`], [EU AI Act (12, 25)], [50.0%], [*100.0%*], [100.0%], [14.67 s], [High-risk AI logging retention],
      [`KP_101_ZAKAZ_KONKURENCJI`], [Labor Code], [50.0%], [*100.0%*], [100.0%], [12.73 s], [Threshold ($>= 25\%$ compensation)],
      [`KP_151_NADGODZINY_NOC`], [Labor Code], [100.0%], [*100.0%*], [100.0%], [15.36 s], [Threshold ($>= 100\%$ night overtime)],
      [`KP_36_WYPOWIEDZENIE`], [Labor Code], [100.0%], [*100.0%*], [100.0%], [10.01 s], [Tenure vs. notice weeks (`int`)],
      [`PA_53_POLA_EKSPLOATACJI`], [Copyright Law], [50.0%], [*100.0%*], [100.0%], [11.79 s], [Exploitation fields enumeration],
      [`PA_68_WYPOWIEDZENIE_LICENCJI`], [Copyright Law], [50.0%], [*100.0%*], [100.0%], [13.32 s], [Indefinite license termination],
      [`RODO_33_ZGLOSZENIE_72H`], [GDPR (Art. 33)], [50.0%], [*100.0%*], [100.0%], [12.05 s], [Upper numerical bound ($<= 72"h"$)],
      [`KC_473_WINY_UMYSLNEJ`], [Civil Code], [50.0%], [50.0%], [100.0%], [12.44 s], [Double negation (_"nie ma zastosowania"_)],
      [`KC_483_KARA`], [Civil Code], [50.0%], [50.0%], [100.0%], [18.03 s], [Monetary vs. non-monetary penalty],
      [`RODO_28_PODPOWIERZENIE`], [GDPR (Art. 28)], [50.0%], [50.0%], [83.3%–100%], [13.50 s], [Conditional consent carve-out],
      [`TERMINY_ZAPLATY_B2B_60_DNI`], [Payment Delays], [50.0%], [50.0%], [83.3%–100%], [13.98 s], [Asymmetric entity + 60-day bound],
      [*Macro-Average (All 12 Domains)*], [*PL & EU Statutes*], [*58.3%*], [*83.3%*], [*95.8% (100%)*], [*13.70 s*], [*+25.0 pp Acc. / +66.6 pp Cons.*]
    )
  ],
  caption: [Per-domain canonical results (`N=24`) comparing Variant A (`benchmark_results.csv`, CPU latency) and Variant B. Shaded rows highlight double-negation and carve-out rules.]
) <tab:per_domain>

#figure(
  placement: top,
  scope: "parent",
  [
    #set text(size: 6.85pt)
    #table(
      columns: (2.35fr, 0.72fr, 0.72fr, 0.72fr, 0.72fr, 0.72fr, 0.74fr, 0.92fr, 0.72fr),
      align: (left + horizon, center + horizon, center + horizon, center + horizon, center + horizon, center + horizon, center + horizon, center + horizon, center + horizon),
      stroke: (x, y) => if y == 0 { (top: 1.1pt + black, bottom: 0.7pt + black) } else if y == 6 or y == 12 { (bottom: 1.1pt + black) } else if y == 7 { (top: 0.8pt + black, bottom: 0.35pt + luma(190)) } else { (bottom: 0.35pt + luma(190)) },
      fill: (x, y) => if y == 0 { luma(240) } else if y == 6 or y == 12 { rgb("#eef7ee") } else if calc.even(y) { luma(250) } else { white },
      inset: 2.75pt,
      [*Model & Decoding Regime (RTX 3090, `Q4_K_M`)*], [*Mod. Acc.*], [*Cmp. Acc.*], [*Hybrid Acc.*], [*Exact Keys*], [*N-S Cons.*], [*Lex. Red.*], [*Num.(C) / Bool.(M)*], [*Latency*],
      [*In-Dist ($N=120$):* Base Bielik Mode A (`dict`)], [73.3%], [65.0%], [70.0%], [50.0%], [38.3%], [88.3%], [64.0% / 74.3%], [1205 ms],
      [*In-Dist ($N=120$):* GRPO Bielik Mode A (`dict`)], [70.0%], [70.0%], [71.7%], [50.8%], [40.0%], [76.7%], [76.0% / 68.6%], [984 ms],
      [*In-Dist ($N=120$):* Base Bielik Mode B (Dyn.+CoT)], [67.5%], [85.0%], [80.8%], [100.0%], [64.2%], [92.5%], [*100.0%* / 67.1%], [1075 ms],
      [*In-Dist ($N=120$):* GRPO Bielik Mode B (Dyn.+CoT)], [70.0%], [*85.8%*], [77.5%], [100.0%], [59.2%], [70.0%], [90.0% / 68.6%], [*849 ms*],
      [*In-Dist ($N=120$):* Base Bielik Mode C (Full CoT+Neg.)], [*85.0%*], [*85.8%*], [*91.7%*], [*100.0%*], [75.8%], [*100.0%*], [98.0% / *87.1%*], [2243 ms],
      [*In-Dist ($N=120$):* GRPO Bielik Mode C (Full CoT+Neg.)], [82.5%], [85.0%], [*91.7%*], [*100.0%*], [*77.5%*], [*100.0%*], [98.0% / *87.1%*], [1488 ms],
      [*OOD-48 ($N=48$):* Base Bielik Mode A (`dict`)], [77.1%], [70.8%], [79.2%], [52.1%], [47.9%], [85.4%], [80.0% / 78.6%], [1149 ms],
      [*OOD-48 ($N=48$):* GRPO Bielik Mode A (`dict`)], [79.2%], [66.7%], [77.1%], [54.2%], [50.0%], [64.6%], [75.0% / 78.6%], [961 ms],
      [*OOD-48 ($N=48$):* Base Bielik Mode B (Dyn.+CoT)], [72.9%], [83.3%], [85.4%], [100.0%], [68.8%], [83.3%], [95.0% / 78.6%], [1131 ms],
      [*OOD-48 ($N=48$):* GRPO Bielik Mode B (Dyn.+CoT)], [77.1%], [85.4%], [85.4%], [100.0%], [66.7%], [58.3%], [95.0% / 78.6%], [*841 ms*],
      [*OOD-48 ($N=48$):* Base Bielik Mode C (Full CoT+Neg.)], [*87.5%*], [85.4%], [*91.7%*], [*100.0%*], [*81.3%*], [*95.8%*], [95.0% / *89.3%*], [1693 ms],
      [*OOD-48 ($N=48$):* GRPO Bielik Mode C (Full CoT+Neg.)], [83.3%], [*89.6%*], [*91.7%*], [*100.0%*], [*81.3%*], [93.8%], [*100.0%* / 85.7%], [1517 ms]
    )
  ],
  caption: [Controlled Base (`Bielik-4.5B-v3.0-Instruct-Q4_K_M`) vs. GRPO comparison on RTX 3090 (`/completion`, `temp=0.0`) across In-Dist ($N=120$) and held-out OOD ($N=48$). `Hybrid Acc.` routes numerical rules (`Num.(C)`) to `weryfikuj_przepis` and boolean rules (`Bool.(M)`) to CoT-first neural verdicts.]
) <tab:base_vs_grpo>

== Architectural vs. RLVR Gains and `N=24` vs. `N=120` Reconciliation

Evaluating @tab:ablation_summary and @tab:base_vs_grpo reveals three quantitative findings:
1. *Architectural Upgrades Dominate Verdict Accuracy (Mode A $arrow.r$ C, $p < 0.0001$):* Moving from generic `dict` (Mode A) to flat dynamic GBNF plus double-negation CoT prompting and Hybrid Routing (Mode C) boosted In-Distribution Hybrid Accuracy from `71.7%` (`86/120`, 95% CI `[63.0, 79.0]`) to `91.7%` (`110/120`, 95% CI `[85.3, 95.4]`; discordant `(4, 28)`, McNemar $p < 0.0001$) in GRPO, and from `70.0%` to `91.7%` in Base (`(3, 29)`, $p < 0.0001$). On OOD-48, Mode C raised GRPO compiler accuracy from `66.7%` (`[52.5, 78.3]`) to `89.6%` (`43/48`, `[77.8, 95.5]`, McNemar $p = 0.0074$; Base `70.8%` $arrow.r$ `85.4%`, $p = 0.0156$). Both models suffered `45.8%–50.0%` key failures under Mode A, confirming dynamic GBNF @willard2023efficient is mandatory.
2. *Short-Horizon GRPO (`0.25` epochs) vs. Zero-Shot Base (Base C vs. GRPO C):* On overall Hybrid Accuracy, Base C and GRPO C tied at `91.7%` on both In-Dist ($p = 1.00$) and OOD-48 ($p = 1.00$). Base Mode C slightly exceeded GRPO Mode C on raw `Mod. Acc.` (`85.0%` vs. `82.5%` In-Dist, $p = 0.61$; `87.5%` vs. `83.3%` OOD, $p = 0.73$), whereas GRPO C achieved `89.6%` vs. `85.4%` OOD compiler accuracy ($p = 0.69$) and `100.0%` (`20/20`) on OOD numerical extraction vs. `95.0%` (`19/20`). Without a 150-step Supervised Fine-Tuning (SFT) baseline, these small non-significant accuracy deltas cannot isolate RLVR policy gains from supervised format tuning. In contrast, GRPO yielded highly significant CoT conciseness speedups: **`1.51`#sym.times faster** in In-Dist Mode C ($1488 plus.minus 249$ ms vs. $2243 plus.minus 475$ ms; faster on `114/120` items, paired $t = 15.05, p < 10^(-20)$) and **`1.12`#sym.times** on OOD Mode C ($1517 plus.minus 244$ ms vs. $1693 plus.minus 241$ ms; faster on `31/48`, $t = 3.39, p = 0.0014$). Unconstrained rollouts depressed Mode B lexical Redline OK (`70.0%` vs. `92.5%`), which Mode C restored (`100.0%`).
3. *Reconciling Canonical `N=24` (`95.8%`) with Stratified `N=120` (`59.2%`–`77.5%`):* Why did canonical Variant B score `83.3%` Acc. / `95.8%` N-S consistency (@tab:ablation_summary), while `N=120` GRPO Mode B dropped to `59.2%` consistency (@tab:base_vs_grpo)? Two measured factors account for the gap: *(a) Template hardness:* `N=24` evaluated the first 24 canonical rows (`idx 0..56`, all baseline templates), whereas `N=120` stratified `78/120` distinct templates including paraphrased double negations (`idx 0..472`). On the exact matching 24-clause slice inside `live120_B`, GRPO Mode B scored `79.2%` Mod. Acc. / `91.7%` Cmp. Acc. / `70.8%` Cons. (and `95.8%` Mod. / `91.7%` Cons. in Mode C), versus `67.7%` Mod. Acc. / `56.2%` Cons. on the harder remaining 96 paraphrases. *(b) Endpoint shift:* `/v1/chat/completions` (`temp=0.1`) vs. `/completion` ChatML (`temp=0.0`).

= Discussion & Error Analysis

== Phenomenon \#1: Reward Hacking & Exploratory Audit

When $R_("redline")$ checked only `len >= 20`, GRPO copied violating clauses verbatim. Because DAPO uses $beta=0.0$, this shortcut reflects low-entropy likelihood inertia near initialization $pi_("ref")$ rather than an active KL penalty, aligning with Skalse et al.'s @skalse2022defining theorem on hackable proxy metrics. Adding the $-1.5$ semantic penalty and Mode C length bounds raised lexical Redline OK to `93.8%–100.0%`.

*Exploratory Single-Coder Statutory Audit (`n=96`).* To test whether lexical checks overestimate legal validity, one author audited all *96 OOD violation redlines* across `BASE_A`, `GRPO_A`, `BASE_C`, and `GRPO_C` (`24` violations each, @tab:expert_audit, @tab:case_studies). Because *this coding was unblinded and single-party* without a second Polish legal counsel or inter-annotator Cohen's $kappa$, it constitutes exploratory evidence rather than confirmed inter-expert consensus. Even so, @tab:expert_audit reveals a `-37.5 pp` calibration gap in Base Mode C: despite scoring `91.7%` (`22/24`) lexically, only `54.2%` (`13/24`, 95% CI `[35.1, 72.1]`) met statutory rules, as `minLength=25` pushed Base to add spurious *ius cogens* waivers (*"chyba że uzyska zgodę organów nadzoru"*) and invert `RODO_33` bounds (*"nie krótszym niż 72 godziny"*). GRPO Mode C reached `70.8%` (`17/24`, 95% CI `[50.8, 85.1]`, McNemar vs. Base C: `(3, 7)`, $p = 0.34$), removing all `AI_ACT` and `RODO_33` defects while retaining errors on `KC_483_KARA` and one `RODO_28` connective shift.

#figure(
  placement: top,
  scope: "parent",
  [
    #set text(size: 7.1pt)
    #table(
      columns: (1.5fr, 0.9fr, 1.15fr, 0.8fr, 2.35fr),
      align: (left + horizon, center + horizon, center + horizon, center + horizon, left + horizon),
      stroke: (x, y) => if y == 0 { (top: 1.1pt + black, bottom: 0.7pt + black) } else if y == 4 { (bottom: 1.1pt + black) } else { (bottom: 0.35pt + luma(190)) },
      fill: (x, y) => if y == 0 { luma(240) } else if y == 4 { rgb("#eef7ee") } else { white },
      inset: 2.75pt,
      [*OOD Violation Set ($n=24$)*], [*Lexical OK*], [*Single-Coder Pass (95% CI)*], [*Gap*], [*Primary Legal Failure Mode Observed*],
      [*`BASE_A`* (`dict` schema)], [79.2% (`19/24`)], [62.5% (`15/24`) `[42.7, 78.8]`], [-16.7 pp], [Statute-only citations (`Art. X`), verbatim copy, $>= 72"h"$ inversion],
      [*`GRPO_A`* (`dict` schema)], [70.8% (`17/24`)], [62.5% (`15/24`) `[42.7, 78.8]`], [-8.3 pp], [Citation-only outputs (`KP_151`, `PA_68`), verbatim copy (`KP_36`)],
      [*`BASE_C`* (Dyn. + CoT + Prompt)], [*91.7%* (`22/24`)], [54.2% (`13/24`) `[35.1, 72.1]`], [*-37.5 pp*], [Spurious *ius cogens* carve-outs (`AI_ACT`, `KP_36`, `PA_68`), $>= 72"h"$],
      [*`GRPO_C`* (Dyn. + CoT + Prompt)], [87.5% (`21/24`)], [*70.8%* (`17/24`) `[50.8, 85.1]`], [-16.7 pp], [Eliminates `AI_ACT`/`RODO_33` defects; residual `KC_483` & `TERMINY`]
    )
  ],
  caption: [Lexical Auto-Redlining check vs. exploratory single-coder statutory pass rate across 96 OOD redlines (`n=24` violations per regime; Base C vs. GRPO C McNemar $p = 0.34$).]
) <tab:expert_audit>

#figure(
  placement: bottom,
  scope: "parent",
  [
    #set text(size: 6.8pt)
    #table(
      columns: (1.12fr, 1.52fr, 1.95fr, 2.18fr),
      align: (left + horizon, left + horizon, left + horizon, left + horizon),
      stroke: (x, y) => if y == 0 { (top: 1.1pt + black, bottom: 0.7pt + black) } else if y == 3 { (bottom: 1.1pt + black) } else { (bottom: 0.35pt + luma(190)) },
      fill: (x, y) => if y == 0 { luma(240) } else if calc.even(y) { luma(250) } else { white },
      inset: 2.75pt,
      [*Phenomenon & Rule*], [*Contractual Input Clause ($x$)*], [*Defective Baseline Behavior*], [*Resolved Neuro-Symbolic Behavior*],
      [*#1: Spurious Carve-Out & Inversion*\ (`RODO_33` / `AI_ACT_50` OOD)],
      [_"Incydent ... raportowany jest organowi nadzorczemu w ciągu 96 godzin."_],
      [*`BASE_C` Inequality Inversion:*\ Emits _"w terminie nie krótszym niż 72 godziny ... chyba że uzyska zgodę organu"_ (#text(fill: rgb("#b00020"))[Lexical OK, Legally Invalid])],
      [*`GRPO_C` Compliant Redline:*\ _"raportowany jest organowi nadzorczemu w ciągu 72 godzin od chwili powzięcia o nim wiedzy..."_ (#text(fill: rgb("#1b6e23"))[Statutorily Valid])],
      [*#2: GBNF Key Hallucination*\ (`AI_ACT_50` / `KC_473`)],
      [_"Syntetyczne nagrania wideo będą publikowane bez jakichkolwiek oznaczeń..."_],
      [*Mode A (`zmienne_stanu: dict`):*\ Polish diacritics & typos in 48%–50% of runs: `"generowanie_treści_..."`, `"obejmuje_winie_umyslna"` $arrow.r$ `KeyError` (#text(fill: rgb("#b00020"))[Collapse])],
      [*Mode B/C (Flat Dynamic GBNF):*\ Enforces exact ASCII schema keys (`100.0%` key fidelity) & eliminates `$defs` C++ segfaults (#text(fill: rgb("#1b6e23"))[100% Schema Safe])],
      [*#3: Symbolic Rescue vs. Negation*\ (`RODO_33` / `KC_473`)],
      [_"Powiadomienie o incydencie RODO w terminie 48 godzin."_ ($v^* = 0$)],
      [*Neural Inequality Inversion:*\ CoT claims _"48 godzin jest krótszy niż wymagane 72 godzin"_ $arrow.r$ `"naruszenie": true` (`50.0%` neural Acc.)],
      [*Symbolic Compiler Rescue:*\ Extracts `limit_czasu_zgloszenia_godziny: 48`; `weryfikuj_przepis` computes `48 > 72` $arrow.r$ `False` (#text(fill: rgb("#1b6e23"))[100.0% Compiler Acc.])]
    )
  ],
  caption: [Qualitative failure modes in RTX 3090 logs (`live120_*.jsonl` and `ood48_*.jsonl`): (1) Base spurious carve-out and inequality inversion, (2) Polish diacritic/spelling key hallucinations under untyped `dict` decoding, and (3) Neural inequality inversion rescued by `weryfikuj_przepis`.]
) <tab:case_studies>

== Relating Empirical Behavior to Prior Literature

1. *Quantized Polish Key Drift:* @tab:case_studies clarifies why generic grammar constraints @willard2023efficient faltered under Mode A (`50.0%–54.2%` exact keys): without property-level key enumeration, APT4 Polish subword tokens @ociepa2025bielik inject inflections (`"winie"`, `"tygodni"`), diacritics (`"treści"`, `"obowiązku"`), and typos (`"dlznik"`). Flat per-rule GBNF grammars eliminate all key errors without nested `$defs` segfaults.
2. *Division of Labor in Legal Reasoning:* Coupling Rules-as-Code compilers @merigoux2021catala with neural semantic extraction @garcez2023neurosymbolic yields `98.0%–100.0%` accuracy on numerical statutory rules (`n=50` In-Dist, `n=20` OOD), rescuing frequent neural inequality inversions (`76.0%–80.0%`). Consistent with LegalBench @guha2023legalbench findings on nested legal logic, rigid boolean slots still trail CoT-first verdicts under civil-code double negations (`75.7%–82.1%` vs. `85.7%–87.1%`), and RLVR @shao2024deepseekmath verifies extracted variables $hat(bold(z))$ cleanly while leaving open-ended redline synthesis only partially grounded.

= Full-Document Pipeline Without Rule Oracles

Single-clause evaluation with an oracle `rule_id` $q=(x,r)$ omits four failure modes that arise in law-firm contract review: (i) neutral boilerplate (`85%–90%` of clauses) triggers forced hallucinations if routed unconditionally; (ii) real contracts omit extra-textual facts (such as whether parties qualify as SME vs. large enterprise under Art. 7(2a) or employee tenure under Art. 36 KP); (iii) multi-paragraph contracts split obligations across cross-references (e.g., copyright transfer in `§ 10 ust. 1` with exploitation fields enumerated in `ust. 4–5`); and (iv) unconstrained Auto-Redlining leaks illegal *ius cogens* carve-outs (`29.2%–45.8%` failure rate in @tab:expert_audit). We resolve these bottlenecks in an end-to-end offline Python system (`audytor_kancelaryjny`) expanding the rule set to `16` statutory norms (adding `TERMINY_ZAKAZ_CESJI_MSP` [Art. 9a Delays Act], `PA_74_PRAWA_ZALEZNE_IT` [Arts. 46 & 74(4)(2) PrAut], `UOKIK_385_JEDNOSTRONNA_ZMIANA` [Art. $385^3$(10) KC], and `UOKIK_385_AUTO_PRZEDLUZENIE` [Art. $385^3$(18) KC]).

== Kleene $K_3$ Compiler, Cross-References & Redline Guard

1. *Flat-GBNF Kleene Three-Valued Logic ($K_3$):* Rather than forcing binary guesses when facts lie outside the clause, we lift boolean primitives to flat ASCII enums `{"tak", "nie", "brak_danych"}` and missing integers to sentinel `-1` (avoiding `anyOf`/`$defs` C++ stack faults). The statutory compiler evaluates predicates in Kleene's strong three-valued algebra $cal(K)_3 = \{0, 1, bot\}$ @kleene1952introduction:
#block[
  #set text(size: 7.35pt)
  $ cal(C)_(K_3) : cal(R) times cal(Z)_r^(K_3) --> \{0 ("ZGODNE"), 1 ("NARUSZENIE"), bot ("DO_WERYFIKACJI")\}. $
]
Because $0 and bot = 0$ in $cal(K)_3$, a 30-day B2B payment term evaluates to `ZGODNE` ($30 <= 60$) even when SME status is `brak_danych` ($bot$), whereas a 75-day term ($1 and bot = bot$) yields `WYMAGA_UZUPELNIENIA_FAKTOW` paired with a targeted lawyer control question rather than a false violation.
2. *Two-Stage Multi-Label Routing & Cross-Reference Grounding:* `DOCX` and `PDF` files are segmented into preamble context (party roles, SME declarations, AI risk class) and numbered units (`§ / ust.`). A zero-cost regex pre-filter rejects unambiguous `NIE_DOTYCZY` clauses before a flat-GBNF multi-label `Bielik-4.5B` router selects $0, 1,$ or multiple rules. Prior to auditing, a deterministic resolver (`_resolve_cross_references`) injects cited clauses (`§ X / ust. Y` and sibling exploitation-field lists) into the prompt and grounds procedural penalty clauses (e.g., invoice set-off or cumulative caps under `KC_483_KARA`).
3. *Closed-Loop `Verify-the-Redline`:* Every proposed replacement $hat(c)_("safe")$ for a detected violation undergoes a regex *ius cogens* waiver scan (`"chyba że strony postanowią inaczej"`, `"za zgodą organów"`) followed by symbolic re-extraction and `weryfikuj_przepis_3val`. Candidates failing $cal(C)_(K_3) = 0$ are rejected and replaced by a curated statutory template.

#figure(
  placement: top,
  scope: "parent",
  [
    #set text(size: 6.8pt)
    #table(
      columns: (2.15fr, 0.78fr, 0.88fr, 1.05fr, 1.85fr, 0.68fr),
      align: (left + horizon, center + horizon, center + horizon, center + horizon, left + horizon, center + horizon),
      stroke: (x, y) => if y == 0 { (top: 1.1pt + black, bottom: 0.7pt + black) } else if y == 7 { (bottom: 1.1pt + black) } else if y == 2 or y == 6 { (top: 0.7pt + black, bottom: 0.35pt + luma(190)) } else { (bottom: 0.3pt + luma(200)) },
      fill: (x, y) => if y == 0 { luma(240) } else if y == 1 or y == 5 { rgb("#eef7ee") } else if y == 2 { rgb("#fff5f5") } else { white },
      inset: 2.75pt,
      [*Full-Document / Real-World Suite (RTX 3090, No Oracle)*], [*Clauses*], [*Neutral (`NIE_DOT.`)*], [*Key Outcome / Recall*], [*Verified Breakdown & Ablation Notes*], [*Wall Time*],
      [*Controlled 4-Doc E2E Suite* (`DOCX`/`PDF`/`TXT`, 16 rules)], [28], [100.0% (`6/6`)], [*90.9%* (`20/22` $K_3$)], [`100.0%` (`22/22`) routing recall; `7` LLM redlines verified, `9` fallback], [89.7 s],
      [`gov.pl` `fe_design_system.pdf` *(no XRef / proc. guard)*], [118], [88.1% (`104`)], [8 False Viol.], [`§ 10` copyright subclauses & penalty set-offs misflagged in isolation], [58.2 s],
      [`gov.pl` `fe_design_system.pdf` *(+XRef & proc. guard)*], [124], [88.7% (`110`)], [*0 False Viol.*], [`13` compliant, `1` `DO_WERYF.` (catches real 5+5 yr silent auto-renewal)], [39.2 s],
      [`gov.pl` `kis_umowa_it.pdf` (18 pp. IT contract)], [105], [84.8% (`89`)], [`2` Viol. / `2` Ver.], [Catches real Art. 9a assignment ban (`DO_WERYF.`); `2` 4.5B FPs], [41.5 s],
      [*All 4 `gov.pl` Contracts Combined* (`74` pages PDF)], [528], [*88.6%* (`468`)], [`37` OK / `16` Ver.], [`7` flagged violations across IT & GDPR/DPA (`paih` 25p, `uzp` 17p)], [167.3 s],
      [*`PAC / UOKiK` Consumer Transfer* (`n=28`, @augustyniak2022lepiszcze)], [28], [—], [40.0% / 69.2%], [`6/15` abusive caught, `9/13` safe clean; exposes B2C & role-flip limits], [44.1 s]
    )
  ],
  caption: [Oracle-free End-to-End evaluation on RTX 3090 across (1) 4 multi-clause benchmark contracts (`16` rules), (2) 4 authentic Polish public-procurement PDFs from `gov.pl` (`74` pages, `528` clauses, including cross-reference ablation on `fe_design_system.pdf`), and (3) 28 real consumer clauses from `laugustyniak/abusive-clauses-pl`.]
) <tab:e2e_realworld>

== End-to-End & In-the-Wild Empirical Findings

@tab:e2e_realworld summarizes three Oracle-free evaluations on RTX 3090:
1. *Multi-Contract E2E Accuracy (`90.9%`):* Across 4 full contracts (`DOCX`, `PDF`, `TXT`) covering multi-label clauses and unstated party sizes/tenures, the router retrieved `22/22` (`100.0%`) target rule instances while rejecting `6/6` neutral clauses. Exact $K_3$ status reached `90.9%` (`20/22`), accurately flagging 75-day invoices without SME metadata and 4-week employment notices without tenure as `WYMAGA_UZUPELNIENIA_FAKTOW`. `Verify-the-Redline` accepted `7` compliant LLM rewrites and intercepted `9` defective rewrites (including a hallucinated `"chyba że strony postanowią inaczej"` loophole on `PA_68`), substituting statutory templates.
2. *In-the-Wild `gov.pl` Procurement PDFs (`74` Pages, `528` Clauses):* Auditing four unedited Polish public-sector IT and GDPR contracts took `167.3` s total (`3.16` pages/s) and filtered `88.6%` (`468/528`) neutral clauses. Without cross-reference resolution, `fe_design_system.pdf` (`14` pages) produced `8` false-positive violations because `§ 10 ust. 1–2` transferred copyright while enumerating exploitation fields in `ust. 4–5`. Enabling `_resolve_cross_references` and procedural-penalty grounding eliminated all `8` false positives (`0` violations, `13` compliant, and `1` genuine `DO_WERYFIKACJI` catch on a 5-year silent license auto-renewal in `§ 10 ust. 6`), while `kis_umowa_it.pdf` (`§ 4 ust. 6`) surfaced a real blanket assignment ban lacking an Art. 9a SME carve-out. Remaining 4.5B false positives stemmed from syntactic inversions (confusing statutory interest on late penalty payments with a monetary penalty in `kis § 7 ust. 7`, and misreading fee-exhaustion phrasing on derivative rights).
3. *Consumer `PAC / UOKiK` Boundary (`40.0%` Recall, `69.2%` Specificity):* Testing `15` adjudicated abusive and `13` safe clauses from `abusive-clauses-pl` @augustyniak2022lepiszcze yielded `40.0%` (`6/15`) recall and `69.2%` (`9/13`) safe specificity (`4` FPs). Inspection isolates two concrete boundaries: `9` missed B2C clauses concerned general negligence or lost property (`Art. 385^3(2) KC`) outside our B2B *ius cogens* ruleset, while `Bielik-4.5B` misclassified an insurance carve-out (`Art. 827 § 1 KC`: insurer non-liability for *insured's* intentional fault) due to party-role inversion.

= Conclusion, Limitations & Ethics

We presented a local Zero-Human-Data Neuro-Symbolic Legal AI architecture coupling `Bielik-4.5B-v3.0-Instruct` (`Q4_K_M` GGUF) with a deterministic Python compiler (`weryfikuj_przepis`). On clause-level benchmarks (`N=120`, `OOD-48`), flat per-rule GBNF typing and Hybrid Routing raised accuracy from `71.7%` to `91.7%` ($p < 0.0001$, `100.0%` key fidelity), while short-horizon DAPO-GRPO (`150` steps) accelerated Mode C inference by `1.51`#sym.times ($p < 10^(-20)$). Lifting the rule oracle via two-stage routing, cross-reference resolution, Kleene $K_3$ three-valued deduction, and `Verify-the-Redline` achieved `90.9%` E2E accuracy on multi-clause contracts and audited `74` pages (`528` clauses) of authentic `gov.pl` IT/GDPR contracts in `167.3` s with `88.6%` boilerplate filtering.

*Limitations & Ethics.* Four limitations remain: (i) In-Distribution clause tests (`N=120`) share $approx 25\%$ unsupervised prompt overlap with GRPO rollouts (`0%` on `OOD-48`, E2E, `gov.pl`, and `PAC`), and a 150-step SFT-only control is not yet isolated; (ii) clause-level redline coding (`n=96`) was single-annotator without inter-rater Cohen's $kappa$; (iii) `4.5B` quantized extractors remain vulnerable to party-role inversions (`Art. 827 § 1 KC`) and complex fee-exhaustion syntax, motivating `11B–14B` local backbones; and (iv) open-ended B2C fairness (`Art. 385^1 KC`) requires broader rulesets beyond B2B *ius cogens*. All outputs serve strictly as technical triage support (`.docx` margin comments and HTML risk tables) requiring review and sign-off by a qualified legal professional (*radca prawny* or *adwokat*).

#v(0.05em)
#heading(numbering: none)[References]
#set text(size: 7.0pt)
#set par(leading: 0.34em, spacing: 0.27em, first-line-indent: 0pt)

#bibliography("references.bib", title: none, style: "ieee")
