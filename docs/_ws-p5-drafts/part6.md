
## 9. Proposed schema follow-ups

`schema.py` is owned by WS-P1 in this cohort, so nothing below is applied here. These are the changes
this dictionary's evidence justifies, in priority order. Each is scoped so it can land as its own
commit; the first three are mechanical, the last four need a decision recorded in the plan first.

### 9.1 The registry label says 51 and the registry holds 56 (mechanical)

The validator message, `phase-0-DONE-schema/outputs/schema_v0.1.md` §10 and
`phase-1-TODO-cards/prompts/card-authoring-guide.md` §B.8 all say "51-name closed registry". The set
literal at `schema.py` line 644 has 56 members (7 MM + 7 DM + 6 LM + 4 firing-predicate + 32 other).
The count drifted when the oq-6-2 / oq-6-11 / oq-6-14 patches added names without updating the prose.
Interpolate the real number so it cannot drift again:

```diff
@@ class StateVariable
         rewritten = STATE_VAR_ALIAS_MAP.get(v, v)
         if rewritten not in CANONICAL_STATE_VARIABLE_NAMES:
             raise ValueError(
-                f"'{v}' is not in CANONICAL_STATE_VARIABLE_NAMES (51-name closed "
-                f"registry §10) and has no alias entry. If this is a new metric, "
+                f"'{v}' is not in CANONICAL_STATE_VARIABLE_NAMES "
+                f"({len(CANONICAL_STATE_VARIABLE_NAMES)}-name closed registry §10) "
+                f"and has no alias entry. If this is a new metric, "
                 f"add it to the registry or use one of: {sorted(CANONICAL_STATE_VARIABLE_NAMES)[:5]}..."
             )
         return rewritten
```

Companion doc edits (not `schema.py`, so free of the ownership rule): the "51" in `schema_v0.1.md`
§10 and in the authoring guide §B.8.

### 9.2 A closed unit vocabulary, and a `note` field to take the prose (mechanical + card migration)

`unit` is free text and 546 of the 1,346 entries that set it use it as an author's note rather than a
unit — see §0.5. That is why `mixed_unit` and `unit_is_prose` between them flag 33 of 56 names. The
vocabulary actually in use is twelve tokens wide. Close it, and give the prose a field of its own so
nothing is lost in migration:

```diff
+class StateVariableUnit(StrEnum):
+    fraction = "fraction"            # share of a named denominator, [0,1]
+    normalized_index = "normalized_index"  # authored [0,1] index, no natural denominator
+    count = "count"                  # integer tally
+    bits = "bits"                    # Shannon entropy
+    years = "years"
+    erg_s_g = "erg/s/g"              # Chaisson free energy rate density
+    multiplier = "multiplier"        # ratio to a baseline, 1.0 = baseline
+    signed_score = "signed_score"    # zero-centred, sign is meaningful
+    sigma = "sigma"                  # z-score against a named cohort
+    simplex = "simplex"              # components summing to 1
+    bool_ = "bool"
+    enum = "enum"
+
+
 class StateVariable(BaseModel):
     model_config = STRICT

     name: str
     value: Any  # float | int | str | bool — per-variable typed
-    unit: Optional[str] = None
+    unit: Optional[StateVariableUnit] = None
+    note: Optional[str] = None  # author's justification; NOT the unit
     normalization_range: Optional[tuple[float, float]] = None
```

Migration is mechanical and belongs to a card-authoring session, not to this workstream: for each
entry whose `unit` is prose (over 40 characters or containing sentence punctuation), move the string
to `note` and set `unit` from the entry's dictionary row. `data/02_intermediate/state_variable_audit/
occurrences.csv` already carries the per-occurrence `unit` string needed to drive it. **Do not land
9.2 before the migration** — it fails 546 existing entries.

### 9.3 Per-variable range validation (mechanical)

Nothing today checks a value against its variable's range: `StateVariable.value` is `Any`, and the
`normalization_range` an author declares is advisory. Six of the eight `mixed_scale` /
`mixed_value_type` findings in this dictionary would have been caught at authoring time by a table
lookup. Add the table next to the registry and check against it:

```diff
+# Per-variable declared domain: (unit, lo, hi) with None for an open bound.
+# Source of truth for the values: docs/DATA_DICTIONARY.md (one row per registry name).
+STATE_VARIABLE_DOMAINS: dict[str, tuple[str, Optional[float], Optional[float]]] = {
+    "legibility_coverage": ("fraction", 0.0, 1.0),
+    ...  # 56 rows, generated from the dictionary
+    "eci": ("sigma", -3.0, 3.0),
+    "marginal_benefit_of_complexity": ("signed_score", None, None),
+    "energy_rate_density": ("erg/s/g", 0.0, None),
+    "psi": ("normalized_index", 0.0, None),
+    "product_diversity": ("count", 0.0, 775.0),
+    "headquarters_count": ("count", 0.0, 2500.0),
+    "local_time_rate": ("multiplier", 0.1, 10.0),
+}
+
+
     @model_validator(mode="after")
