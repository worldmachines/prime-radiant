# Notes — Snowden & Boone, Cynefin Framework (HBR 2007)

**Source**: "A Leader's Framework for Decision Making," David J. Snowden & Mary E. Boone, *Harvard Business Review*, November 2007. Won Academy of Management Outstanding Practitioner-Oriented Publication in OB (2008).

---

## Five Domains

| Domain | Causality type | Knowledge state | Action mode | Practice type | Canonical examples | How to exit |
|---|---|---|---|---|---|---|
| **Clear** (Simple/Obvious) | Transparent; self-evident | Known knowns | Sense → Categorize → Respond | Best practice | Loan-payment processing, invoice handling, employee onboarding checklists, standard service requests | Cliff-edge collapse into Chaotic (complacency); or deliberate questioning of rules pushes back toward Complicated |
| **Complicated** | Discoverable through analysis; not self-evident | Known unknowns | Sense → Analyze → Respond | Good practice | Chess analysis, surgical procedures, IT architecture decisions, Lean process optimization, established market analysis | Forward: accumulated understanding → Complex; backward: knowledge loss → Complex; catastrophic: expert tunnel vision → Chaotic |
| **Complex** | Emergent; apparent only in retrospect | Unknown unknowns | Probe → Sense → Respond | Emergent practice | Markets, ecosystems, corporate cultures, insurance underwriting, new business model introduction, organizational culture change | Forward: patterns stabilize → Complicated; backward: destabilization → Chaotic; upward: constraints tighten → Clear |
| **Chaotic** | Absent; no discernible pattern | Unknowable | Act → Sense → Respond | Novel practice | 9/11 immediate response, cyberattacks, sudden market collapse, service outages with unknown causes | Stabilization actions create order → Complex; sustained disorder → remains Chaotic |
| **Disorder** (Confusion) | Indeterminate — unclear which domain applies | Unknown domain state | Decompose into constituent parts, assign each to an appropriate domain | Variable | Any situation where multiple competing frameworks seem equally valid; people default to habitual action based on personal bias | Resolved by decomposition — never exits whole; sub-problems exit individually |

**Ordered vs. Unordered divide**: Clear and Complicated sit on the "ordered" right side — cause and effect knowable or discoverable. Complex and Chaotic sit on the "unordered" left side — cause and effect deducible only in hindsight (Complex) or not at all (Chaotic). This divide is the load-bearing axis of the framework.

---

## Key Distinctions: Complicated vs. Complex

This is the most critical distinction for Prime Radiant, because most institutional actors misclassify Complex situations as Complicated and attempt expert analysis where only experimentation works.

**Complicated**: "Can an expert, given sufficient information, tell you the right answer?" — Yes. There are multiple valid approaches, but expertise converges on good answers. Cause and effect exist and can be modeled. The system is *analytic-tractable*.

**Complex**: "Can any expert predict outcomes in advance?" — No, because the interactions haven't occurred yet and the system is non-linear. Cause and effect are only recognized retrospectively. The system is *pattern-tractable* only after the fact.

Key epistemic markers:
- Complicated: **known unknowns** — you know what you don't know; an expert can fill the gap
- Complex: **unknown unknowns** — you don't know what you don't know; experimentation must reveal what questions to ask
- Complicated: analysis and modeling are the primary tools
- Complex: safe-to-fail probes, parallel experiments, amplifying what works, dampening what doesn't

From the Consortium for Service Innovation summary of the HBR article: "Cause and effect can only be perceived in retrospect" (Complex) versus "Sense–Analyze–Respond with the appropriate good practice" (Complicated).

**Prime Radiant implication**: Machine Cards inhabiting Complex domains require probe-sense-respond logic — the simulator cannot predict outcomes, only run experiments and track emergent patterns. Machine Cards in Complicated domains can be modeled analytically with expert subgraph traversal.

---

## Decision-Making Implications Per Domain

**Clear domain**: Delegate to procedure. Apply best practice. Do not over-think. The danger is treating a Clear situation as Complicated (over-analysis) or failing to notice the situation has shifted. Leaders should focus on execution and monitoring for warning signs of complacency.

**Complicated domain**: Bring in experts. Run analysis. Evaluate multiple options before acting. Resist the temptation to oversimplify (treat as Clear) or over-experiment (treat as Complex). The simulator equivalent: retrieve the relevant Machine Cards, traverse the causal subgraph, present good-practice options ranked by confidence.

**Complex domain**: Create conditions for emergence rather than imposing solutions. Run multiple small safe-to-fail experiments simultaneously. Watch for patterns. Amplify what works, dampen what doesn't. Avoid best-practice templates — "what worked yesterday may not work tomorrow." The simulator equivalent: probe with hypotheses, observe emergent couplings across the card graph, report on pattern consolidation rather than single answers.

**Chaotic domain**: Act first to establish any order. Do not wait for analysis. Once minimal stability is achieved, sense the new situation and respond to consolidate. Chaotic contexts are also opportunities — novel practices sometimes emerge only from chaos. The simulator equivalent: flag crisis-mode; output immediate-action recommendations; shift to Complex mode once turbulence stabilizes.

**Disorder domain**: Do not act as a unit. Decompose the situation. Assign each sub-problem to the appropriate domain and apply the correct action mode per sub-problem. The danger is that people in the disorder domain default to their habitual domain preference regardless of fit.

---

## Cliff Edge Phenomenon

