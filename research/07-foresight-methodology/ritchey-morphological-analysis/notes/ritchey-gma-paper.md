# Notes — Ritchey GMA Paper (swemorph.com)
Source: https://www.swemorph.com/pdf/gma.pdf (primary); https://www.swemorph.com/pdf/psm-gma.pdf (supplementary — JORS 2006 paper)
Date: 2026-05-23

---

## 1. CCA (Cross-Consistency Assessment) — Step-by-Step Procedure

CCA is Ritchey's name for what Zwicky called the "principle of contradiction and reduction": the process of reducing the total set of formally possible configurations in a morphological field down to a solution space of internally consistent configurations.

**Exact procedure:**

1. **Enumerate all parameter-value (condition) pairs across different parameters.** Only cross-parameter pairs matter; within-parameter pairs are by definition mutually exclusive and do not need assessment.
2. **Arrange these pairs in a cross-impact matrix** (rows and columns are conditions, upper-triangular half is filled). For a field with N total conditions across all parameters, the number of cross-parameter pairs to evaluate grows as a quadratic polynomial — specifically in proportion to the triangular number series — not exponentially. Ritchey's rule: a field with 100,000 formal configurations requires no more than a few hundred pair-wise evaluations.
3. **For each pair, make a judgment about whether the two conditions can coexist** — i.e., represent a consistent relationship. The evaluation is symmetric (no directionality or causality is asserted). Three grounds for declaring incompatibility:
   - **Logical contradiction**: the two conditions are conceptually or definitionally incompatible (e.g., "all persons get the same shelter quality" vs. "geographical priority for shelter allocation").
   - **Empirical implausibility**: the pair can be imagined logically but is judged highly improbable or unrealistic given known empirical relationships.
   - **Normative constraint**: the pair is ruled out on ethical or political grounds. Ritchey's instruction: normative judgments must be made *after* logical and empirical ones, clearly designated as such, and never confused with factual considerations. "We must first investigate what is possible, before making judgements about what is, and what is not, desirable."
4. **Mark incompatible pairs** in the cross-consistency matrix (the GMA paper shows X-marks; the MA/Carma software renders incompatible cells in a distinct color).
5. **Propagate exclusions computationally**: any full configuration (one condition selected from each parameter) that contains *any* incompatible pair is removed from the solution space. This is done by the software; it would be intractable by hand for large fields.
6. **The surviving configurations constitute the solution (or outcome) space** — an internally consistent subset of the formal field.
7. **Use the constrained field as an inference model**: designate any parameter or set of parameters as "input" (driver), and read off the consistent output configurations. Both single-driver and multi-driver queries are supported. The model is symmetric — inputs and outputs can be reversed arbitrarily.

The GMA paper also documents that when groups cross-assess the same morphological field independently, comparing divergent assessments is methodologically productive — it surfaces hidden normative or empirical disagreements between stakeholders.

---

## 2. Morphological Matrix Construction

**Parameters (dimensions) vs. conditions (states/values):**

- A **parameter** (also called dimension or variable) is a discrete issue, factor, or aspect of the problem complex. Parameters are heterogeneous — technical, financial, political, and ethical issues can all coexist in a single field. GMA imposes no formal constraint on mixing qualitative issue types.
- Each parameter is assigned a **range of discrete conditions** (also called values, states). Conditions represent the possible relevant states that parameter can take on. They must be mutually exclusive within their parameter.
- The **morphological field** (or Zwicky box) is formed by placing parameters in parallel columns, conditions listed below each. A specific configuration is a path selecting exactly one condition from each column.
- **Configuration count** = product of condition counts across all parameters. Example from the shelter study: 4×4×4×3×3×4 = 2,304 configurations for the 6-parameter pedagogical excerpt; the full 10-parameter model yielded over 500,000 configurations.
- **Format distinction**: a typological field uses physical spatial coordinates (limited to three dimensions in Cartesian space); a morphological field places parameters in parallel columns, freeing the representation from spatial constraint and allowing any number of dimensions.
- Zwicky's original propulsive system morphology used 6 parameters and produced 576 formal configurations (from the JORS paper, Figure 1: "containing 6 parameters and 576 formal configurations").

**Group process notes**: The JORS paper specifies working groups of no more than 6–7 subject specialists, with two facilitators. A full modelling job takes 2–15 workshop days. Virtually all work happens in the workshop; the software records and documents in real-time.