+    def _value_in_domain(self):
+        dom = STATE_VARIABLE_DOMAINS.get(self.name)
+        if dom is None or not isinstance(self.value, (int, float)) or isinstance(self.value, bool):
+            return self
+        _unit, lo, hi = dom
+        if (lo is not None and self.value < lo) or (hi is not None and self.value > hi):
+            raise ValueError(
+                f"{self.name} = {self.value} is outside its dictionary domain "
+                f"[{lo}, {hi}]; see docs/DATA_DICTIONARY.md"
+            )
+        return self
```

Checked against the corpus as it stands, this rejects nothing — every current value is inside the
domains above — so it can land immediately and its whole effect is on future authoring. Keep the
table generated from the dictionary rather than hand-maintained, so `tests/test_data_dictionary.py`
can be extended to assert the two agree.

### 9.4 `energy_rate_density`: split the physical quantity from the intensity index (decision needed)

The `Throughput.energy_rate_density` field is typed for Chaisson's absolute erg/s/g and has zero
occurrences; the registry name of the same spelling has 35 occurrences, all [0,1] intensity indices.
One name cannot carry a nine-orders-of-magnitude absolute scale and a normalised index. Proposal:
keep `energy_rate_density` for Chaisson on `Throughput`, and add a distinct registry name for what the
corpus actually authored, so the 35 existing entries can be renamed mechanically:

```diff
 CANONICAL_STATE_VARIABLE_NAMES: set[str] = {
     ...
     "energy_rate_density",
+    "throughput_intensity_index",   # normalised [0,1]; NOT Chaisson Phi_m
     ...
 }
```

The alternative — declare the registry name to *mean* the index and rename the `Throughput` field —
is cheaper in card edits but throws away the schema's only absolute cross-era physical scale. **User
decision.**

### 9.5 `marginal_benefit_of_complexity` must be able to go negative (decision needed)

Tainter's measure is a derivative whose sign is the diagnostic; all 24 corpus entries are positive
values on a [0,1] index, so no card can express "returns have gone negative" except in prose. Once
9.3 lands with `("signed_score", None, None)` the schema permits the sign, but the 24 existing values
still mean something else and would need re-authoring against a zero-centred scale. That is a card
edit in a paused corpus, hence a decision rather than a patch. Same shape, smaller blast radius:
`identity_composition` (§7) needs its value typed as a three-component simplex, which would reject
the one card that currently uses it.

### 9.6 Two small type inconsistencies (mechanical)

`command_function_density` is the only Sassen Place-extra typed as a bare `float` while its five
siblings are `Float01`, and its coining source gives it the range [0.0, 1.0]:

```diff
-    command_function_density: Optional[float] = None
+    command_function_density: Optional[Float01] = None
```

`black_box_depth` is `Optional[int]` with no lower bound though it is a nesting depth:

```diff
-    black_box_depth: Optional[int] = None
+    black_box_depth: Optional[Annotated[int, Field(ge=0)]] = None
```

Neither rejects any current card value.

### 9.7 `psi` and `triple_alignment_flag` are blocked on a missing field (decision needed)

Both firing rules are stated relative to a polity's historical PSI peak, and no model has a field for
it; the two briefs also disagree on the multiplier (Turchin 0.75, Perez 0.60), and
`triple_alignment_flag`'s name promises three conjuncts where its formula has two. None of the three
names is authored on any card, so nothing breaks today — but they cannot be authored until a
`polity_peak` (or a rolling-median baseline) field exists, one multiplier is chosen, and the third leg
is either written into the predicate or the flag is renamed. Recommend blocking authoring of all
three until the plan records the decision.
