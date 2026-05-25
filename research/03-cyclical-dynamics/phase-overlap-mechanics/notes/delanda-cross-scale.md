# Notes: DeLanda Cross-Scale Assemblage Dynamics

Sub-subagent research note, 2026-05-25. Sources: secondary literature on DeLanda's
*A Thousand Years of Nonlinear History* (1997), *A New Philosophy of Society* (2006),
*Assemblage Theory* (2016), *Intensive Science and Virtual Philosophy* (2002).
This note focuses on the four mechanisms the parent agent marked as missing.

---

## 1. Cross-Scale Byproduct → Substrate

The core mechanism lives in *A New Philosophy of Society* ch. 1 and is elaborated
throughout *Assemblage Theory* ch. 1–3. DeLanda grounds it in what he calls
**relations of exteriority**: a component of one assemblage retains its properties
independently of any particular whole it belongs to. This means a component can be
detached from one assemblage and "plugged into a different assemblage in which its
interactions are different." The component carries its intrinsic properties (what it
is) but exercises different *capacities* (what it can do) in each new context.

The cross-scale transfer works because assemblages are nested: "individuals may be
regarded as assemblages of sub-personal components... social groups are assemblages
of individuals... governments are assemblages of multiple forms of organisation;
towns and cities are assemblages of individuals, social networks, organisations"
(*New Phil. of Society*, 4–5). Each level is constituted through genuine emergence—
the whole is not an aggregation of part-properties—but once constituted it functions
as a *component* of the next level up.

**The byproduct-to-substrate move is therefore structural in DeLanda's ontology:**
when an assemblage produces emergent properties at scale N, those properties are
already in a form that can serve as material or expressive components for an
assemblage at scale N+1 (or N−1). There is no special mechanism named "byproduct
transfer" in DeLanda's vocabulary; it is the general consequence of
*relations of exteriority + nesting + downward causality*. The produced entity at
scale N is real and self-subsistent; once it exists, it becomes available substrate
for higher-scale assemblages.

**From *Philosophy and Simulation* (the recursive-emergence reading):** a sub-subagent
review of DeLanda's 2011 text confirms that DeLanda constructs the book with an
explicit "recursive structure" — each chapter "describes emergent entities or processes
that are taken for granted as 'fuel' for the higher-scale emergences in the succeeding
chapter." Concretely: temperature gradients aggregate molecules → substrate for
self-replicating macromolecules → substrate for neural populations → substrate for
mammalian neural networks. The word "fuel" is load-bearing here: decoded or de-coupled
outputs at one scale are *combustible inputs* at the next.

**Mapping to Prime Radiant T/C state variables:**

| Scale jump | Donor assemblage (approximate T/C) | What transfers | Recipient assemblage (approximate T/C) |
|---|---|---|---|
| MM-Dusk → DM-Day substrate | (~0.80, ~0.45) — territory without code | Excess information load, deindustrialized labor pools, abandoned infrastructure | (~0.30, ~0.28) classic assemblage |
| MM-Dusk → LM-Dawn substrate | (~0.80, ~0.45) | Byproduct sites (brownfields, spectrum, MM regulatory shadow zones) | (~0.45, ~0.15) decoded + mid-T |
| DM-Day → LM-Dawn substrate | (~0.30, ~0.28) | Platform primitives, API surfaces, attention-flow infrastructure | (~0.45, ~0.15) |

The `byproduct_becomes_substrate` inversion (mechanism (b) in Wave 6 bug→feature
inverter) maps precisely onto DeLanda's "fuel" transfer. The MM `excess_complexity_index`
and `mm_byproduct_load = critical` are the intensive preconditions that make transfer
possible; the LM assemblage's mid-T (~0.45) reflects its reterritorialization of the
received substrate into a new, lower-C territory.

---

## 2. Reterritorialization with New Coding: decode(-ΔC) → reterritorialize(ΔT, ΔC)

DeLanda treats reterritorialization as the constructive counterpart of
deterritorialization. The sequence is:

