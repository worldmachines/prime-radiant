# Salience Observatory — run report

WS2 (`docs/PLAN_TRUNK_AND_HEADS.md` §7). One live source; three gated.

## Coverage

| metric | value |
| --- | --- |
| cards in corpus | 352 |
| term sets derived | 352 |
| cards selected for harvest | 20 |
| cards with ≥1 series | 18 |
| coverage of selected | 0.900 |
| coverage of corpus (plan bar ≥0.80) | 0.051 |
| series rows | 1976 |

The corpus-wide bar is not met and cannot be met by this source alone: Wikipedia pageviews begin 2015-07, so pre-modern cards have no arc to harvest. Meeting §7's ≥80% needs a century-scale source, which is what the licensing decision below unblocks.

## Budget

| metric | value |
| --- | --- |
| requests allowed | 40 |
| requests spent | 0 |
| requests remaining | 40 |
| cache hits (free) | 35 |
| cache records written | 0 |
| cache size | 34 |
| budget exhausted | False |

Re-running with unchanged inputs spends **zero** requests: every answer is keyed on a request fingerprint and replayed from the committed cache. A budget that ran out resumes at the card above.

## Sources

| source | state | detail |
| --- | --- | --- |
| `wikipedia_pageviews` | live | 0 ok, 0 not-found, 0 errors, 0 requests, 35 cache hits |
| `books_ngrams` | **NOT FETCHED** | NOT FETCHED — dumps are CC BY 3.0 (attribution + redistribution terms) and the viewer endpoint has no stated licence for programmatic use. User decision, plan §14 question 2. This is the source that moves corpus coverage past the §7 ≥80% bar. |
| `chronicling_america` | **NOT FETCHED** | NOT FETCHED — loc.gov publishes a bulk-access etiquette policy, and raw OCR hit counts need a pages-digitized-per-year denominator before they mean anything. Both are user decisions, plan §14 question 2. |
| `gdelt` | **NOT FETCHED** | NOT FETCHED — free for academic/non-commercial use with attribution, but redistributing derived series inside a published benchmark needs the user's reading of the terms. User decision, plan §14 question 2. |

## Gaps

| card | titles tried | reason |
| --- | --- | --- |
| `machine:capture-resistant-ai-infrastructure-class` | `Capture-Resistant AI Infrastructure`, `Capture-Resistant AI`, `Capture-Resistant` | every title candidate 404'd |
| `machine:llm-public-good-coop-class` | `LLM Public-Good Cooperative` | every title candidate 404'd |

## Top movers

Second-half minus first-half mean of `normalized` (each series against its own window). Positive = rising attention.

| card | term | Δ | first half | second half | window | n |
| --- | --- | ---: | ---: | ---: | --- | ---: |
| `machine:info-substrate-genai-EXTRAP` | Perplexity AI | +0.230 | 0.208 | 0.438 | 2024-01→2026-08 | 30 |
| `machine:openai-foundation-model-lab-2015` | OpenAI | +0.204 | 0.025 | 0.229 | 2015-12→2026-08 | 129 |
| `machine:nvidia-h100-gpu-instance-2022` | NVIDIA H100 | +0.202 | 0.262 | 0.464 | 2024-12→2026-08 | 21 |
| `machine:llm-inference-platform-class` | LLM | +0.150 | 0.296 | 0.446 | 2015-07→2026-08 | 134 |
| `machine:x-twitter-public-discourse-2006` | Twitter | +0.131 | 0.135 | 0.266 | 2015-07→2026-08 | 134 |
| `machine:claude-instance-2024` | Claude | +0.049 | 0.124 | 0.173 | 2015-07→2026-08 | 134 |
| `machine:facebook-instance-2004` | Facebook | +0.044 | 0.183 | 0.226 | 2015-07→2026-08 | 134 |
| `machine:uber-rideshare-gig-platform-2009` | Uber | +0.043 | 0.318 | 0.361 | 2015-07→2026-08 | 134 |
| `machine:spacex-falcon-9-instance-2010` | SpaceX Falcon 9 | +0.039 | 0.194 | 0.233 | 2015-07→2026-08 | 134 |
| `machine:bytedance-tiktok-algorithm-2012` | ByteDance | +0.028 | 0.136 | 0.164 | 2018-06→2026-08 | 99 |
| `machine:civic-cred-protocol-class` | Civic | -0.283 | 0.458 | 0.175 | 2015-07→2026-08 | 134 |
| `machine:chinese-ai-labs-collective-2023` | Chinese | -0.278 | 0.529 | 0.251 | 2015-07→2026-08 | 134 |
| `machine:bretton-woods-system-1944` | Bretton Woods System | -0.210 | 0.524 | 0.314 | 2015-07→2026-08 | 134 |
| `machine:openai-gpt4-instance-2023` | GPT-4 | -0.204 | 0.328 | 0.124 | 2023-01→2026-08 | 44 |
| `machine:central-bank-digital-EXTRAP` | Central | -0.199 | 0.362 | 0.163 | 2015-07→2026-08 | 134 |
| `machine:zoom-video-conferencing-2011` | Zoom Video Communications | -0.035 | 0.079 | 0.044 | 2015-07→2026-08 | 134 |
| `machine:chatgpt-instance-2022` | ChatGPT | -0.027 | 0.387 | 0.360 | 2022-12→2026-08 | 45 |
| `machine:gemini-instance-2023` | Gemini | +0.007 | 0.212 | 0.219 | 2015-07→2026-08 | 134 |

