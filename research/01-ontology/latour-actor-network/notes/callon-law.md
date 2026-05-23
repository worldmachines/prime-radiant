# Notes — Callon (1986) + Law (1992): Translation and Actor-Networks

Sources:
- Callon, Michel. "Some Elements of a Sociology of Translation: Domestication of the Scallops and the Fishermen of St. Brieuc Bay." In *Power, Action and Belief* (Routledge, 1986). Web-fetched via search summaries; ResearchGate, Wikipedia "Translation (sociology)," dl1.cuni.cz PDF.
- Law, John. "Notes on the Theory of the Actor-Network: Ordering, Strategy and Heterogeneity." *Systemic Practice and Action Research* 5:4 (1992). Via web search summaries and ScienceDirect overview.

---

## Callon 1986 — "Sociology of Translation" (St. Brieuc Bay Scallops)

### The Case
Three marine biologists study declining scallop populations in St. Brieuc Bay, France. They attempt to enroll fishermen and the scallops themselves as actants in a conservation program. The paper traces *how* they build the network — making themselves the obligatory passage point between three actant populations (scallops, fishermen, scientific community) that would otherwise have no reason to coordinate.

### Four Moments of Translation — Canonical Statement

| Moment | What happens | Who is enrolled | Key device |
|--------|-------------|-----------------|------------|
| **Problematization** | Focal actant defines a problem such that all others *must* pass through it to achieve their goals. Establishes the Obligatory Passage Point (OPP). | Problem-definition step; provisional identity assignment to all participants. | Research question; problem framing document |
| **Interessement** | Focal actant *locks* other actors into assigned roles, interrupting competing associations. Builds devices that hold actors in position against rival translations. | Fishermen (with their fishing interests); scallops (with their population survival); scientists (with their publication interests). | Agreements, instruments, spatial arrangement (the "anchors") |
| **Enrolment** | Interessement succeeds: actors accept assigned roles. Performed via multilateral negotiation, trials of strength, tricks. Identity is now bound up with the network. | Enrolled actors play their scripted roles. | Signed agreements; experimental apparatus that makes scallops "speak" |
| **Mobilization** | Enrolled actors' representatives made portable and reliable. A spokesperson claims to speak for the whole population. Can be betrayed if constituents defect (fishermen harvest at wrong time; scallops don't attach as predicted). | Scallop representatives (samples), fishermen delegates, publication representing the scientific community. | Published paper; samples; delegation chains |

### Obligatory Passage Point (OPP)
The most critical structural concept. The OPP is established in problematization: "if you want to achieve X, you must pass through *me*." It makes the focal actant structurally indispensable.

Latour extends this: an OPP is not held by persuasion alone but by redesigning the network topology — making alternative routes costly or impossible. Maintaining an OPP requires continuous re-enrollment of passing actors.

For the simulator: OPP = a **chokepoint machine** with high betweenness centrality. Observable as: `gravitational_type = bright` + many satellite dependencies + low `plasticity` (rigid because it enforces a single path). High `black_box_depth` (internals hidden, only the gateway function is visible).

### Betrayal and Counter-Translation
Translation is fragile. Callon shows that the scallops "betray" the network by not anchoring as predicted; fishermen betray by harvesting anyway. Any enrolled actor can defect, unraveling earlier moments. This means:
- Network stability is an *achievement* requiring continuous maintenance
- Crisis (black box opening) = a moment when the enrollment has broken down
- ANT's methodology: study networks *in formation* and *under stress*, not in settled state

---

## Law 1992 — "Notes on the Theory of the Actor-Network"

### Key Contributions Beyond Callon

1. **Ordering, not just network**: Law shifts emphasis from "network" (spatial metaphor) to "ordering" (ongoing process). Networks are not static topologies but continuous achievement of ordering against entropy. Heterogeneity is always threatening to return.

2. **Strategy as structured distribution of agency**: Power is not a possession but a *result* — the emergent property of successfully heterogeneous ordering. An actor that holds an OPP has power *because* it has enrolled others, not vice versa.

3. **Heterogeneity as the default**: Networks must be *actively* heterogeneous — maintaining human *and* non-human components against simplification. The tendency to purify (separate humans from objects, separate technology from society) is what ANT is methodologically designed to resist.

4. **Durability depends on materiality**: Networks that include physical objects (machines, pipes, roads, documents) are more durable than purely social networks. Material actants resist re-enrollment more effectively than human actors. This is why inscriptions (texts, blueprints, forms) are so important to network stability — they "act at a distance."

5. **Simplification necessary but treacherous**: Any network that becomes an OPP must simplify itself — present as one rather than many. Black-boxing is simplification. The more black-boxed, the more powerful but also the more fragile: one internal failure can cascade.

### For the Simulator

Law's emphasis on durability + materiality maps directly onto Bryant's schema:
- Material machines (`machine_type = corporeal`) have higher persistence coefficients than semiotic ones
- `plasticity = rigid` ≈ Law's "durable because material" — hard to re-enroll or reroute
- Breakdowns that "open the black box" = regime transitions in Wave 0's crisis typology

---

## Combined Insight: Translation ≠ Add_Path

Bryant's `add_path` is a static structural operation: two machines get a coupling. Callon's translation is a *process* — it has four sequential moments and can fail or be betrayed at any stage. The difference matters for the simulator:

- `add_path` describes the *result* of successful translation
- `translation_event` would describe the *process*, including its stage, its current moment, and its vulnerability to betrayal

A translation that completes its four moments successfully terminates in a stable black-boxed path (= `add_path` result). A translation that fails at interessement or enrolment terminates in no structural change (or in a rival translation winning). This *process* dimension is what Bryant does not capture.

---

## Source Quality
Callon 1986: Canonical ANT paper. Web-accessed via ResearchGate diagram, Wikipedia "Translation (sociology)," Scribd document listing, and dl1.cuni.cz PDF index. Four moments well-attested across multiple independent sources.
Law 1992: Secondary sources only. Principles well-attested in ANT secondary literature.
