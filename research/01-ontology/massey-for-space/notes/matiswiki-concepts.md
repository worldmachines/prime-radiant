# Matiswiki Concept Notes — Massey

**Source**: `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/` and `/entities/`
**Read by**: primary agent (short files, direct read)
**Date**: 2026-05-23

---

## Doreen Massey — Entity Overview

British human geographer (1944–2016), Open University. Major works: *For Space* (2005), *Space, Place and Gender* (1994), *World City* (2007).

Argues against two dominant conceptions of space:
1. **Space as container** — Euclidean/Newtonian pre-given empty vessel
2. **Space as fixed and static** — settled relations, not produced and contested

Bryant explicitly draws on Massey in *Onto-Cartography* Ch. 6, citing *For Space* as a near-ally, while noting she associates space too closely with narrative/expression rather than machinic-material processes. This is a productive disagreement — not a contradiction.

Bryant's page note: "Bryant explicitly draws on Massey in Ch. 6 of Onto-Cartography, citing For Space as a near-ally while noting she associates space too closely with narrative and expression rather than machinic-material processes." (matiswiki/doreen-massey.md)

---

## The Three Propositions (For Space, 2005: 9–11)

All three form a **package** — each entails the others.

### Proposition 1: Space as Product of Interrelations

> "space as the product of interrelations; as constituted through interactions, from the immensity of the global to the intimately tiny" (Massey 2005: 9)

Space does not pre-exist entities. Entities, relations, and spatiality are **co-constitutive**. None is foundational; all emerge together.

Political corollary: anti-essentialist politics (Mouffe 1993, 1995).

**Simulator implication**: A Place node's spatial identity is constituted by its `flows_in` and `flows_out`, not by its coordinates. Lat/lon is where, but the Place *is* its relational configuration.

### Proposition 2: Space as Coexisting Heterogeneity (Sphere of Multiplicity)

> "space as the sphere of the possibility of the existence of multiplicity in the sense of contemporaneous plurality; as the sphere in which distinct trajectories coexist" (Massey 2005: 9)

Space is what makes it possible for distinct trajectories to coexist without collapsing into a single narrative. Multiplicity and space are mutually constitutive: no space → no multiplicity; no multiplicity → no space.

**The minimum claim**: "All I mean at this point is the contemporaneous existence of a plurality of trajectories; a simultaneity of stories-so-far... It is simply the principle of coexisting heterogeneity." (Massey 2005: 12)

**Political corollary**: the neoliberal reduction of space to time (rendering Mozambique as simply "behind" the West) is a spatial move that abolishes the contemporaneity of others.

**Simulator implication**: Each Place has its own temporal trajectory at each tick. Venice 1500 and Tikal 1500 are *contemporaneous* but not on the same story-arc. The simulator output must reflect this simultaneity, not flatten it into a single queue.

### Proposition 3: Space Always Under Construction

> "space as always under construction. Precisely because space on this reading is a product of relations-between, relations which are necessarily embedded material practices which have to be carried out, it is always in the process of being made. It is never finished; never closed." (Massey 2005: 9)

The formula: **"a simultaneity of stories-so-far"** (Massey 2005: 9).

Space is never a completed totality: "This is a space of loose ends and missing links." (Massey 2005: 11–12)

"In this open interactional space there are always connections yet to be made, juxtapositions yet to flower into interaction (or not, for not all potential connections have to be established), relations which may or may not be accomplished." (Massey 2005: 11)

**Simulator implication**: Each step of the simulator produces incomplete, ongoing stories — not resolved states. The output at each tick must carry "so-far" markers, not closure.

---

## Simultaneity of Stories-So-Far

"Perhaps we could imagine space as a simultaneity of stories-so-far." (Massey 2005: 9)

"Space can never be that completed simultaneity in which all interconnections have been established, and in which everywhere is already linked with everywhere else." (Massey 2005: 11)

**Unpacking**:
- **Simultaneity**: not a sequence. Multiple trajectories are *contemporaneous* — happening now, together, not arranged in a single queue.
- **Stories**: "simply the history, change, movement, of things themselves" (Massey 2005: 12). Connotations of narrative are deliberately stripped. A geological formation has a story; a currency has a story; an empire has a story.
- **So-far**: the crucial qualifier. Each story is mid-sentence. No final chapter. This is Proposition 3 in its most elegant form.

**Key warning** (Massey 2005: 14): "in the gadarene rush to abandon the singularity of the modernist grand narrative... what has been adopted in its place is a vision of an instantaneity of interconnections. But this is to replace a single history with no history." The formula offers a third option: replace single history with *many* histories, all ongoing, all now.

---

## Throwntogetherness

> "what is special about place is precisely that throwntogetherness, the unavoidable challenge of negotiating a here-and-now (itself drawing on a history and a geography of thens and theres); and a negotiation which must take place within and between both human and nonhuman." (Massey 2005: 140)

**Double resonance**:
1. Heidegger's *Geworfenheit* (thrownness) — not only persons but *all trajectories* find themselves thrown into configurations they did not choose.
2. *Together* — the here-and-now is constituted by the meeting of multiple trajectories (human and nonhuman).

**What it is NOT**: a deconstruction of place or denial that place matters. It is the *positive* account of what makes place genuinely special.

**Political payload**: places "necessitate invention; they pose a challenge" (Massey 2005: 141). No pre-given community or collective identity.

