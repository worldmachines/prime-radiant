# Notes: Sassen, "The Global City: Introducing a Concept" (Brown Journal of World Affairs, 2005)

Sources: waifc.finance synopsis, sub-subagent Global City book notes (which used this article as primary source), web synthesis.

---

## Core argument (2005 article)

Sassen's 2005 article is a compressed summary of the Global City thesis for a policy audience. Key additions over the 1991 book:

**Expanded city count**: By 2005 she names approximately 10–14 cities at the primary tier — NY, London, Tokyo, Paris, Frankfurt, Zurich, Amsterdam, LA, Sydney, Hong Kong — and signals a secondary tier growing (São Paulo, Bangkok, Taipei, Mexico City, Mumbai).

**"Simply being an urban center is far from being enough to qualify as a global city"** — the discriminant is not size but functional role: export-oriented advanced producer services (APS) + dense APS agglomeration + transnational network positioning.

**Specialized services as the defining sector**: "The key sector specifying the distinctive production advantages of global cities is the highly specialized and networked services sector." This sector requires agglomeration because its outputs are complex, non-standardized, and interdependent. Finance firms need law firms at arm's length; law firms need accounting within walking distance.

**Four drivers of global city formation** (updated from 1991):
1. Expanding global financial markets demanding coordinating nodes
2. Transnational servicing networks following international investment flows
3. Reduced government regulation → ascendance of markets and corporate HQ as institutional actors
4. Rise of alternative institutional actors (global markets, corporate headquarters) filling regulatory vacuum

**Inter-city network**: "Global cities interact and actually reinforce one another's strengths." They form a "transnational network of cities" — not a hierarchy where higher cities dominate lower, but a lateral peer-network where specialization complementarity drives exchange.

**Information loop**: Global cities operate within "an extremely intense and dense information loop" — the city is a production site for the non-standardized knowledge that cannot be digitized away. This is why they survive offshoring: what they produce cannot be remotely delivered without losing value.

## Quantitative evidence (from this article + book, as cited in sub-subagent notes)

| Indicator | Value | City |
|-----------|-------|------|
| Share of US producer services exports | 1/4 to 1/5 | New York (3% of US population) |
| Share of UK producer services exports | ~40% | London |
| Share of French producer services (basic) | >40% | Paris region |
| Share of French producer services (advanced) | >80% | Paris region |
| Income share to top 10% of US | ~40% | National (ca. 2000) |
| New job ratio high:low income | ~2:3 | NYC/London/Tokyo |

## Connection to Massey / Bryant

Sassen's inter-city network = Massey's `flows_in/out` operationalized at the transnational scale. Global cities are Places whose primary identity-constituting flows are lateral (city-to-city) rather than vertical (city-to-hinterland). Sassen's APS agglomeration = Bryant's `gravitational_type=bright` (overcoders of other machines). The information loop = Castells Layer-1 + Layer-2 infrastructure.

## Key gap for simulator

Sassen does not give hard thresholds. No "APS share ≥ X% = global city." The discriminant is structural (export-orientation + agglomeration + network position), not metric-gated. For the simulator, `GlobalCity` qualification is a composite of multiple fields, not a single threshold.
