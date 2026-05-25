# LLM+ABM Structural-Edit Handoff Patterns (2024–2025)

**Compiled**: 2026-05-25
**Research question**: Who owns structural graph edits in published LLM+ABM systems?

---

## AgentSociety (2502.08691)

**Architecture split**: LLMs own cognition and behavior generation; the ABM engine (Ray-distributed, ~10k–30k agents) owns simulation mechanics — gravity-model mobility, market clearing, environmental feedback. This is described explicitly in the paper as a "mind-behavior split."

**Structural edit ownership**: Ambiguous at the paper level, but the v1.3.7 SDK exposes `add_person(dict_person)` in the `AgentToolbox` available to LLM agents — meaning LLM-driven agent logic can trigger node creation at runtime. However, this is a thin wrapper over the simulation engine's `person_service`, and the engine enforces the actual graph mutation. The agent supplies intent; the engine validates and executes. There is no documented `remove_person` or `add_edge` / `remove_edge` in the public agent toolbox — deletion and edge editing are not exposed to the LLM layer.

**Social relationship mutability**: The documentation states "relationship strengths are mutable during simulations" but treats these as state variable changes on existing edges, not as structural edge additions. The `SocialBlock` handles relationship updates within the existing social graph topology. New social connections are implied by interaction patterns but the exact mechanism for creating new edges is not surfaced in the agent API.

**LLM-to-ABM handoff pattern**: Agents maintain a memory system (`agentsociety.memory.profile` + `agentsociety.memory.state`). The Block Dispatcher uses the LLM to select and execute appropriate blocks based on current agent context. The environment feeds back to agents through tool calls (`sense()`, `get_poi_categories()`) rather than through a push-based perception log. This is a **pull-based perception model**: the LLM actively queries the environment at each reasoning step rather than receiving a stream.

**Failure modes documented**: None specific to structural edits in the paper. The architecture avoids the problem by design — LLM agents produce behavioral intentions that the ABM engine translates into state changes. Direct structural mutations (node creation) are available but not prominent in the agent reasoning loop.

---

## Project Sid (2411.00114)

**Architecture split**: PIANO (Parallel Input Aggregation via Neural Orchestration) — LLM modules and non-LLM modules run concurrently as stateless components reading from and writing to a shared Agent State. The Cognitive Controller (CC) is the sole bottleneck for high-level deliberate decisions; it broadcasts to output modules (talk, skill execution, motor).

**Structural edit ownership**: LLM agents own all structural decisions, but implementation is delegated to a privileged "Election Manager" agent rather than embedded in standard agent logic. Concretely:
- Role specialization emerges from agents' self-generated social goals — agents autonomously adopt roles (farmer, miner, guard) through LLM-driven goal formation; the ABM Minecraft engine does not assign roles.
- Constitutional amendments: constituent LLM agents propose changes; a non-constituent Election Manager agent (remote, externally managed) collects votes and implements the amendment structurally into the shared constitution document. The ABM environment itself does not propose or implement amendments — it only reflects the new rules once written.

**Handoff pattern**: The shared Agent State is the canonical handoff mechanism. All modules (Minecraft game state parser, memory, cognition) write to a shared key-value state; the CC reads from this to form deliberate decisions. This is a **stream-state model**: the environment continuously updates the shared state, and the CC polls it at its own cadence (slower than environment update rate). No explicit perception log is described — state is overwritten, not appended.

**Failure modes documented**: Paper acknowledges agents "lack vision and spatial reasoning" causing navigation failures; agents "cannot independently develop new societal innovations" — they can reorganize but not invent genuinely new structural categories. The CC bottleneck prevents incoherent concurrent structural edits (an agent simultaneously declaring a new role through speech and taking conflicting actions), but this is a coherence mechanism, not a structural-edit validator.

---

## 2024–2025 LLM-as-graph-editor patterns

**GraphAgent-Generator (arXiv 2410.09824, EMNLP 2025)**: The cleanest published split. LLM agents produce textual interaction narratives; a deterministic extraction layer converts text to graph structure via three mapping functions (corpus-to-node gv, corpus-to-edge ge, corpus-to-text gx). Agents never directly call `add_node` or `add_edge` — they generate language that is post-processed into structural changes. This is the "LLM-proposes, engine-disposes" pattern. Structural accuracy validated against seven macro-level network science properties (power law, echo chambers, etc.). No failure-mode analysis is published, but the regex-based extraction layer is an implicit guard.

**Graph rectification for spatial coherence (arXiv 2510.04195)**: Addresses the failure mode that arises when LLMs do own structural graph edits directly in navigation scenarios. LLMs accumulate structural errors from temporally distant actions — they cannot detect inconsistencies in graph topology that emerged many steps earlier. The rectification approach adds an external rule-based correction pass after LLM graph edits. Finding: rule-based post-processing outperforms unconstrained LLM graph manipulation for structural integrity. This is the clearest empirical evidence that LLM-owned structural edits produce failure modes that ABM-style rule enforcement corrects.

