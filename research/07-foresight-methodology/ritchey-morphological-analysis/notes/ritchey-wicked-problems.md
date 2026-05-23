# Notes — Ritchey, *Wicked Problems* (Springer, 2011) + supplementary sources

Sources:
- Ritchey, T. (2002/rev. 2013). "General Morphological Analysis: A general method for non-quantified modelling." swemorph.com/pdf/gma.pdf — read directly from saved PDF
- Ritchey, T. (2015). "Principles of Cross-Consistency Assessment in Morphological Modelling." *Acta Morphologica Generalis* 4(2), 1–20. swemorph.com/amg/pdf/amg-4-2-2015.pdf — read directly from saved PDF (the definitive CCA reference)
- Ritchey, T. (2017). "Facilitating GMA Workshops for Modelling Wicked Problems." *Acta Morphologica Generalis* 6(2), 1–14. swemorph.com/amg/pdf/amg-6-2-2017.pdf — read directly from saved PDF
- Ritchey, T. (2022). "General Morphological Analysis: An overview." *Academia Letters*, Article 4620. swemorph.com/pdf/gma-overview.pdf — read directly from saved PDF
- Ritchey, T. (2003). MA/Carma: Advanced Computer Support for General Morphological Analysis. swemorph.com/pdf/macasper1.pdf — read directly from saved PDF
- Web searches and secondary sources confirming solution-space quotient figures
Date: 2026-05-23

---

## 1. The CCA Scoring Scale — Symbols, Not Numbers

Ritchey's CCA does **not** use a numerical scale (no 0–3 or −2 to +2 ratings). The standard assessment uses **three symbolic keys**, chosen under time pressure during the original 1995 software implementation and retained ever since (Ritchey 2015, p. 13 footnote):

- **— (hyphen)** = Possible; what one would expect; good fit; optimal relationship
- **K** = Possible, but not optimal; on the boundary; unlikely but viable; a "borderline" case
- **X** = Impossible; the pair cannot coexist; a hard constraint

Each of these three degrees can in turn be **typed** (i.e., labelled by constraint category): formal, empirical, or normative. The MA/Carma software (the dedicated GMA tool, in continuous development since 1995) stores both the symbol and the constraint-type annotation, plus free-text documentation of the rationale, in each assessment cell.

Zwicky (1969) and Rhyne (1981) — the pre-computer practitioners — used only a **binary** distinction: possible or not. The introduction of the K-grade and the type annotations was a direct consequence of computer support arriving in the mid-1990s (Ritchey 2015, §2 "Degree of constraints"). This is the correct historical baseline: early GMA = binary; modern computer-aided GMA = three-level graded.

The software enforces one hard constraint: every value range must have at least one "—" or "K" for every other value it is paired against. A value range that generates only X-marks "chokes" the model and must be given an "Off-Switch" value such as "None of the above" or "Not relevant" to restore exhaustiveness (Ritchey 2015, §5 "Choked value ranges").

---

## 2. Three Types of Constraints and Their Ordering

Ritchey draws a strict three-way distinction (Ritchey 2002/2013 §CCA; Ritchey 2015 §3.1):

**a. Formal (logical/analytic) contradictions** — based solely on the conceptual structure of the value pair, containing no empirical content. Example from the Swedish Bomb Shelter model: "Only largest cities" (Geographic priority) vs. "All get same shelter quality" (Policy orientation) — a blatant logical contradiction regardless of empirical facts or normative preferences. Formal contradictions are relatively rare in morphological models of social/policy problems; they are most common when non-orthogonal parameters are included deliberately to expose stakeholder inconsistencies (Ritchey 2015, p. 8–9). Ritchey argues that their presence is a *feature*, not a bug: wicked problems are, by definition, internally inconsistent, and surfacing these contradictions is one of GMA's primary diagnostic values.

**b. Empirical incompatibilities** — relationships judged impossible or highly improbable on the basis of acquired knowledge of the world: natural laws, the present state of technology, resource constraints. Example from the Multi-Hazard Disaster Risk study (Kobe): earthquake cannot (yet) be prevented, so the pair (Earthquake, "Prevent the hazard itself") receives an X; tsunami and volcanoes receive the same. Adjacent cases that are merely *unlikely* (not physically impossible) receive the "?" flag or K-grade, marking them as boundary cases for further discussion (Ritchey 2015, p. 9, Fig. 7).

