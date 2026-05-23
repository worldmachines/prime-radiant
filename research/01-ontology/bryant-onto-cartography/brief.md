# Research brief — Levi Bryant, *Onto-Cartography*

**Read first**: `../../00-world-machines-eras/brief.md`.

## Why this matters for the Prime Radiant

Bryant's *Onto-Cartography: An Ontology of Machines and Media* (2014) is the **schema substrate** of the simulator. The PRD's load-bearing terms — *machine*, *place*, *path* — come from Bryant. Without a pinned schema, the LLM edit loop, the GraphRAG retrieval, and the Smil throughput check all dangle. This is the brief that produces the `schema.py` candidate.

## What to extract

Bryant's text is philosophy, not a spec. Your job is to extract a working schema from it.

### Core ontology

- **Machine**: Bryant's universal term for any entity that operates on inputs and produces outputs. Read into this both objects and processes. Differentiate sub-types: corporeal/incorporeal machines, bright/dim/dark/rogue machines, heavy/light machines, rigid/plastic machines, dawn/day/dusk machines.
- **Places** (chora): regions where machines gather; *containers* whose properties differ from the machines they contain.
- **Paths**: vectors along which machines must move to reach other machines. Paths *constrain* motion. The topology of paths is what gives space its political/causal structure.
- **Map types**: Bryant distinguishes (at minimum) cartographical, genetic, vector, and modal maps. Each surfaces different relations among machines.
- **Gravity as power**: Bryant treats topology as political — paths and places exert *gravitational* pull on machines.

### The Ch. 6 thesis (this is the spec)

Bryant rejects the Newtonian conception of space as an empty milieu in which motion is possible in all directions, in favor of a *topological* conception of space composed of paths — themselves composed of machines — between machines. Time is *pluralistic*: the rate at which a machine can receive inputs and carry out operations. Machines with different temporal structures interacting produce thermodynamic/temporal asymmetries that ground political structure.

This is the spec your schema must support.

### Map types — operationalization

The PRD complains that Bryant's four map types are "decorative" — your brief is to fix that. For each map type, propose: are they UI layers? Edge labels? Query modes? Pin down.

## Questions for the research agent

1. Produce a **typed JSON/Pydantic schema** for `Machine`, `Place`, `Path`, `Throughput`, `StateVariable`. Required fields, allowed values, one fully-worked example ("Venice 1500" with all fields populated).
2. How does Bryant's typology of machines (bright/dim/dark/rogue, corporeal/incorporeal, heavy/light, rigid/plastic) **map onto the dawn/day/dusk world-machine lifecycle**? Is a Dawn machine a "dim/rogue" machine in Bryant's terms? Is a Dusk machine a "rigid" machine losing plasticity?
3. **Pre-1800 applicability**: Bryant developed the framework for contemporary onto-cartography. Does the machine/place/path triad apply to medieval Khwarazm or pre-Columbian Cahokia? Open theoretical question. Take a position with one paragraph of justification per machine type.
4. The DM is described as *bracketing* the MM rather than subverting it — what is the topological description of bracketing in Bryant's framework? Probably a path-rerouting operation; pin it down.
5. **Liveness mapping**: Bryant's "for-itself machines" (machines that pay themselves first) seem to anticipate Rao's *liveness*. Trace the resonance — is the LM the era when for-itself machines become dominant?

## Specific schema-pinning task

The PRD says this brief should ship `schema.py`. Concrete questions to resolve:

- Is a *place* a subtype of *machine* or a distinct table? (Bryant blurs this; the simulator probably can't.)
- Is a *path* an edge, or a machine-that-is-an-edge (hyperedge)? Bryant's text supports both readings; pick one and justify.
- How does the schema accommodate Bryant's symbiotic-vs-parasitic relations between machines?
- What slot represents *gravity/power* — an edge-weight, a node attribute, a separate `Force` object?

## Operational handles

The simulator will need the schema, but also:

- An edit-language for the LLM proposal agent (`add_machine`, `delete_path`, `change_throughput`, `split_machine`, `merge_machines`) — what edits are well-formed under Bryant's ontology?
- A consistency-check predicate (when does a proposed edit violate Bryant's topological constraints?).
- A representation of *map types* as queries: cartographical = spatial coords; genetic = lineage edges; vector = flow tensors; modal = capacity/affordance graph.

## Primary sources

- Levi R. Bryant, *Onto-Cartography: An Ontology of Machines and Media* (Edinburgh UP, 2014). **Chapter 6 is the simulator spec.** Read Ch. 1 and Ch. 6 first.
- Bryant's blog *Larval Subjects* — archived posts on machines, gravity, and map types.
- `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/onto-cartography.md` and adjacent (`bryant-machine-concept.md`, `bryant-object-typology.md`, `bryant-gravity-as-power.md`, `bryant-pluralism-of-worlds.md`, `bryant-topology-of-worlds.md`, `limits-of-mapping-bryant.md`, `the-earth-as-onto-cartographic-scale.md`).
- Compare with Bryant's earlier *The Democracy of Objects* (open access, OHP) for the ontological substrate.

## Output

```
findings.md
  ## Schema (typed, with required fields & allowed values)
  ## Worked example: "Venice 1500" with every field populated
  ## Machine typology ↔ Dawn/Day/Dusk mapping
  ## Pre-1800 applicability — per-machine assessment
  ## Map types operationalized — UI layers vs queries
  ## Edit-language for LLM proposal agent
  ## Open theoretical questions

schema.py  (or schema.json — pinned candidate)
```

Keep findings under ~3000 words. The deliverable that matters most is `schema.py` — everything else is justification.
