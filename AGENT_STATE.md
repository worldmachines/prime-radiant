# AGENT_STATE — escalation #1: empty-window couplings

## 1. Mission

Corpus-wide repair of standing escalation #1. 343 couplings have a
`temporal_window[0]` that postdates an endpoint's `t_active_end`. Split:

- **Group A (143 edges)** — inheritance/succession/descent kinds. LEAVE THE
  DATA ALONE; deliverable is documentation in `src/prime_radiant/schema.py`.
- **Group B (200 edges, 138 cards)** — everything else. Delete the coupling;
  where the underlying relation is real, restate it as prose under a
  `DECLINED COUPLINGS` heading in the source card's `description`.

Branch base: `bc2b2d0` (tip of `worktree-agent-ab9ed7ac1d8b19f86`).

**Group A / Group B split rule (implemented in the scan script):** a kind is
Group A iff its lowercased name contains `inherit`, `descend`, `succeed`, or
`successor`. Group A kinds present: `adapted_inheritance` (121),
`hostile_inheritance` (16), `template_inheritance`, `weak_inheritance`,
`successor_to_in_spirit`, `succeeded_by`, `descends_from`,
`succeeds_in_practice`.

**DEFERRED — another agent owns these two files. DO NOT TOUCH:**

- `data/01_raw/cards/cotton-american-south-plantation-1793.yaml`
- `data/01_raw/cards/opium-bengal-china-trade-class.yaml`

**Also do not touch `conf/base/aliases/`** — `git checkout -- conf/base/aliases/`
before every commit if it changes.

## 2. DONE

- Group A documentation — `src/prime_radiant/schema.py`, block comment above
  `class Coupling` + docstrings on `Coupling` and `CrossEraCoupling` and an
  inline note on both `temporal_window` fields. Grep-findable via
  `temporal_window`. No validation logic changed.

## 3. IN PROGRESS

Group B sweep not yet started.

## 4. NEXT

Group B card-by-card, heaviest first. Ordered worklist lives in
`groupb.json` (regenerate with the scan script, below).

## 5. HOW TO RESUME

Scan / worklist scripts (scratchpad, regenerate if lost — the scan body is in
the task brief):

```
/private/tmp/claude-501/-Users-aneeshsathe-Code-worldmachines-related-prime-radiant/27242c7d-2078-4ef5-b5fc-b26f397a5b42/scratchpad/scan.py    # counts + groupb.json
/private/tmp/claude-501/.../scratchpad/detail.py <card-id>...                 # full coupling dicts for a card
```

Verify after every chunk (must print PASS, count must not drop below 420):

```sh
uv run python -W ignore -c "
import glob, yaml, warnings; warnings.filterwarnings('ignore')
from prime_radiant.schema import Machine
from prime_radiant.validators import validate_card_collection
ms=[Machine(**yaml.safe_load(open(f))) for f in glob.glob('data/01_raw/cards/*.yaml')]
validate_card_collection(ms); print('PASS', len(ms))
"
```

Re-run the scan: Group A must stay at 143; Group B must fall monotonically
toward 0 (minus the two deferred cotton/opium cards).

House style for the `DECLINED COUPLINGS` prose: see
`data/01_raw/cards/chilean-copper-chuquicamata-class.yaml` and
`data/01_raw/cards/california-water-project-1960.yaml`.

Final step: `uv run pytest` from the repo root, then delete this file in the
final commit.
