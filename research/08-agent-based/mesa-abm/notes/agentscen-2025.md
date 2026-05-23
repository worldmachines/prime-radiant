# AgentScen 2025 — Notes
Source: https://sites.google.com/view/agentscen and https://aclanthology.org/events/agentscen-2025/ (fetched 2026-05-23)
Full name: 2nd Workshop on Agent AI for Scenario Planning, IJCAI-25, August 16-18, 2025, Montreal

---

## What AgentScen is

Workshop at IJCAI-25 focusing on how agent-based AI systems enhance scenario planning — the strategic methodology for navigating uncertainty through multiple alternative future narratives rather than single-point predictions. Operates within the VUCA paradigm (Volatile, Uncertain, Complex, Ambiguous).

## Key themes

- Using LLMs to parse vast textual datasets, identify emerging patterns, and generate detailed narratives for scenario planning
- Agent AI for business intelligence (product idea generation, stress-testing, market uncertainty)
- Multi-agent simulation for analyzing complex systems
- Healthcare and biomedical scenario planning (pandemic preparedness, resource management)
- PBIG Shared Task: structured evaluation of submitted agent systems

## LLM+ABM coupling angle

The workshop positions NLP/generative AI as enhancing scenario planning in two ways:
1. **Automated scenario generation**: LLMs produce plausible future narratives (scenario branches)
2. **Agent-based simulation**: agents test scenario plausibility under various conditions

This is a precursor to a coupled LLM+ABM scenario-generation pipeline. Key missing piece: the workshop focuses on business/healthcare scenarios, not historically-grounded civilizational simulation.

## Maturity

Research workshop level (2nd year). Papers submitted via EasyChair. Shared task provided structured evaluation. No specific deployed LLM+ABM civilizational simulator emerged from this workshop — it's an active research area, not production tooling.

## Relevance to Prime Radiant

**What it signals**: The LLM+scenario-planning integration is progressing. Future Prime Radiant versions could use LLM-steered agents to generate DM niche candidates or test transition pathway hypotheses.

**What it doesn't do yet**: No historical calibration against empirical data. No structured causal graph integration. Business-domain focus, not civilizational-scale.

**MVP/v2 verdict**: V2-watch. The scenario generation capability could enhance the Prime Radiant's "modal map" (Bryant) interface, where proposed EditOps are stress-tested via LLM agent scenarios. Not ready for MVP integration.