The boundary between **Clear and Chaotic** is not a gradient — it is a cliff. This is the framework's most operationally dangerous structural feature.

Mechanism: Success in the Clear domain breeds complacency. Repeated best-practice success creates the assumption that the system is permanently stable. Monitoring lapses. Boundary conditions degrade. When a threshold is breached — often by a small perturbation — the system does not slide into Complicated. It falls catastrophically into Chaotic.

Snowden's characterization: "past success means you are invulnerable to future failure" is the cognitive precondition for the cliff edge. The framework diagrams this as a literal fold — a topological discontinuity — between Clear and Chaotic, whereas all other domain transitions are permeable boundaries.

Contrast with the Complicated–Complex boundary: that transition is gradual and reversible. Experts can step back from analysis into experimentation as needed. The Clear–Chaotic transition is neither gradual nor easily reversible — recovery requires traversing Chaotic → Complex → Complicated → Clear, a full circuit at significant cost.

**Secondary cliff edges** identified by practitioners:
- Complicated → Chaotic: Expert tunnel vision (treating an analytic solution as the only possible answer) can cause catastrophic failure when the model is wrong in a non-linear system.
- Complex → Chaotic: Removing all constraints simultaneously in an experiment causes collapse rather than emergence.

**Prime Radiant implication**: The cliff edge is a first-class simulation event. A Machine Card that has been in Clear status for multiple time steps should accumulate a fragility counter. If the fragility threshold is breached by a stress signal, the transition logic must route directly to Chaotic, not through Complicated or Complex.

---

## Diagnosing Which Domain You Are In

Snowden's diagnostic questions (synthesized from HBR and secondary sources):

1. **Is the situation stable and familiar?** Do established procedures apply reliably? → Clear
2. **Does the situation require expert analysis, but outcomes are knowable in advance?** → Complicated
3. **Are you surprised by outcomes despite good intentions and expert input?** → Complex
4. **Has the situation destabilized to the point where no pattern is visible at all?** → Chaotic
5. **Are multiple frameworks competing for how to categorize the situation?** → Disorder — decompose first

The disorder trap: people in the disorder domain tend to interpret it through the lens of their preferred domain and act accordingly. A manager who lives in Complicated will reach for expert analysis; a crisis responder will reach for act-first. Neither may be appropriate for the actual sub-problems at hand.

---

## Cynefin vs. Stacey Matrix

| Dimension | Cynefin | Stacey Matrix |
|---|---|---|
| Primary axes | None (not a matrix — an emergent sensemaking space) | Two axes: certainty (low→high) and stakeholder agreement (low→high) |
| What it classifies | The nature of the problem/environment | The decision-making context based on knowledge and agreement |
| How complexity is treated | As a distinct ontological domain with emergent causality | As a region of low certainty + low agreement, mapped to Agile approaches |
| Application focus | General decision-making and leadership response | Project management methodology selection (Waterfall vs. Agile vs. etc.) |
| Cliff edge concept | Explicit — topological fold between Clear and Chaotic | Absent — all transitions treated as gradients |
| Dynamic domain shifts | Central — the framework is explicitly about movement between domains | Peripheral — primarily used as a static classification tool |
| Disorder/confusion | Explicit fifth domain (the center) | Not represented |

Key structural difference: Cynefin explicitly rejects the 2×2 matrix form. It has no dimensional axes — the spatial arrangement encodes qualitative relationships between domains, not quantitative positions on measurable scales. The Stacey Matrix is dimensional (certainty × agreement), making it additive and static. Cynefin is topological and dynamic: situations move between domains, and the shape of the space matters (the cliff edge is a topological fold, not a gradient boundary).

In practice, the Stacey Matrix is useful for scoping project methodology at the start; Cynefin is useful for real-time sensemaking as conditions shift. They are complementary rather than competing for most use cases.

---

## Sources Accessed

- [Wikipedia — Cynefin Framework](https://en.wikipedia.org/wiki/Cynefin_framework) — primary structural reference; five domains, ordered/unordered divide, cliff edge topology
- [Snowden & Boone HBR 2007 (via ResearchGate link)](https://www.researchgate.net/publication/5689229_A_Leader's_Framework_for_Decision_Making) — primary source
- [Mary Boone Associates — article page](https://maryboone.com/a-leaders-framework-for-decision-making/) — authorship context, communication strategies for Complex domain
- [Consortium for Service Innovation — Cynefin summary](https://library.serviceinnovation.org/Intelligent_Swarming/Practices_Guide/80_Intelligent_Swarming_and_Other_Models/20_Cynefin) — domain action modes verbatim
- [SI Labs — Cynefin Framework guide](https://www.si-labs.com/en/articles/cynefin-framework/) — Complex vs. Complicated distinction quote, cliff edge detail
- [ThinkingLabs — Cynefin notes (Snowden)](https://thinkinglabs.io/notes/2023/12/29/cynefin-framework-dave-snowden.html) — Simple/Chaotic cliff characterization, practice types
- [ModelThinkers — Cynefin](https://modelthinkers.com/mental-model/cynefin-framework) — disorder domain, diagnostic questions
- [Learnovative — Stacey Matrix vs Cynefin](https://www.learnovative.com/stacey-matrix-vs-cynefin-framework/) — comparative analysis
- [Untools — Cynefin](https://untools.co/cynefin-framework/) — action modes
- [Whatfix — Cynefin framework](https://whatfix.com/blog/cynefin-framework/) — domain diagnosis questions