**Topology-aware simulation (arXiv 2604.18011 — TopoSim)**: Social graph topology is fixed at initialization and drives role differentiation; the LLM layer reasons within the topology, not over it. ABM-style rules (topology-driven role assignment) replace LLM reasoning for structural decisions, reducing token cost by 50–90% with equivalent behavioral accuracy.

**General LLM+ABM integration review (arXiv 2507.05723, 2507.19364)**: Both surveys note that LLMs may suggest "mechanisms that sound plausible but lack empirical support or misrepresent causal directionality" when tasked with structural decisions. Neither survey formalizes a structural-edit ownership protocol; the field treats this as an open design question. The reviews advocate "hybrid integration" where LLMs are "complementary co-constructors" rather than sole graph editors.

---

## AgentScen 2025 (IJCAI-25)

The ACL Anthology proceedings for AgentScen 2025 contain 10 papers (verified). The workshop's shared task was product business idea generation from patents. None of the papers address LLM+ABM structural edit patterns or graph topology ownership. The workshop focused on LLM planning capabilities, multi-agent discussion frameworks, and idea generation pipelines — not simulation graph architecture. Not a relevant source for this research question.

---

## Cross-cutting conclusions

- **ABMs rarely own structural edits in published systems.** The consistent pattern across AgentSociety, Project Sid, and GraphAgent-Generator is that the ABM/environment engine owns the *execution* of structural changes but not the *decision*. LLMs propose or imply structural changes through language or goal setting; the engine validates and applies them. The ABM is the write-gatekeeper, not the author.

- **The "LLM-proposes, engine-disposes" pattern is the dominant published architecture.** GraphAgent-Generator makes this most explicit: three deterministic mapping functions sit between LLM output and graph mutation. AgentSociety's `add_person` tool is the closest to direct LLM structural authority, but it is still a thin wrapper over engine-controlled `person_service`.

- **Scoped structural-edit rights for ABM components are not a published pattern.** No surveyed system gives the ABM rule engine autonomous authority to add node types, invent new edge categories, or modify graph topology based on emergent conditions. ABM structural contributions are pre-specified at initialization (gravity-model mobility graph, Minecraft world structure, initial social graph) and do not evolve at runtime without LLM or human instigation.

- **LLM-owned structural edits produce documented failure modes.** The graph rectification paper (2510.04195) provides direct evidence: LLMs accumulate undetectable structural inconsistencies across temporally distant edits. The fix is a rule-based correction pass — i.e., moving structural validation back to an ABM-like engine. This is the empirical argument against Option B (Mesa gets autonomous structural-edit rights) without a validation gate.

- **The Prime Radiant implication is Option A with a thin emit interface.** LLMs (Gemma 3 / Sonnet) should own the decision to create new Machine Card stubs; Mesa should only update state variables unless given a scoped, validated structural-emit call (analogous to AgentSociety's `add_person` — a single sanctioned operation with engine-side validation). Giving Mesa autonomous structural-edit authority to invent new machine types has no precedent in published systems and runs counter to the graph rectification findings.

---

## Sources used

- AgentSociety paper: https://arxiv.org/abs/2502.08691
- AgentSociety HTML full text: https://arxiv.org/html/2502.08691v1
- AgentSociety documentation: https://agentsociety.readthedocs.io/en/v1.3.7/05-custom-agents/02-agent-tools.html
- AgentSociety Agent-Block-Action architecture: https://agentsociety.readthedocs.io/en/v1.5.0a2/02-version-1.5/02.agent-block-action%20architecture.html
- Project Sid paper: https://arxiv.org/abs/2411.00114
- Project Sid HTML full text: https://arxiv.org/html/2411.00114v1
- Project Sid paper review (Medium): https://artgor.medium.com/paper-review-project-sid-many-agent-simulations-toward-ai-civilization-f9bb823510a8
- GraphAgent-Generator (LLM-Based Multi-Agent Systems as Graph Generative Models): https://arxiv.org/html/2410.09824v1
- Graph rectification for spatial coherence: https://arxiv.org/pdf/2510.04195
- LLM for ABM modelling cycle review: https://arxiv.org/html/2507.05723v1
- LLM+ABM integration opportunities and challenges: https://arxiv.org/html/2507.19364v1
- AgentScen 2025 ACL Anthology: https://aclanthology.org/events/agentscen-2025/
- PIANO architecture overview (Medium): https://medium.com/@paul98stoienescu/the-piano-architecture-conducting-ai-societies-in-large-scale-simulations-5263d98b4c5e
