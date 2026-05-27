# Fresh-session kickoff prompt

Copy the block below into a new Claude Code session at the repo root (`~/Code/prime-radiant/`). It is self-contained: it does not assume you remember anything from prior conversations.

---

```
You are picking up a Prime Radiant proof-of-concept build. The repo is at the
current working directory; you are on branch `poc/duckdb-cf-demo` (verify with
`git branch --show-current` and `git status` — if anything is dirty, stop and
ask before proceeding).

Read these documents in order before doing anything else:
  1. POC_PLAN.md          — the single source of truth for this PoC. Treat
                            every "[LOCKED]" decision as binding; do not
                            re-deliberate them. Follow Appendix B as your
                            top-level checklist.
  2. CLAUDE.md            — project-wide rules (use uv, no pip, etc).
  3. MVP_PLAN.md §1 + §4  — the primitive grammar table and system prompt
                            that the PoC is validating. Only those two
                            sections; the rest of MVP_PLAN.md is the
                            longer-horizon endgame, not your scope.

Then, before writing any code:

  - Skim 2-3 cards in data/cards/ (amsterdam-1650.yaml is representative)
    to understand the YAML schema flatness needed for parquet.
  - Open POC_PLAN.md §14 (the 15 scenarios). Read them all. Several
    must_appear_in_top_10 IDs are educated guesses; verify each one
    matches a real file in data/cards/ (use `ls data/cards/` and grep).
    Report any mismatches to the user before authoring tests/scenarios.yaml.
    THIS PAIRING WITH THE USER IS STEP 4 OF APPENDIX B — do not skip it.

Scope discipline:

  - You are building Stage 1 only. Stage 1 is strictly local: no wrangler,
    no Cloudflare Pages Functions, no `cloudflared tunnel`, no CF Container.
    The plan's §8 documents Stage 2 for later reference only.
  - Do NOT modify files under research/, phase-*-TODO-*/, or prime_radiant/.
    The PoC is additive to site/, scripts/, tests/, and data/poc/.
  - Stage 1 ends when the local demo at http://localhost:8000/poc/ works
    end-to-end on all 15 scenarios and POC_RESULTS.md is written.

Security notes (non-negotiable):

  - site/poc/config.js contains the real OPENAI_API_KEY in Stage 1.
    Verify it is in .gitignore and that `git check-ignore site/poc/config.js`
    prints the path before regenerating it OR before any commit.
  - Never commit data/poc/ — parquet, duckdb, and BUILD_INFO.json files
    are local artifacts. Only BENCH_RESULTS.md and POC_RESULTS.md from
    data/poc/ are committed.

Environment confirmations (one-liners):

  - `uv --version`          (must be installed)
  - `duckdb --version`      (need v1.5.3+ for Quack as a core extension;
                             if older, ask the user how to upgrade)
  - `python --version`      (3.13+ per pyproject.toml)
  - `.env`                  (must contain OPENAI_API_KEY; if only
                             CF_SECRET_OPENAI_API_KEY_NAME is set, ask the
                             user for the actual key value)

Start by acknowledging you've read POC_PLAN.md, then ask the user any
clarifying questions you have about the §14 scenarios. Then proceed
with Appendix B steps in order.

You will use the OpenAI Batch API for embeddings + triple extraction
(50% discount, async; minutes in practice). Do NOT use the realtime API
for the offline corpus build.

The user prefers minimal back-and-forth on locked decisions and direct
execution of the plan. Save questions for genuinely ambiguous points,
and prefer multiple-choice questions when asking. Report progress after
each Appendix B step completes (one or two sentences).
```

---

## Variants you might want to use instead

- **If you want the fresh session to ALSO refine the scenarios with you in-session** (instead of in this session, before kickoff), append to the prompt: *"After reading POC_PLAN.md §14, do not start any other work until the 15 scenarios are finalized with the user. Walk through each one and ask multiple-choice clarifying questions for any whose wording or expected IDs need refinement."*

- **If you want the fresh session to skip the build and just generate code stubs** (e.g., you want to review the structure before paying for OpenAI calls), append: *"Implement the scripts and site/ files per the plan, but do NOT run any scripts that call OpenAI yet. Stop after step 8 of Appendix B and report back so the user can review."*

- **If you want it to run unattended** (you trust the plan and just want the demo built): use the prompt as-is. The fresh session will pair with you on scenarios (step 4) and otherwise execute autonomously.

## What this prompt does and does not do

**It does:**
- Pin the source of truth (POC_PLAN.md) so the fresh session does not invent architecture.
- Forbid Stage 2 work in Stage 1.
- Forbid touching research/, MVP phase folders, or the empty prime_radiant/ skeleton.
- Surface the gitignore-the-key requirement at the top.
- Force a co-author step with you on the scenarios before any code.

**It does not:**
- Hand-walk the fresh session through Appendix B steps — that's the plan's job. The prompt only kicks off; the plan executes.
- Tell the fresh session to refine the plan or push back on locked decisions. Locked is locked. If something genuinely won't work, the session should stop and ask you.