**c. Normative constraints** — prescriptive or proscriptive judgements about what ought or ought not to be. Ritchey divides these into:
- *Normative-practical*: "good practice" from a strategic, operational, or functional standpoint — what is reasonable, effective, or functional. Contains an empirical component (based on experience of what works), but is prescriptive.
- *Normative-ethical*: value-based judgements concerning ethical, ideological, or moral grounds. Example: the "moral values" row in the Asian Ministry of Education student-assessment model — whether assessing moral values for different institutional purposes is acceptable on ethical grounds (Ritchey 2015, p. 11–12, Fig. 9).

**Critical procedural rule**: normative judgements must **not** initially influence the CCA. Logical and empirical assessments are made first; normative constraints are layered on afterwards and must always be clearly designated as such. The rationale: "We must first investigate what is possible, before making judgements about what is, and what is not, desirable" (Ritchey 2002/2013, p. 6). In practice, most morphological models of policy/social problems contain a mixture of empirical and normative constraints; some are almost totally empirical, others almost totally normative (Ritchey 2015, p. 12).

Beyond these three, **user-defined flags** can be created for specific purposes: "This is possible but unrealistically expensive," "This is possible but requires a policy decision from higher-ups," "This is a wild card via emerging technology," etc. The "decision point" flag is particularly important for strategy and management models, enabling issues that require senior organisational decisions to be collected and escalated separately (Ritchey 2015, §5 "Flagging decision points").

---

## 3. The Solution Space and Survival Rate

**Canonical figure**: "For most morphological fields the solution space quotient lies somewhere between 1–10%" (Ritchey 2015, p. 16). Equivalently stated in Ritchey 2022: "a typical morphological field can be reduced by 90% or even 99%."

The *solution space quotient* is defined formally as: (number of simple configurations in the solution space) / (number of simple configurations in the total problem space). Low quotient = hyper-constrained model; quotient near 1 = hyper-coherent model. Neither is inherently problematic — both are expressions of the problem's nature. Hyper-coherent outcome spaces are common in long-term scenario models, where empirical uncertainty is high and few combinations can be confidently excluded (Ritchey 2015, p. 16).

**Worked example — HazMat Preparedness Model** (Ritchey 2015, §3): Five parameters with value counts 4×4×4×3×4 = **768 simple configurations**, assessed via a CCA matrix with **10 parameter blocks** and **144 assessment cells**. The completed CCA matrix (Figure 11) shows X-marks and K-marks clustered in the corners of parameter blocks — the characteristic pattern for models with ordinal/scaled parameters, where pairwise extremes of opposite scales are incompatible.

**Worked example — Swedish Bomb Shelter Model** (Ritchey 2002/2013): Six-parameter segment with 4×4×4×3×3×4 = **2,304 configurations**; the full 10-parameter model contained **over 500,000 configurations**. The CCA matrix for the 6-parameter segment is shown in Figure 3 (Ritchey 2002/2013), with X-marks on 15 pairwise cells out of the visible assessment matrix.

**Worked example — Swedish National Defence Research Agency Organisational Model** (Ritchey 2022): Seven parameters, 6×6×6×6×6×4×6 = **186,624 simple configurations**. Used as a "what-if" inference laboratory where any variable can be designated as driver/input and any other as output.

---

## 4. CCA as Feasibility Filter, Not Probability Filter

This is one of the most operationally important distinctions in Ritchey's framework. From the 2002/2013 paper (p. 5): "Note that there is no reference here to causality or direction, but only to (mutual) consistency." The CCA is explicitly **not** a cross-impact analysis in the traditional foresight sense (which estimates the probability that one event affects the probability of another). It asks only: *Can these two values coexist in a logically and empirically coherent configuration?*

The solution space that results is a **feasibility space** — the set of all configurations that are internally consistent. It contains no probability weights. All retained configurations are equally "possible" in the sense of not having been excluded on grounds of impossibility. This is precisely why GMA is suited to wicked problems: in domains of deep uncertainty, assigning probabilities is not justified, but feasibility can still be assessed through expert judgement.

