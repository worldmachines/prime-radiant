# Tooling

What runs over this code, why each thing is configured the way it is, and what
was deliberately left off. Added 2026-09-11.

The organising principle: **a diagnostic channel is only worth as much as its
signal-to-noise ratio.** Both the author and the agent read the same Problems
panel, and both learn to ignore a channel that cries wolf. So every rule here is
either on and clean, or off with a reason. There is no middle state where 400
findings sit permanently unaddressed.

## The stack

| Tool | Role | Gating? |
|---|---|---|
| ruff | lint + import order, and the formatter if ever run | yes, in CI and pre-commit |
| basedpyright | type check, same engine Pylance runs in the editor | no, report-only |
| hypothesis | property-based tests | yes, part of pytest |
| mutmut | mutation testing, scoped to three files | no, run by hand |
| JSON Schema export | editor validation of the 474 card YAMLs | drift check gates |

Install: `uv sync` gets ruff, basedpyright, hypothesis and jsonschema via the
`dev` group. mutmut sits in a separate `mutation` group and is **not** installed
by `uv sync --frozen`, so CI never pays for it: `uv sync --group mutation`.

## Ruff

Config in `pyproject.toml` under `[tool.ruff]`. Selected: `F`, `E4`, `E7`, `E9`,
`B`, `I`.

This repo reached 36,428 lines in `src/` with no linter at all. A broad
selection produced **704 findings**, which is not a backlog, it is a decision to
ignore the tool. The narrow set produced 115, and those were fixed, so the
current state is zero.

Three groups were deliberately silenced, each for a stated reason:

- **`E701`/`E702`**, one-liner colon and semicolon style. 54 hits, 49 of them in
  two deliberately terse tool scripts. Cosmetic, and not auto-fixable, so they
  would have sat in the panel forever.
- **`B905`**, `zip()` without `strict=`. 27 hits. This one is a **real latent bug
  class** and is only parked, not dismissed: each site needs a judgement about
  whether the two sequences are structurally the same length. Do not clear it by
  adding `strict=False` everywhere, which would record a claim nobody checked.
  It deserves its own pass.
- **`F811` in `tests/**`**. 93 hits, every one of them pytest's fixture idiom: a
  module-level `@pytest.fixture` name reused as a test-function parameter, which
  ruff reads as a redefinition. Zero real.

Also per-file: `src/prime_radiant/divergence/__init__.py` ignores `F401`. It is a
lazy-import package whose names are imported under `if TYPE_CHECKING:` for the
editor and exported at runtime through `__getattr__`, with `__all__` computed as
`sorted(_EXPORTS)`. Ruff cannot see a computed `__all__`, so all 38 hits are the
pattern working.

### Not selected yet: `UP` (pyupgrade)

406 findings, almost all `Optional[X]` to `X | None` in `schema.py`. It is safe
and auto-fixable, but it rewrites the pinned schema for cosmetics and touches
enough files to collide with any card-authoring branch in flight. Adopt it as its
own commit when no branch is open:

```sh
uv run ruff check --select UP --fix && uv run pytest
```

### Formatting

`ruff format` has **not** been run tree-wide. It would touch all 248 Python files
at once. `line-length` is set to 100 rather than ruff's default 88 because the
existing style measures p99 = 94, which keeps a future format pass small.

## Type checking

`basedpyright` at `typeCheckingMode = "standard"`, matching the
`python.analysis.typeCheckingMode` the editor already uses, so the command line
agrees with what is on screen.

**Report-only, on evidence.** A full run reports 432 errors over 247 files, and
759 of 1,049 defs in `src/` carry a return annotation. Gating today would be red
on arrival. CI logs the number so it can be watched down.

The largest clusters are worth knowing, because two of them are real:

| Rule | Count | Reading |
|---|---|---|
| reportArgumentType | 173 | mostly loose dict/Any plumbing |
| reportOptionalMemberAccess | 84 | **`X \| None` used without a guard — genuine crash risk** |
| reportAttributeAccessIssue | 48 | dynamic attributes |
| reportOptionalSubscript | 42 | **same hazard, subscript form** |

The 126 optional-access findings are the ones to work through first.

## Card JSON Schema

`scripts/export_card_schema.py` emits `schema/machine-card.schema.json` from the
pinned `Machine` model. The editor maps it onto `data/01_raw/cards/*.yaml`, so a
misspelled field or a bad enum value is underlined as it is typed instead of
surfacing at the pre-commit gate.

Two things make it trustworthy:

