# Tournament round — `hindcast-1963-2026`
- run id: `322a3d00c4b5`
- slate fingerprint: `acb5ee3624e8fbac`
- corpus manifest: `7ba46e5d08a9339f0d9f4e331e82db1f7c5be13f53dd84b549f0185ff6e79913`
- pivot → target: **1963 → 2026** (hindcast)
- reasoning model: `@cf/google/gemma-4-26b-a4b-it` · judge model: `claude-opus-5`
- harness: `ws5-tournament/v1`

## 1. Judge calibration
**NOT RUN — no anchor was judged twice, so no drift reading exists. Scores in this round are uncalibrated and must not be compared across rounds.**

_(no rows)_

Mean harness-vs-model score gap: **—** (max —). A large gap means the judge is not applying the weights it was given; the harness score is authoritative either way.

## 2. League table (arms)
| rank | arm | rubric | scored | mean | median | min | max | pass rate | hard fails |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| — | `prediction@digest` | prediction@v0.1/paired | 0/1 | — | — | — | — | — | 0 |
| — | `prophecy/seldon@digest` | prophecy@v0.1 | 0/1 | — | — | — | — | — | 0 |
| — | `prophecy/visionary@causal_chain` | prophecy@v0.1 | 0/1 | — | — | — | — | — | 0 |
| — | `query@causal_chain` | trunk_output@v1 | 0/1 | — | — | — | — | — | 0 |
| — | `query@digest` | trunk_output@v1 | 0/1 | — | — | — | — | — | 0 |
| — | `story/chronicler@digest` | trunk_output@v1 | 0/1 | — | — | — | — | — | 0 |

**Arms that produced no score, and why:**

- `prediction@digest` — head_unbuilt: the WS5 tournament harness — the six autoresearch node bodies (src/prime_radiant/pipelines/autoresearch/nodes.py) still raise NotImplementedError, and there is no composer prompt beside phase-4-TODO-reasoning/prompts/opus-prediction-judge.md (plan §10)
- `prophecy/seldon@digest` — head_unbuilt: WS1 ledger briefs — the prophecy composer takes a brief (prime movers × tensions × era context) as input, and src/prime_radiant/ledger/ plus the `ledger` Kedro pipeline do not exist yet (plan §6, §10)
- `prophecy/visionary@causal_chain` — head_unbuilt: WS1 ledger briefs — the prophecy composer takes a brief (prime movers × tensions × era context) as input, and src/prime_radiant/ledger/ plus the `ledger` Kedro pipeline do not exist yet (plan §6, §10)
- `query@causal_chain` — judge_unavailable: TypeError: "Could not resolve authentication method. Expected one of api_key, auth_token, or credentials to be set. Or for one of the `X-Api-Key` or `Authorization` headers to be explicitly omitted"
- `query@digest` — judge_unavailable: TypeError: "Could not resolve authentication method. Expected one of api_key, auth_token, or credentials to be set. Or for one of the `X-Api-Key` or `Authorization` headers to be explicitly omitted"
- `story/chronicler@digest` — ReadTimeout: HTTPSConnectionPool(host='api.cloudflare.com', port=443): Read timed out. (read timeout=60.0)

## 3. Axes

### by head
| head | scored | mean | pass rate | hard fails |
| --- | --- | --- | --- | --- |
| prediction | 0/1 | — | — | 0 |
| prophecy | 0/2 | — | — | 0 |
| query | 0/2 | — | — | 0 |
| story | 0/1 | — | — | 0 |

### by register
| register | scored | mean | pass rate | hard fails |
| --- | --- | --- | --- | --- |
| (none) | 0/3 | — | — | 0 |
| chronicler | 0/1 | — | — | 0 |
| seldon | 0/1 | — | — | 0 |
| visionary | 0/1 | — | — | 0 |

### by path grammar (plan §16.3)
| grammar | scored | mean | pass rate | hard fails |
| --- | --- | --- | --- | --- |
| causal_chain | 0/2 | — | — | 0 |
| digest | 0/4 | — | — | 0 |

## 4. Head availability at run time
| head | built | waiting on |
| --- | --- | --- |
| prediction | no | the WS5 tournament harness |
| prophecy | no | WS1 ledger briefs |
| query | yes | — |
| story | yes | — |

## 5. Cost and what is still owed
- head runs: **1 live**, 2 from cache, 98.4s wall clock
- judge calls: **0 live**, 0 from cache, 0 needed a JSON repair
- judgments in the round: 7, of which 1 are calibration replicas
- cell outcomes: {'error': 1, 'ok': 2, 'skipped': 3}
- judgment outcomes: {'error': 4, 'skipped': 3}

## 6. Cost of the full slate
| quantity | value |
| --- | --- |
| cells_still_owed | 0 |
| judge_calls_for_full_slate | 4 |
| judgments_still_owed | 0 |
| measured_mean_seconds_per_head_run | 57.250 |
| projected_head_run_seconds_for_remainder | 0.000 |
| runnable_cells_in_slate | 3 |
