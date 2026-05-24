# Pearl on Counterfactual Generation: Principled Limits for LLM Generators

Source date: 2026-05-23. Based on: Pearl (Book of Why, 2018), Pearl-Ford interview 2018, causalai.net/r60.pdf, Pearl interviews at causalens (2023–2024), Zecevic et al. "Causal Parrots" (2023), Quanta Magazine interview 2018.

---

## Three Rungs: Definitions + Which Generator Operates Where

Pearl's ladder of causation stratifies all queries into three formally incompatible levels:

**Rung 1 — Association (Seeing):** Queries of the form P(Y|X). Answers: "Are these correlated?" All classical ML and all LLM native computation operates here. LLMs trained on text produce Rung 1 distributions, even when text describes higher-rung reasoning.

**Rung 2 — Intervention (Doing):** Queries of the form P(Y|do(X)). Answers: "What happens if I force X?" Requires an explicit causal graph (DAG) plus the do-calculus. Cannot be derived from Rung 1 data alone — this is Pearl's "mathematical fact, not opinion."

**Rung 3 — Counterfactual (Imagining):** Queries of the form P(Y_x|X', Y'). Answers: "What would have happened if X had been different?" Requires a fully specified structural causal model (SCM) — functional equations, not just a DAG. The fundamental problem: only one potential outcome is ever observed; the other is permanently latent.

**Generator rung assignments:**
- Heretic-finder: Rung 1. It observes actor behavior and infers orientation — pure association over observed signals.
- Bug→feature inverter: Nominally Rung 2 (proposes a do-operation: "treat dysfunction as feature"), but without an SCM it executes as Rung 1 pattern-matching over historical inversions.
- Machine-space adjacency (density ω): Rung 1. ω is a co-occurrence / proximity measure computed from the associational distribution over machine-space. No intervention is modeled.

---

## LLMs and Causality: Pearl's Position

Pearl's core claim: LLMs are "mathematically barred" from Rung 2 and Rung 3 natively. His precise formulation: "There are certain limitations — mathematical limitations — that cannot be solved by making models bigger." LLMs trained on text produce Rung 1 distributions. Even when training text encodes causal experiments or counterfactuals (RCT papers, thought experiments), the LLM learns the surface statistical pattern of that text, not the underlying SCM that generated the reasoning.

Pearl acknowledges LLMs do "empirically" produce causal-sounding outputs "in a very sloppy way" — but attributes this to what Zecevic et al. (2023) term the "Causal Parrots" mechanism: LLMs reproduce memorized causal claims from human authors who did the actual causal reasoning. They succeed on documented patterns and fail systematically on novel causal structures or when the required inference must be from intervention rather than observation.

Pearl's proposed resolution is hybrid architecture: LLMs as functional approximators for distributional parameters, constrained by a structural causal model that handles the do-calculus and counterfactual identification. This is not LLM autonomy — it is LLM subordination to a formally specified SCM.

Pearl explicitly states that GPT achieving 92% on counterfactual benchmarks (CRASS) does not demonstrate Rung 3 capability — it demonstrates memorization of counterfactual templates. The definitional distinction: task accuracy vs. structural SCM identification.

---

## Do-Calculus Constraints on Machine-Proposal Generation

When a generator proposes a new machine (e.g., bug→feature inverter outputs "dysfunction X is actually mechanism Y in next-era logic"), this is structurally a do-operation: do(reframe(X)). For this to be causally valid under Pearl's do-calculus, three conditions must hold:

1. A causal DAG over machine-space variables must be specified and the intervention node identified.
2. Identification: the causal effect P(outcome|do(reframe)) must be identifiable from the graph — i.e., no unblocked backdoor paths through unobserved confounders.
3. SCM functional equations must support the reframing as a well-formed intervention, not merely a label relabeling.

Without condition 1 (no causal DAG of machine-space), the bug→feature proposal is not a do-operation — it is a Rung 1 analogy drawn from pattern-matching over historical reframings. The generator can produce the candidate but cannot certify its causal validity. Pearl would say: the proposal is a hypothesis, not a causal claim.

---

## Failure Modes Per Generator from Pearl's Perspective

**Heretic-finder failure mode:** The generator identifies an actor as "oriented toward next-era logic" based on behavioral signals. Pearl's critique: this is pure Rung 1 correlation. An actor's behavior could be associated with next-era patterns for confounded reasons (mimicry, geographic proximity to already-transitioned actors, survivorship bias in the observable record). Without an SCM specifying the causal pathway from actor orientation → behavioral signal, the heretic label is a correlational artifact. Pearl-principled failure: false positives from confounded associations. A signal that "looks like" next-era orientation may be caused by a third variable (e.g., resource scarcity) that independently produces both the behavior and the next-era adjacency. The generator has no way to distinguish these without a do-intervention or a backdoor-adjusted estimate.

**Bug→feature inverter failure mode:** The inversion proposes: dysfunction D, when reframed as feature F, enables machine M'. Pearl's critique: this conflates a Rung 3 counterfactual ("would M' have emerged if D had been treated as F?") with a Rung 1 pattern ("other cases where dysfunction→feature reframing co-occurred with machine emergence"). The fundamental problem of causal inference bites hard here: we observe only one history. We cannot observe the counterfactual history where the inversion did not happen. Without an SCM, the proposed causal pathway from inversion to machine emergence is unidentifiable. Pearl-principled failure: the generator produces historically plausible inversions that lack causal necessity — they are narrative coherent but causally indeterminate.

**Adjacency (density ω) failure mode:** ω is a Rung 1 measure — it captures co-occurrence density or proximity in machine-space. Pearl's critique: a high-ω neighborhood is associationally proximate but not causally reachable. Adjacency does not imply that a do-operation (force the system into the adjacent machine) would succeed or produce the expected outcome. Pearl-principled failure: the generator proposes transitions to "adjacent" machines that are associationally proximate but causally blocked by structural constraints invisible in the Rung 1 measure. A machine may be ω-close but causally unreachable because the transition requires an intervention whose backdoor paths are unblocked by unobserved confounders.

---

## What Pearl Would Require to Make Generators Principled

Pearl's minimum requirements for causal validity:

1. **An explicit causal DAG** over the relevant machine-space variables (machines, actors, couplings, transition triggers).
2. **Identification analysis** for each generator's implicit causal query — verify the query is identifiable from available data given the DAG.
3. **SCM functional equations** for counterfactual queries (heretic-finder needs potential outcomes; bug→feature inverter needs twin-network reasoning).
4. **Domain knowledge as DAG priors**, not as free generation: encode historical transitions as structural constraints, not as training examples for pattern extrapolation.

Pearl explicitly endorses using expert domain knowledge to specify the causal graph — this is the legitimate path. What he prohibits is treating domain knowledge embedded in LLM weights as a substitute for a formally specified causal structure.