1. **Decode(-ΔC):** coding collapses. Relations that were fixed by a grammar,
   algorithm, or genetic/institutional program become substantially indeterminate.
   In the T/C frame this is a leftward move along the C axis. At high C (MM Day
   ~0.85), coding rigidity eventually hits a threshold: "When MM coding > 0.75,
   strata peak → decode(-ΔC)" (Wave 2 DeLanda findings). This is mechanism (e)
   `coding_overload_becomes_decode`.

2. **Deterritorialization(-ΔT) optionally accompanies:** decoded relations often
   also lose spatial/institutional anchoring, producing a deterritorialized flow.
   In *A Thousand Years*, DeLanda describes how the medieval church's high-C,
   high-T Latin stratum deterritorialized into vernacular meshworks—French, Italian,
   Spanish—which were decoded from Rome's liturgical code before being
   reterritorialized by regional hierarchies.

3. **Reterritorialize(ΔT, ΔC):** the decoded byproduct is taken up by a new
   assemblage. New components enter and new articulations are forged. The new
   assemblage generates its own T and C values. Critically, C in the new assemblage
   is *not* a restoration of the prior high-C stratum. In DeLanda's framework,
   reterritorialization does not necessarily mean re-coding; a new assemblage can
   be high-T but low-C (which is exactly the LM Dawn position: ~0.45, ~0.15).

**The LM Dawn signature (~0.45, ~0.15) is precisely this:** mid-T represents
positive reterritorialization (new identity, new boundary, new attractor basin)
without re-coding (low C = decoded from external MM/DM rubrics, captured
less by inherited algorithmic/institutional grammars). This is what
`capture_resistance_index` tracks: it measures the *refusal* of re-coding by
the re-territorializating LM assemblage.

**DeLanda's two-step summary** (reconstructed from secondary literature):
- Step 1: Strata over-code → saturation → line of flight escapes the coding attractor
- Step 2: Escaped line = free-floating decoded byproduct (temporarily deterritorialized)
- Step 3: Free byproduct is captured by a new assemblage's territorial process →
  reterritorialization without equivalent re-coding → new assemblage is born at
  lower C but potentially higher T than the deterritorialized intermediate

This three-step sequence is the formal template for the Prime Radiant `substrate_jump`
pathway, which is defined as a "corporeal→incorporeal primary substrate shift;
typically cross-era."

---

## 3. Meshwork/Hierarchy Dynamics: High-C Hierarchy Decodes into Low-C Meshwork

DeLanda's most concrete treatment of this question comes from *A Thousand Years of
Nonlinear History*, where he develops the **meshwork/hierarchy** distinction as the
non-hierarchical counterpart to the T/C axes.

**Definition:**
- **Hierarchy**: components have been sorted into *homogenous groups*, then articulated.
  Parts are defined by interiority—exclusively in relation to one another. DeLanda
  associates hierarchy with high-C ("coded by grammar, algorithm, institutional program")
  and high-T (fixed jurisdictions, territorial monopolies).
- **Meshwork**: articulates *heterogeneous* components without homogenizing them.
  Parts retain individual properties across their connections. DeLanda associates
  meshwork with low-C (indeterminate, participant-driven) and lower-T (relational
  rather than territorial).

**The core dynamic** (from *A Thousand Years* and secondary sources):
> "Meshworks and hierarchies not only coexist and intermingle, they constantly give
> rise to one another."

The directional mechanism:
- **Hierarchy → Meshwork (decoding path):** A high-C hierarchy over-extends its
  coding capacity. The code can no longer maintain homogeneity across its components.
  Formerly subordinate elements begin operating heterogeneously, reconnecting laterally
  rather than vertically. The hierarchy's decoded byproducts — freed-up labor,
  surplus infrastructure, deregulated knowledge — recombine as a low-C meshwork.
  DeLanda's example: medieval church Latin (hierarchy) → vernacular language communities
  (meshwork) → then captured again by regional church and state hierarchies (new
  hierarchy reterritorializing the meshwork outputs).

- **Meshwork → Hierarchy (re-coding path):** Meshworks generate innovations (low-C,
  high heterogeneity). Once an innovation is identified as useful, a hierarchical
  assemblage moves to standardize it, apply it to specific goals, and reproduce it
  at scale. Modern internet jargon (meshwork) → absorbed into corporate communications
  norms (hierarchy). Open-source libraries (meshwork) → cloud platform dependencies
  (hierarchy). This is the **standardize-and-replicate** direction.