## SalienceBench v0 — peak decade

**Hit rate 0.60** (6/10 scored; 0 no-data, 0 out-of-window of 10 cases). Window decades: [2010, 2020].

Majority-class baseline (always answer the most common expected decade): **0.70**. The observatory **does not beat** it. With a 2015-floor source most cases expect the same decade, so this baseline is high by construction — which is an argument about the instrument, not the corpus.

| case | expected | peak | mean | trend | status | rationale |
| --- | ---: | --- | --- | --- | --- | --- |
| ChatGPT | 2020s | 2020s (2023-04) | 2020s | flat | hit | Launched November 2022; the article cannot predate it. Any peak outside the 2020s would mean the harvester reached the wrong article entirely — this is the control case. |
| GPT-4 | 2020s | 2020s (2023-03) | 2020s | falling | hit | Released March 2023. Same control logic as ChatGPT: the artifact did not exist in the 2010s. |
| OpenAI | 2020s | 2020s (2023-01) | 2020s | rising | hit | A niche research non-profit 2015-2019; a household name from late 2022. Also a term-derivation test — the card name is "OpenAI Foundation Model Lab", so a hit requires rule N4b (head word) to reach "OpenAI". |
| Zoom Video Communications | 2020s | 2020s (2020-04) | 2020s | falling | hit | The sharpest attention shock in the set: March 2020 lockdowns turned a B2B conferencing vendor into infrastructure. If any series peaks unambiguously in a single month, it is this one. |
| ByteDance | 2020s | 2020s (2025-01) | 2020s | rising | hit | TikTok's global breakout is 2019-2020, and the US divestiture fight runs 2020-2025. The 2010s tail (Toutiao, Musical.ly) drew little English attention. |
| SpaceX Falcon 9 | 2020s | 2020s (2020-05) | 2020s | rising | hit | Crew Dragon's first crewed flight (May 2020) and the Starlink launch cadence put Falcon 9 in front of a general audience in a way the 2015-2019 landing milestones did not. |
| Bretton Woods System | 2020s | 2010s (2015-08) | 2010s | falling | miss | THE UNCERTAIN CASE, kept deliberately. Post-2020 inflation and dollar-system anxiety plausibly revived attention to a 1944 monetary order, against a quiet 2015-2019. But a historical topic's pageviews are often flat with anniversary and syllabus spikes, and a flat series peaks wherever noise lands. Recorded at low confidence so a miss reads as information about the instrument, not a bug. |
| Facebook | 2010s | 2020s (2023-10) | 2020s | rising | miss | Attention crested mid-2010s and has declined steadily since; the Cambridge Analytica spike (2018) is inside the 2010s, and the 2021 Meta rebrand moved subsequent corporate attention to a different article. |
| Twitter | 2010s | 2020s (2023-07) | 2020s | rising | miss | Peak cultural centrality is 2016-2020. Two confounds, both stated in advance: the Musk acquisition (October 2022) was itself a large spike, and the article was retitled "X (social network)" in 2023, which moves later views off the "Twitter" title. A 2020s peak here would most likely mean the acquisition spike beat the 2010s plateau. |
| Uber | 2010s | 2020s (2022-03) | 2020s | rising | miss | The gig-economy controversy cycle, the 2017 leadership crisis and the 2019 IPO are all 2010s; ridership and attention both fell in 2020 and the company has since become unremarkable infrastructure. |

## Open decision — source licensing (plan §14, question 2)

Three sources are implemented and switched off pending the user's licensing call. Each plans real, fingerprinted requests today and returns `not_fetched` instead of opening a socket.

- **`books_ngrams`** — NOT FETCHED — dumps are CC BY 3.0 (attribution + redistribution terms) and the viewer endpoint has no stated licence for programmatic use. User decision, plan §14 question 2. This is the source that moves corpus coverage past the §7 ≥80% bar.
- **`chronicling_america`** — NOT FETCHED — loc.gov publishes a bulk-access etiquette policy, and raw OCR hit counts need a pages-digitized-per-year denominator before they mean anything. Both are user decisions, plan §14 question 2.
- **`gdelt`** — NOT FETCHED — free for academic/non-commercial use with attribution, but redistributing derived series inside a published benchmark needs the user's reading of the terms. User decision, plan §14 question 2.

Flipping `enabled: true` in `conf/base/parameters_salience.yml` (plus a transport) is the whole change: the fingerprint, cache, normalizer, table and report already handle their granularities. Books ngrams and Chronicling America are what move corpus coverage past the §7 bar and make SalienceBench score a real decade range instead of 2010s-vs-2020s.