- **No false positives.** All 474 existing cards validate clean against it
  (`tests/test_card_schema_export.py`). An editor that underlines correct cards
  is worse than no check, because the authoring agent learns to ignore it.
- **No drift.** The file is generated but committed, so a fresh clone works with
  no build step, which means it can go stale. `--check` fails when it has, and
  both pre-commit and the CI corpus job run it.

**Scope is shape only.** The cross-card rules in `validators.py` — alias
resolution, two-sided windows, the `structural_homology` window exemption —
cannot be expressed in JSON Schema and stay in the card gate. A card that passes
the schema can still fail `validate_card_collection`.

## Hooks

`.claude/settings.json` registers a `PostToolUse` hook on `Write|Edit` that runs
`.claude/hooks/post_edit_check.sh` against the single file just edited: ruff for
Python, the card gate for a card YAML.

This is the part that reaches the **worktree agents**. An editor extension only
helps the session attached to the editor; the card-authoring agents run as
separate `claude` processes in supacode worktrees with no editor at all. For
them a hook is the only way a check can close the loop inside the edit rather
than at commit time.

The hook always exits 0 and returns findings through
`hookSpecificOutput.additionalContext`. Blocking on every edit invites loops.

## Fuzzing and mutation testing

`tests/kg/test_slugify_properties.py` is the first property-based suite. It
targets `slugify` because that function keys the alias files and `canonicalize`
fails closed on an unknown author or tool, so a shape change there breaks ingest
rather than producing a wrong answer.

Writing it found a live defect, which is the argument for the technique. The old
`slugify` ran `[^a-z0-9]+` straight over the lower-cased string, so every
non-ASCII letter became a hyphen. That damaged identity in both directions:

- **two people, one node.** "Müller" and "Möller" both gave `m-ller`.
- **one person, two nodes.** "Gøsta" gave `esping-andersen-g-sta` while "Gosta"
  gave `esping-andersen-gosta`. Six such pairs were sitting in
  `conf/base/aliases/authors.yaml`: Bettencourt, Coedès, Esping-Andersen,
  Halévy, Hidalgo and İnalcık each existed twice.

`slugify` now folds accented Latin to its ASCII base (NFKD with combining marks
dropped, plus a small table for the letters that do not decompose, such as ø and
ß). Non-Latin scripts still reduce to hyphens on purpose: romanising them would
invent a spelling nobody wrote, and in this corpus they only ever appear as a
parenthetical beside a Latin name.

The six duplicate authors are merged, and
`test_alias_files_hold_one_key_per_entity` guards against the class returning.
That guard matters because nothing else would have caught it: `_merge` preserves
existing keys by design, so the alias-drift check was stable while wrong.

`tools/query.py` carried a second copy of the slug regex, which had already
drifted on the empty-string case. It now delegates to the one implementation.

`[tool.mutmut]` is scoped to `schema.py`, `validators.py` and `gate_cards.py`.
The question it answers is whether the suite actually constrains the gate that
protects 474 cards, or merely passes alongside it. Pointing it at all of `src/`
would run for hours.

```sh
uv sync --group mutation
uv run mutmut run
```

## Deliberately not adopted

- **Type checking the site JavaScript.** Measured with `tsc --checkJs` over the
  hand-written files under `site/`: 120 errors, of which 101 were `TS2339` on
  objects legally extended after creation, 2 were `TS2307` on `import ... from
  "https://cdn.jsdelivr.net/..."` that tsc cannot resolve, and 1 was `TS18047`
  where tsc cannot narrow a variable assigned inside a `forEach` callback. Zero
  real defects. `site/jsconfig.json` therefore sets `checkJs: false` and a file
  opts in with `// @ts-check` once tidied.
- **An ESLint toolchain.** Would mean an npm install, a lockfile and a CI job at
  the root of a Python repo, for 11 hand-written files. The VSCode extension is
  installed and stays inert until a config exists.
- **Linting generated output.** The ~250 HTML files under `site/` come from
  `scripts/build_almanac.py` and `scripts/export_atlas.py`.

## markdownlint

`.markdownlint.jsonc` turns off six cosmetic rules across 495 markdown files and
keeps the ones that find real breakage: `MD051` broken link fragments, `MD052`
undefined reference links, `MD053` unused link definitions.

## Editor

There is no committed `.vscode/` directory. The editor setup lives in a VSCode
profile named "Prime Radiant" on the author's machine, which carries the watcher
exclusions for `.venv` and the derived `data/` subtrees, the Pylance index
scoping, and the card schema mapping. Nothing here depends on it: every check
above runs from the command line.