**In Prime Radiant terms:**
- MM-Day (~0.80, ~0.85) = maximum hierarchy: high-T territorial monopoly + high-C
  algorithmic governance
- MM-Dusk (~0.80, ~0.45) = territorial hierarchy that has lost its coding grip:
  high-T jurisdictional skeleton survives, but C has decayed → "energetic zombie:
  territory without code"
- DM-Day (~0.30, ~0.28) = meshwork: low-T (deterritorialized global flows) + low-C
  (platform protocols are decoded, indeterminate, participant-negotiated)
- LM-Dawn (~0.45, ~0.15) = re-territorializing meshwork: mid-T (new boundary
  formation, capture resistance) + very low-C (refuses to accept MM or DM coding
  grammars as constitutive)

The **MM-Dusk → LM-Dawn substrate path** is therefore the **Hierarchy → Meshwork
transition run at civilizational scale.** MM's coding collapse (C: 0.85→0.45→[lower])
is the line of flight that releases byproducts; LM Dawn is the meshwork that receives
and reterritorializes them. The DM-Day meshwork (~0.30, ~0.28) is an *intermediate*:
it operates as a fully decoded meshwork that shelters LM heretics while itself
remaining mid-phase.

---

## 4. Scale-Jumping: How Assemblage Properties at One Scale Create Preconditions at Another

DeLanda's flatontology explicitly rejects nested essentialism—society is not
individuals-scaled-up, cities are not neighborhoods-scaled-up. Instead, each scale
is a **genuine individual** with its own emergent properties, and the relationship
between scales is governed by two mechanisms:

### 4a. Bottom-Up Emergence with Downward Causality

Emergent properties arise from interactions between parts but are not reducible to
those parts. Once a higher-scale assemblage is constituted, it **immediately begins
acting as a source of limitations and opportunities for its components** — downward
causality. Scale-jumping works in both directions:

- **Upward (substrate provision):** A city's network topology, its surplus infrastructure,
  its decommissioned industrial zones become preconditions for regional assemblages that
  could not have formed without them. The specific *kind* of substrate determines which
  new assemblages are *possible* (not which are *necessary*—DeLanda is realist, not
  determinist).

- **Downward (constraint provisioning):** A nation-state's legal code, territorial
  definition, and enforcement infrastructure constrains which sub-assemblages can
  operate within it. This is the "landscape pressure" that the Geels MLP synthesis
  (notes/geels-multi-regime.md) captures as the macro level creating windows of
  opportunity for lower-scale niches.

### 4b. Temporal Scale-Jumping: Relaxation Time Differentials

From *Intensive Science and Virtual Philosophy* (confirmed via secondary source review):
different assemblages have different *relaxation times*—the rate at which they respond
to perturbation. An assemblage at slow relaxation time (MM-Dusk: large bureaucratic
institutions, interstate highway system, university credentialing apparatus) "perceives"
fast-timescale fluctuations as irrelevant noise. An assemblage with fast relaxation time
(LM-Dawn: fluid network protocols, open-source forks, mutual-aid response networks)
can couple to high-frequency signals that the slow assembly filters out.

This temporal differential is a scale-jump precondition: LM-Dawn assemblages form
*in the gaps* of MM-Dusk's low temporal resolution. They can reterritorialize outputs
that the MM assemblage cannot process fast enough to recapture.

### 4c. Capacities vs. Properties Across Scales

DeLanda's distinction between *properties* (what an entity is, invariant across
contexts) and *capacities* (what it can do, which depends on who it encounters) is
essential for understanding scale-jumping:

- A decoded MM labor pool retains its *properties* (skill sets, geographic distribution,
  habit formations)
- Its *capacities* change when it encounters a DM-Day gig platform rather than an
  MM-Day factory: the same workforce now exercises platform-mediated elasticity rather
  than union-mediated wage bargaining.

This capacity-switch-under-new-encounter is DeLanda's mechanism for why the *same*
byproduct can become substrate for *different* assemblages depending on which assemblage
first captures it. Geels MLP (from notes/geels-multi-regime.md) maps this as the
"selection environment" of the niche.