**Nonhuman trajectories**: includes geological processes, animal migrations, plant movements — not just human stories. Skiddaw's rocks as immigrant rocks, migrating northward from the southern hemisphere.

**Simulator implication**: A Place at time T is defined by its throwntogetherness — the list of ongoing trajectories that meet there. `contained_machine_ids` is a Bryant approximation of this. A Massey-grounded Place also needs `active_trajectories: list[TrajectoryRef]` and a negotiation status.

---

## Power-Geometry

*Source: Space, Place, and Gender (1994); For Space (2005), Part Three epilogue*

> "power-geometry" — the differentiated social relations of mobility and flow in globalised space

**Core claim**: not everyone stands in the same relation to the flows that constitute globalisation. Some "initiate flows and are in charge of them," others are "at the receiving end of time-space compression" (Massey 1994: 149).

**Not simply who moves vs. who stays**: the homeless person in a railway station and the international executive both experience mobility, but their power-geometry positions are radically different. Power-geometry asks *who controls movement*.

**Three dimensions**:
1. **Who initiates flows vs. who is the object of flows**: some create movements (capital investment decisions, military deployments, migration policies); others experience them as external forces.
2. **Who is on the move vs. who is not**: mobility is differentially distributed by class, gender, race, nationality.
3. **Who controls representation**: power to name, map, and narrate space is unevenly distributed.

**Places and power-geometry**: "Different places occupy distinct positions within the wider power-geometries of the global." (Massey 2005: 101) Mali and London are not in the same position.

**Relation to Bryant's gravity**: Bryant's `gravitational_type` (bright/dim/dark/rogue/satellite/black_hole) is the *structural* analog — which machines have greater influence. But `gravitational_type` is derived from topology, not from the lived asymmetry of who controls flows. Power-geometry adds the political-directional dimension: even two machines with equal `gravitational_weight` may be in radically different power-geometry positions.

**Topologies of power**: "Understanding space as the constant open production of the topologies of power" (Massey 2005: 101). Connects to Bryant's topology of worlds but adds a political valence.

---

## Global Sense of Place

*Source: SPG 1994 essay "A Global Sense of Place"; For Space 2005 Ch. 12*

Place understood as:
- **Open** rather than bounded
- **Constructed out of particular sets of social relations** including global ones that happen to intersect at a particular location
- **Without a single essential identity** — character is produced by mix of relations, not by prior local essence
- **Itself participating in producing the global** — places are not merely recipients of global forces; powerful places are nodes through which the global is constituted

"the specific constellation of trajectories that come together at this here-and-now" is unique and genuinely matters — but it is not eternal.

**Simulator implication**: Place identity = inbound+outbound flow configuration, not intrinsic properties. Bryant's lat/lon + `spatial_extent` are *location* markers, not identity. Massey requires that a Place's *description* foreground what it touches (its outside-in flows).

---

## Aspatial Globalisation

*Source: For Space Ch. 8, pp. 78–89*

The dominant neoliberal globalisation narrative presents the world as becoming a single frictionless market-integrated space. Massey reads this as **a-spatial** in two senses:
1. Pretends space doesn't matter (everything's connected, distance is irrelevant)
2. Denies the actual spatial reality of how globalisation operates

**Key diagnosis**: "This vision of global space, then, is not so much a description of how the world is, as an image in which the world is being made." (Massey 2005: 83)

**The internal contradiction**: same actors simultaneously deploy "free trade" (no borders for capital) and anti-migration rhetoric (sacred borders for people). "The doubleness is the operating principle." Capital and the rich enjoy the first imagination; the poor and the unskilled get the second.

**Massey's counter-demand**: recognise multiplicity (not one process but many simultaneous partially-overlapping ones); map power-geometries rather than smoothed surfaces; recognise discontinuities/ruptures/exclusions as constitutive features.

**World Machines link**: "MM = aspatial globalisation" (brief.md). The MM's Fiat Progress narrative is the historical precursor to neoliberal aspatial globalisation — both treat space as something to be annihilated by speed/connection. Massey's critique of aspatial globalisation IS a critique of MM phenomenology. The DM's "multiple coexisting story-arcs" is Massey's alternative institutionalised.

---

## Places as Events

> "Places not as points or areas on maps, but as integrations of space and time; as spatio-temporal events." (Massey 2005: 130)

A place is an event: an open, internally multiple, non-coherent conjuncture of trajectories (human and nonhuman) that demands negotiation.

**Key: space as cross-section through trajectories**: "any 'slice through time' would be 'full of holes, of disconnections, of tentative half-formed first encounters'" (2005: 107). Space is the simultaneous multiplicity of ongoing trajectories — "Loose ends and ongoing stories."

---

## Key page refs (Massey, For Space, 2005)

- p. 9–12: Three propositions + the formula
- p. 83–89: Aspatial globalisation critique
- p. 95–103: Power-geometry (Part Three epilogue)
- p. 107: Space as cross-section through trajectories
- p. 124: "When you get 'there' the place will have moved on"
- p. 130: "spatio-temporal events"
- p. 140–142: Throwntogetherness
- p. 141: "places necessitate invention"

---

## Bryant's reservation about Massey

Bryant (Ch. 6, *Onto-Cartography*): she associates space too closely with narrative and expression rather than machinic-material processes. The worry: "stories-so-far" formula imports a hermeneutic register.

Massey's implicit reply (geological argument): a geological formation has a "story" without any narrator. The term "story" in her usage is deliberately stripped of its narrative-hermeneutic baggage. The disagreement is vocabulary, not substance.