---

## 3. Field Reduction by CCA — Percentage That Survives

The GMA paper (gma.pdf) does not give a specific percentage; it focuses on the quadratic vs. exponential complexity argument. However, the JORS paper (psm-gma.pdf, p. 6) provides the explicit figure:

> "Using this technique, **a typical morphological field can be reduced by up to 90 or even 99%**, depending on the problem structure."

Worked example from the JORS paper's EPR (Extended Producer Responsibility) case:
- **Strategy field**: 8 parameters → 34,560 formal configurations → after CCA, **480 strategies deemed realistic** = ~1.4% survival rate (reduction of ~98.6%).
- **Scenario field** (8 parameters, 20,736 configurations): scenario fields are noted as exceptions — they are harder to reduce because future contingencies that seem improbable today may be realistic in 5–50 years. For scenario fields, Ritchey recommends working *backwards*: select driver parameters, pick configurations varying those drivers, then assess chosen configurations for consistency.

**Implication for machine-card design**: The power of CCA lies in the fact that socially and technically constrained problem structures will have many incompatible pairs, yielding dramatic compression. A field that is mostly unconstrained (all conditions are compatible with all others) will survive CCA nearly intact; this is a signal the parameters are poorly chosen or too abstract.

---

## 4. Parameter Type Typology

The GMA paper and the JORS paper do **not** provide a formal typology of parameter types (nominal, ordinal, binary, continuous, etc.). Parameters are treated uniformly as sets of discrete, mutually exclusive, qualitatively defined conditions. No special handling is described for ordered vs. unordered values.

Practical observation from the text: all conditions are essentially **nominal** — they are named states without implied ordering or metric distance. Even apparently ordered conditions (e.g., "high/medium/low funding") are treated as discrete named values in the cross-consistency assessment. The method is explicitly designed for non-quantifiable problem complexes where metric structure is absent or meaningless.

One structural implication: conditions that are sub-states of a continuous variable should be discretized into a small number of named, meaningfully distinct states before entering the morphological field. No guidance on optimal granularity is given in these papers.

---

## 5. Software Implementation — MA/Carma and Computational Complexity

**Development history**: Computer support for GMA was developed from 1995 onward at FOI (Swedish Defence Research Agency). The software has gone through multiple generations (at least four as of the JORS paper, 2006). The current product is named **MA/Carma** (earlier called MA/Casper per the JORS reference list). It is a Windows XP/Vista/7/8/10 application written in C++.

**Core computational insight — why CCA is tractable**:
> "While the number of configurations in a morphological field grows exponentially (or 'factorially') with each new parameter, the number of pair-wise relationships between conditions grows only as a quadratic polynomial — more specifically, in proportion to the triangular number series."

If T is the total number of conditions across all parameters, the number of cross-parameter pairs is bounded by T(T−1)/2 minus within-parameter pairs. For a typical 8–10 parameter field with 3–5 conditions each (say 35 total conditions), this yields around 500–600 pairs, of which perhaps 200–400 are cross-parameter pairs worth assessing. Meanwhile the configuration space may be 50,000–500,000+. The software handles propagation of exclusions automatically.