That said, the K-grade introduces a **weak degree of likelihood** signalling: K-marked pairs are viable but suboptimal or far-fetched, so configurations containing many K-marks are implicitly less "expected" than all-hyphen configurations. This is not a formal probability but a qualitative signal available for downstream interpretation.

---

## 5. Maximum Tractable Field Size and Parameter Count

Two distinct practical ceilings operate:

**Computational/analytical ceiling**: A field of **100,000 formal configurations** requires "no more than a few hundred pair-wise evaluations" to reduce to a solution space (Ritchey 2002/2013, p. 6). The key asymmetry: configurations grow as a product (exponential/factorial), but assessment cells grow only as a quadratic polynomial (½N(N−1) × average pairwise values²). Formal table from Ritchey 2015, Table 1 (for v=4 values per parameter):

| N (parameters) | Parameter blocks | CCM cells (Dt) | Configurations (Ct) |
|---|---|---|---|
| 5 | 10 | 160 | 1,024 |
| 6 | 15 | 240 | 4,096 |
| 7 | 21 | 336 | 16,384 |
| 8 | 28 | 448 | 65,536 |
| 9 | 36 | 576 | 262,144 |

**Workshop practical ceiling**: For a 2-day facilitated workshop with a new client, Ritchey recommends keeping the initial model to **5–7 parameters**, generating under ~50,000 configurations, so that a complete analysis-synthesis cycle (field construction + CCA) fits within the workshop time (Ritchey 2017, §4 "Synthesis phase"). Fields larger than ~50,000 configurations may require additional workshop days for the CCA alone. Parameters can be added incrementally in subsequent workshops; this is presented as one of GMA's structural advantages.

**Group size ceiling**: Optimal workshop group = **7 participants** (Ritchey 2017, p. 8). Larger groups become unmanageable given the quadratic growth of dyadic participant relationships (7 = 21 dyadics; 8 already degrades interaction quality noticeably).

---

## 6. Dimension Selection: Iterative, Not Predetermined

Ritchey explicitly rejects the idea of fixed a-priori criteria for which parameters to include. The correct approach is iterative and process-driven (Ritchey 2015, §A "Determination of parameter connectivity"):

- Parameters are "connected" if varying values along one parameter's range reveals at least one value incompatible with some value in the other parameter. Connection must be **direct**, not merely indirect (via a third parameter). Over-connecting a model — imposing spurious direct connections between parameters that are only indirectly linked — causes over-constraining and risks producing a truncated solution space.
- The question to ask at every parameter block: "Is there really a DIRECT relationship between these two parameters?" (Ritchey 2015, p. 6).
- Value granularity (resolution) is resolved *during* the CCA: if two adjacent values in a parameter are assessed identically across the whole model, they can be fused; if a single value is too coarse to differentiate important relationships, it must be split. This "over/under resolution" adjustment is a normal part of the iterative CCA process (Ritchey 2015, §5 "Over- and Under-Resolution").
- In workshop practice, parameters are identified via a "focus question" of the form: "What are the most important factors (parameters/variables) concerning [the problem area], and how are these factors related to each other?" This question is provisional and evolves during the workshop (Ritchey 2017, §4 "Analysis phase").
- From the 2017 guidelines: identify the "principal, general areas of competence needed for the structuring of the problem space." Avoid duplicate competencies; avoid overly specialised ones (bring specialists in as needed rather than making them full parameters). Represent different stakeholder perspectives across parameters where possible.

The iterative character is non-negotiable: "GMA is an iterative design process, not a linear step-by-step procedure. At any given point in the process, the meaning of parameters may shift, values may change, and one may need to re-evaluate the whole field." (Ritchey 2015, p. 6).

---

## 7. CCA as "Garbage Detector" and Audit Trail

A secondary function of CCA — equally important in Ritchey's framing — is what he calls "garbage detection": poorly defined parameters and incomplete value ranges become immediately apparent when consistency assessment begins, because ill-defined concepts cannot be cross-referenced coherently. This forces conceptual precision and consensus among workshop participants on the meaning of terms. The resulting CCA matrix provides a traceable "audit trail" of all judgements, which Ritchey regards as essential for reproducibility in non-quantified modelling and for presenting results to clients and stakeholders (Ritchey 2002/2013, p. 8; Ritchey 2015, §5 "Documentation"). Each X- or K-marked cell should carry written documentation of the rationale; undocumented assessments are considered incomplete.
