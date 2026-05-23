# Notes — Smith, Voß & Grin (2010) "Innovation studies and sustainability transitions"

**Source**: Smith, A., Voß, J., & Grin, J. (2010). "Innovation studies and sustainability transitions: The allure of the multi-level perspective and its challenges." *Research Policy* 39(4), pp. 435–448.
**Accessed**: Semantic Scholar metadata + abstract + secondary summaries (full text behind ScienceDirect paywall); cross-referenced with Geels 2019 review which cites this paper extensively.
**Confidence**: Abstract + secondary summary; key arguments reconstructed from multiple citations

---

## Core thesis

Smith, Voß & Grin position MLP within the history of innovation studies for sustainable development. They argue that MLP's "allure" comes from its ability to capture the "bigger picture" of long-term transformative change, but that this allure comes with analytical challenges.

Their central claim: the history of innovation studies for sustainable development can be explained as a process of **linking broader analytical frameworks to successively larger problem framings** — from product to system to regime to landscape level of analysis.

---

## MLP's strengths (the "allure")

- MLP provides a **multi-scalar framework** that links micro-level niche activities, meso-level regime dynamics, and macro-level landscape trends — something single-level frameworks cannot do
- It offers **historical depth**: transitions are traced over decades or centuries, avoiding short-termism
- It provides a **typology of pathways** (Geels & Schot 2007) that can be operationalized for empirical analysis
- It bridges technology studies (evolutionary economics, innovation studies) with sociology (institutions, actor practices)

---

## Key challenges and criticisms raised

1. **Agency underspecified**: MLP tends to describe transitions in terms of system dynamics rather than the specific actions of actors. Who does what, and why, is underdetermined.

2. **Political economy absent**: MLP's early formulations bracket power relations, treating regime stability as cognitive/technical rather than political. Incumbent actors' political strategies are undertheorized.

3. **Normative ambiguity**: MLP is presented as descriptive but implicitly valorizes certain transition types (niche-based innovation breaking through regimes). The normativity is latent, not explicit.

4. **Operationalization difficulty**: What counts as a "regime"? How do you delimit it empirically? The landscape level is a "residual category" — whatever is not niche or regime ends up there.

5. **Evolutionary teleology**: The niche → regime substitution logic has an implicit directionality (niches are good, regimes are bad, change is progress). This creates analytical bias.

---

## Two-axis pathway reformulation (as cited in Geels 2019)

Geels (2019) cites Smith et al. [61] as reformulating the four pathways along two axes. The exact axis labels are not confirmed from available text, but Geels 2019 (full text) says Smith et al. used:
- **Degree of coordination** (high vs. low): How organized are transition actors? Are they coordinating explicitly or emerging bottom-up?
- **Resource locus** (regime-internal vs. external): Do the resources for transition come from inside the existing regime or from outside it?

These axes yield four types:
1. **Purposive transition**: High coordination + external resources (deliberate policy-driven transformation)
2. **Endogenous renewal**: High coordination + regime-internal resources (incumbents reform from within)
3. **Reorientation of trajectories**: Low coordination + regime-internal (emergent regime adaptation)
4. **Emergent transformation**: Low coordination + external (grassroots niche breakthrough)

**Note**: These are loosely analogous to the Geels & Schot 2007 four pathways but organized differently. The mapping is approximate:
- Technological substitution ≈ Purposive transition (high coord; external niche resources)
- Transformation ≈ Endogenous renewal (incumbents reorient internally)
- Reconfiguration ≈ Reorientation of trajectories (emergent, regime-internal)
- De-alignment/re-alignment ≈ Emergent transformation (low coord; multiple external niches)

---

## Implications for Prime Radiant

- The **agency gap** in MLP maps onto Bryant's `has_interiority: bool` — machines with interiority (for-itself) are the agents whose strategic behavior MLP underspecifies. Simulator should track actor-strategy as `has_interiority=True` nodes.
- The **political economy critique** maps onto Turchin's EMP (elite mobilization potential) — regime incumbents use political power (EMP) to resist niche challenges. PSI elevation = political pressure on incumbent regime actors.
- The **operationalization difficulty** of landscape suggests the `landscape_pressure` sub-class needs explicit boundary criteria (not just "everything else").

---

## Source confirmation

Paper confirmed as: Smith, A., Voß, J.-P., & Grin, J. (2010). Research Policy 39(4): 435–448. DOI: 10.1016/j.respol.2010.01.023. Cited 3,400+ times on Semantic Scholar (one of most-cited MLP critiques).