**MA/Carma functional capabilities** (from macarma.html):
- Full CCA matrix editing and propagation
- Single-driver and multi-driver inference (if-then / input-output modeling)
- Color-coded configuration display (red = selected input; blue/black = consistent output)
- Scenario generator: enumerate all consistent configurations, filter by driver
- Relational database development for storing and comparing configurations
- Two linking modes for paired scenario+strategy fields: "quick method" (treat scenario as gestalt) and "thorough method" (assess each scenario's internal states against each strategy parameter — 8x more evaluations, more rigorous)

**Stated caveat**: "the successful application of computer-aided morphological analysis requires qualified facilitation by analysts experienced in the method. It is not suitable as a 'do-it-yourself' software implementation."

---

## 6. Worked Example — Swedish Bomb Shelter Program

Source: both papers; the GMA paper uses it as the primary pedagogical case.

**Problem**: Future of Sweden's Cold War bomb shelter program — a policy problem mixing technical, financial, political, and ethical dimensions.

**Morphological field (pedagogical excerpt, 6 of 10 original parameters)**:
- Configuration space: 4×4×4×3×3×4 = **2,304 formal configurations**
- Full 10-parameter original: **over 500,000 configurations**

**CCA example incompatibility** (verbatim from GMA paper): "the condition that 'All get same shelter quality' is not consistent with any form of geographical priority." This single incompatible pair eliminates all configurations containing both conditions.

**Post-CCA inference examples**:
- Single-driver query (Figure 4): "Given the policy decision that every person shall have the same shelter quality, what is the option space concerning the other parameters?" — yields a clustered output of consistent configurations.
- Triple-driver query (Figure 5): three conditions simultaneously designated as input; the model returns only configurations consistent with all three.

**Second worked example — EPR (JORS paper)**:
- Two linked 8-parameter fields: a "scenario field" (external factors, 20,736 configurations) and a "strategy field" (internal EPR system factors, 34,560 configurations).
- Strategy field after CCA: 480 viable strategies (~1.4% survival).
- Linked query example (Figure 6 verbatim): "If we want to develop an EPR system based on general legislation and international markets, with emphasis on detailed material-group sorting, what are the other consistent internal conditions for such a system, and with which external scenario configurations is this system most compatible?"

---

## 7. Ritchey's Guidelines on Tractable Dimensions and States

No explicit threshold table is given, but the following bounds emerge from the two papers:

- **By hand**: feasible for small fields. "It is fairly easy — by hand — to identify and mark out a few dozen realistic policy configurations" from a 2,304-configuration field. The full 500,000-configuration field is "far too many to deal with by hand."
- **With software**: the JORS paper notes that even before computer support, practitioners were limited to "as few as six or seven variables" before it became "a considerable task." Computer support removes this bottleneck in principle.
- **Practical scale of actual projects**: the two worked examples use 6–10 parameters. The JORS paper states "a typical morphological field of 6–10 variables can contain between 50,000 and 5,000,000 formal configurations." All Ritchey's documented projects appear to use roughly 6–12 parameters.
- **Cross-consistency evaluation effort**: "a morphological field involving as many as 100,000 formal configurations requires no more than a few hundred pair-wise evaluations." This is the binding practical constraint — human evaluator bandwidth for the CCA matrix, not software computation.
- **Group size**: no more than 6–7 subject specialists per group; larger knowledge bases handled by parallel groups or specialist guest sessions.

Implicit guideline: keep each parameter to 3–6 conditions to maintain a tractable CCA matrix and meaningful condition distinction. Fields with very many conditions per parameter inflate the CCA matrix quadratically without proportionally increasing insight.

---

## 8. Definitions of "Consistent", "Incompatible", "Uncertain" in CCA

**Consistent** (Ritchey's term: "can coexist"): two conditions from different parameters represent a consistent relationship if they are logically compatible, empirically plausible, and not ruled out by designated normative constraints. Consistency is symmetric and non-causal — it does not imply one condition causes or implies the other, only that both can simultaneously hold in a valid configuration.

**Incompatible** (Ritchey's term: "mutually incompatible", "blatant contradiction"): a pair of conditions is incompatible if their coexistence would constitute a logical contradiction, an empirically implausible state, or a normatively excluded state. Any configuration containing an incompatible pair is eliminated from the solution space. Three sub-types:
- Logical: based on conceptual or definitional relationships between the conditions.
- Empirical: based on expert judgment that the pair is highly improbable in the real world.
- Normative: based on ethical or political constraints (must be explicitly labeled as normative, applied after logical/empirical assessment, never conflated with factual constraints).

**Uncertain / "to what extent"**: the GMA paper notes that the pair-wise judgment is made "as to whether — or to what extent — the pair can coexist." This phrasing suggests a graded or scalar assessment in the software, not purely binary. The MA/Carma page describes X-marks for incompatible pairs but does not specify a numerical scale. The ma.html page implies categorical treatment (compatible vs. incompatible) in the basic procedure, but the "to what extent" language leaves open a partial-compatibility rating. No explicit scale (e.g., −2 to +2) is published in these papers; the software documentation would be required to confirm the exact rating scheme used internally.

**Key principle**: the CCA produces a *qualitative* consistency model, not a probabilistic one. No likelihoods or confidence intervals are attached. The method is explicitly designed for non-quantifiable problem complexes where probability estimates would be spurious.