**Critical implication for mechanism (4) Byproduct-Site Colonization (plan.md):**
The MM-Dusk brownfield or decommissioned data center retains its material properties.
Its *capacity* as substrate for LM-Dawn machines (negative cost basis, existing
infrastructure, regulatory shadow) only actualizes when LM-Dawn actors encounter it
and possess the organizational form to reterritorialize it. The encounter — not the
property — is what triggers the scale jump.

---

## 5. Consolidated Mapping to Prime Radiant Mechanisms

| Prime Radiant mechanism | DeLanda concept | T/C transition | Scale-jump type |
|---|---|---|---|
| `byproduct_becomes_substrate` (Wave 6 (b)) | Relations of exteriority + nesting; "fuel for higher-scale emergence" | Donor: high-T/low-C → released byproduct → Recipient: mid-T/very-low-C | N→N+1 via component detachment |
| `coding_overload_becomes_decode` (Wave 6 (e)) | Hierarchy → meshwork transition; code saturation → line of flight | C: 0.85→0.45→[0.15] at MM → LM path | Hierarchy dissolves; meshwork absorbs |
| `substrate_jump` (TransitionPathway) | Relations of exteriority: component detaches from one assemblage, plugs into another | Cross-era; corporeal→incorporeal shift | N→N (different assemblage, same scale) or N→N+1 |
| `Byproduct-Site Colonization` (plan.md mech 4) | Capacities vs. properties: same material, different capacity under new encounter | MM: (~0.80, ~0.45) → LM Dawn: (~0.45, ~0.15) | Temporal gap exploitation (relaxation time differential) |
| `Zombie-Plasticity Drain` (plan.md mech 1) | Downward causality: higher-scale (MM) limits opportunities for lower-scale (DM) components | MM T remains high → suppresses DM deterritorialization | Downward causality from landscape to regime (Geels) |

---

## 6. One-Paragraph Summary of the Decode → Reterritorialize Loop

In DeLanda's framework, the pathway from MM-Dusk byproducts to LM-Dawn substrate
runs as follows: MM institutions at high-C (coded by administrative grammars, legal
programs, credentialing algorithms) hit a saturation threshold where internal repair
is impossible — `mm_byproduct_load = critical`. This triggers a line of flight:
relations that were coded become decoded, releasing heterogeneous components (labor,
infrastructure, information, institutional authority) from their homogenized groupings.
These decoded elements retain their intrinsic *properties* but lose the capacity to
function as MM components. They become available substrate — in DeLanda's language,
"fuel" — for assemblages at any adjacent scale. LM-Dawn assemblages, operating at
fast relaxation time and low-C (refusing re-coding by MM/DM grammars), encounter
this material, form new territorial attractors (mid-T: ~0.45), and thereby
reterritorialize without re-coding: they constitute a new assemblage with
`capture_resistance_index` rising. The result is the T/C signature (~0.45, ~0.15)
confirmed by Wave 2 DeLanda findings.

---

## Sources consulted (URLs)

- https://undsoc.org/2016/10/12/a-new-exposition-of-assemblage-theory/
- https://undsoc.org/2016/11/13/delanda-on-concepts-knobs-and-phase-transitions/
- https://undsoc.org/2016/11/30/delanda-on-historical-ontology/
- https://en.wikipedia.org/wiki/Assemblage_(philosophy)
- https://en.wikipedia.org/wiki/A_New_Philosophy_of_Society
- https://klintron.com/2017/a-thousand-years-of-nonlinear-history/
- https://medium.com/@james_footium/book-review-a-thousand-years-of-nonlinear-history
- https://electronicbookreview.com/publications/materialism-at-the-millennium/
- https://electronicbookreview.com/essay/manuel-delandas-art-of-assembly/
- https://enemyindustry.wordpress.com/2016/11/20/6729/ (Philosophy and Simulation review)
- https://mediaecologiesresonate.wordpress.com/2008/11/24/on-delandas-intensive-science-and-virtual-philosophy/
- https://dtolsonpoesisdotcom1.wordpress.com/2015/03/26/assemblage-theory-manual-delandas-realist-ontology/
- https://www.academia.edu/20857024/Realism_materialism_and_the_assemblage_Thinking_psychologically_with_Manuel_DeLanda
