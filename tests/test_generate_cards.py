"""Tests for the Gemma card-generation harness (`scripts/generate_cards.py`).

Every test drives the generator through an injected fake model — no live
Cloudflare calls. The point of these tests is the validation gates: each one
proves that a specific class of bad model output is caught and turned into
actionable retry feedback, and that a good one round-trips into a
schema-valid card file.
"""

from __future__ import annotations

import sys
import textwrap
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))
sys.path.insert(0, str(REPO_ROOT / "src"))

import generate_cards as G  # noqa: E402


# --------------------------------------------------------------------------- #
# Fixtures: a minimal but complete card, emitted stage by stage                #
# --------------------------------------------------------------------------- #

CORE_YAML = """\
id: machine:test-polity-1400
name: Test Polity (1400)
lifecycle_status: proposed
class_card: true
wave_source: test-wave
canon_flag: '[CANON]'
confidence: 0.7
is_place: false
is_path: false
machine_type: corporeal
substrate:
  - corporeal
  - social
plasticity: rigid
has_interiority: true
actant_type: organization
parent_machine: MM
phase_in_parent: dawn
world_machine_phase: dawn
pace_layer: governance
regime: complicated
machine_lifespan: 400
motor: pull
t_active_start: 1400
t_active_end: 1600
sources:
  - author: Test Author
    work: A Real-Looking Work
    year: 1999
    confidence_class: Medium
    confidence: 0.7
"""

FLOWS_YAML = """\
inputs:
  - name: tribute grain
    flow_type: matter
    commodity: grain
    canon_flag: '[CANON]'
    confidence: 0.6
    sources:
      - author: Test Author
        work: A Real-Looking Work
        year: 1999
outputs:
  - name: administrative order
    flow_type: information
    canon_flag: '[CANON]'
    confidence: 0.6
    sources:
      - author: Test Author
        work: A Real-Looking Work
        year: 1999
"""

COUPLINGS_YAML = """\
couplings:
  - id: coupling:test-to-mali
    target_id: machine:mali-empire-mansa-musa-1312
    kind: rival_of
    strength: 0.5
    canon_flag: '[CANON]'
    confidence: 0.6
    wave_source: test-wave
cross_era_couplings: []
"""

STATE_YAML = """\
state_variables:
  - name: legibility_coverage
    value: 0.3
    normalization_range: [0.0, 1.0]
    canon_flag: '[CANON]'
    confidence: 0.6
    sources:
      - author: Test Author
        work: A Real-Looking Work
        year: 1999
    wave_source: test-wave
"""

INSTANCES_YAML = """\
notable_instances:
  - name: A Named Ruler
    t_active_start: 1400
    t_active_end: 1430
    notes: test
"""

# NOTE: `|-` (literal), not `>-`. A folded scalar welds "## Tensions" onto the
# first "- kind:" line — the exact corruption the first live batch shipped.
DESCRIPTION_YAML = """\
description: |-
  A test polity used to exercise the generation harness end to end.

  ## Tensions
  - kind: legitimacy_debt
    counterparty: machine:mali-empire-mansa-musa-1312
    claim: The polity draws legitimacy from a rival it undermines.
    rupture_signal: A surviving charter citing the rival's authority after 1500.
    phase: loading
  - kind: coupling_divergence
    counterparty: machine:mali-empire-mansa-musa-1312
    claim: The rivalry's founding premise no longer matches the trade flows.
    rupture_signal: Documented rerouting of the caravan circuit away from the capital.
    phase: latent
"""

GOOD_STAGES = {
    "core": CORE_YAML,
    "flows": FLOWS_YAML,
    "couplings": COUPLINGS_YAML,
    "state": STATE_YAML,
    "instances": INSTANCES_YAML,
    "description": DESCRIPTION_YAML,
}


def make_fake_model(responses: dict[str, list[str]]):
    """Fake model: per-stage queue of canned responses; records the calls."""
    calls: list[tuple[str, int, str | None]] = []
    counters: dict[str, int] = {}

    def fake(stage: str, prompt: str, *, retry_note: str | None = None) -> str:
        n = counters.get(stage, 0)
        counters[stage] = n + 1
        calls.append((stage, n, retry_note))
        queue = responses.get(stage) or [GOOD_STAGES[stage]]
        return queue[min(n, len(queue) - 1)]

    fake.calls = calls  # type: ignore[attr-defined]
    return fake


@pytest.fixture
def seed() -> G.Seed:
    return G.Seed("test-polity-1400", "Test Polity (1400)", "MM", "a test seed")


@pytest.fixture
def catalog() -> G.CardCatalog:
    return G.CardCatalog(
        by_id={
            "machine:mali-empire-mansa-musa-1312": "MM",
            "machine:wikipedia-2001": "DM",
            "machine:llm-inference-platform-class": "LM",
        }
    )


# --------------------------------------------------------------------------- #
# G1 — YAML parses                                                            #
# --------------------------------------------------------------------------- #


def test_gate_yaml_rejects_empty():
    assert not G.gate_yaml_parses("").ok
    assert not G.gate_yaml_parses("   ").ok


def test_gate_yaml_rejects_malformed():
    r = G.gate_yaml_parses("id: [unclosed\nname: x")
    assert not r.ok
    assert "YAML did not parse" in r.error


def test_gate_yaml_rejects_non_mapping():
    r = G.gate_yaml_parses("- just\n- a\n- list")
    assert not r.ok
    assert "mapping" in r.error


def test_gate_yaml_accepts_mapping():
    r = G.gate_yaml_parses("id: x\nname: y")
    assert r.ok and r.value == {"id": "x", "name": "y"}


# --------------------------------------------------------------------------- #
# G2 — only the stage's own keys (schema is extra="forbid")                    #
# --------------------------------------------------------------------------- #


def test_gate_keys_rejects_invented_field():
    r = G.gate_keys_allowed({"inputs": [1], "outputs": [1], "vibe_score": 0.9}, "flows")
    assert not r.ok
    assert "vibe_score" in r.error


def test_gate_keys_rejects_field_from_another_stage():
    r = G.gate_keys_allowed({"inputs": [1], "outputs": [1], "couplings": []}, "flows")
    assert not r.ok
    assert "couplings" in r.error


def test_gate_keys_rejects_missing_required():
    r = G.gate_keys_allowed({"inputs": [1]}, "flows")
    assert not r.ok
    assert "outputs" in r.error


def test_gate_keys_accepts_exact_stage_keys():
    assert G.gate_keys_allowed({"inputs": [1], "outputs": [1]}, "flows").ok


# --------------------------------------------------------------------------- #
# G3 — sub-model validation (P15 / P29 / registry)                            #
# --------------------------------------------------------------------------- #


def test_gate_submodels_rejects_invented_commodity_p15():
    d = yaml.safe_load(FLOWS_YAML)
    d["inputs"][0]["commodity"] = "kola_nut"  # not in the closed Smil enum
    r = G.gate_submodels_validate(d)
    assert not r.ok
    assert "inputs[0]" in r.error


def test_gate_submodels_rejects_succession_type_as_cross_era_kind_p29():
    d = {
        "cross_era_couplings": [
            {
                "id": "x",
                "target_id": "machine:wikipedia-2001",
                "kind": "substitution",  # SuccessionType, not CrossEraCouplingKind
                "path_type": "semiotic",
                "temporal_window": [1400, None],
                "strength": 0.5,
                "confidence": 0.6,
                "canon_flag": "[CANON]",
                "wave_source": "w",
            }
        ]
    }
    r = G.gate_submodels_validate(d)
    assert not r.ok
    assert "P29" in r.error


def test_gate_submodels_rejects_off_registry_state_variable():
    d = yaml.safe_load(STATE_YAML)
    d["state_variables"][0]["name"] = "imperial_vibes_index"
    r = G.gate_submodels_validate(d)
    assert not r.ok
    assert "state_variables[0]" in r.error


def test_gate_submodels_rewrites_registry_alias():
    d = yaml.safe_load(STATE_YAML)
    d["state_variables"][0]["name"] = "legibility"  # alias -> legibility_coverage
    assert G.gate_submodels_validate(d).ok


def test_gate_submodels_rejects_low_confidence_canon_cross_era():
    d = {
        "cross_era_couplings": [
            {
                "id": "x",
                "target_id": "machine:wikipedia-2001",
                "kind": "substrate_provision",
                "path_type": "semiotic",
                "temporal_window": [1400, None],
                "strength": 0.5,
                "confidence": 0.3,  # < 0.5 requires [EXTRAP]
                "canon_flag": "[CANON]",
                "wave_source": "w",
            }
        ]
    }
    assert not G.gate_submodels_validate(d).ok


def test_gate_submodels_accepts_good_fragments():
    for frag in (FLOWS_YAML, COUPLINGS_YAML, STATE_YAML, CORE_YAML):
        assert G.gate_submodels_validate(yaml.safe_load(frag)).ok


# --------------------------------------------------------------------------- #
# G6 — coupling targets resolve to real card ids in the right era             #
# --------------------------------------------------------------------------- #


def test_gate_targets_rejects_invented_card_id(catalog):
    d = {"couplings": [{"target_id": "machine:atlantis-thalassocracy-9999"}]}
    r = G.gate_targets_resolve(d, catalog, "MM")
    assert not r.ok
    assert "not an on-disk card id" in r.error


def test_gate_targets_rejects_intra_era_coupling_to_other_era(catalog):
    d = {"couplings": [{"target_id": "machine:wikipedia-2001"}]}  # DM
    r = G.gate_targets_resolve(d, catalog, "MM")
    assert not r.ok
    assert "INTRA-era" in r.error


def test_gate_targets_rejects_same_era_cross_era_coupling(catalog):
    d = {"cross_era_couplings": [{"target_id": "machine:mali-empire-mansa-musa-1312"}]}
    r = G.gate_targets_resolve(d, catalog, "MM")
    assert not r.ok
    assert "DIFFERENT era" in r.error


def test_gate_arrow_of_time_rejects_coupling_predating_target(catalog):
    """The real defect the ingest pipeline caught on kingdom-of-kongo-1390."""
    catalog.t_start["machine:wikipedia-2001"] = 2001
    d = {
        "cross_era_couplings": [
            {"target_id": "machine:wikipedia-2001", "temporal_window": [2000, None]}
        ]
    }
    r = G.gate_arrow_of_time(d, catalog, 1390)
    assert not r.ok
    assert "starts 2001" in r.error and "§8.1(a)" in r.error


def test_gate_arrow_of_time_rejects_coupling_predating_own_card(catalog):
    catalog.t_start["machine:mali-empire-mansa-musa-1312"] = 1312
    d = {
        "couplings": [
            {"target_id": "machine:mali-empire-mansa-musa-1312",
             "temporal_window": [1400, None]}
        ]
    }
    r = G.gate_arrow_of_time(d, catalog, 1493)
    assert not r.ok
    assert "this card starts 1493" in r.error


def test_gate_arrow_of_time_accepts_valid_window(catalog):
    catalog.t_start["machine:mali-empire-mansa-musa-1312"] = 1312
    d = {
        "couplings": [
            {"target_id": "machine:mali-empire-mansa-musa-1312",
             "temporal_window": [1493, 1591]}
        ]
    }
    assert G.gate_arrow_of_time(d, catalog, 1493).ok


def test_gate_arrow_of_time_tolerates_unknown_target_and_missing_window(catalog):
    """An unknown target contributes no floor; a missing window is skipped."""
    d = {
        "couplings": [
            # target unknown -> only this card's own start (1493) constrains it
            {"target_id": "machine:not-in-catalog", "temporal_window": [1500, None]},
            {"target_id": "machine:mali-empire-mansa-musa-1312"},  # no window
        ]
    }
    assert G.gate_arrow_of_time(d, catalog, 1493).ok


def test_gate_arrow_of_time_still_checks_own_start_for_unknown_target(catalog):
    d = {
        "couplings": [
            {"target_id": "machine:not-in-catalog", "temporal_window": [1200, None]}
        ]
    }
    assert not G.gate_arrow_of_time(d, catalog, 1493).ok


def test_gate_arrow_of_time_noop_without_any_start_info(catalog):
    d = {"couplings": [{"target_id": "machine:unknown", "temporal_window": [1, None]}]}
    assert G.gate_arrow_of_time(d, catalog, None).ok


def test_catalog_records_t_active_start():
    cat = G.CardCatalog.load()
    assert cat.start_of("machine:mali-empire-mansa-musa-1312") == 1312
    assert cat.start_of("machine:nonexistent") is None


def test_gate_targets_accepts_valid_mix(catalog):
    d = {
        "couplings": [{"target_id": "machine:mali-empire-mansa-musa-1312"}],
        "cross_era_couplings": [{"target_id": "machine:wikipedia-2001"}],
    }
    assert G.gate_targets_resolve(d, catalog, "MM").ok


# --------------------------------------------------------------------------- #
# G7 — the §B.14 Tensions section                                             #
# --------------------------------------------------------------------------- #


def test_gate_tensions_rejects_missing_heading():
    r = G.gate_tensions("Just some prose about a polity.")
    assert not r.ok
    assert "## Tensions" in r.error


def test_gate_tensions_rejects_invented_kind():
    r = G.gate_tensions(
        "## Tensions\n- kind: vibe_collapse\n  claim: x\n  rupture_signal: y\n"
    )
    assert not r.ok
    assert "closed enum" in r.error


def test_gate_tensions_rejects_single_item():
    r = G.gate_tensions(
        "## Tensions\n- kind: legitimacy_debt\n  claim: x\n  rupture_signal: y\n"
    )
    assert not r.ok
    assert "requires 2-4" in r.error


def test_gate_tensions_rejects_item_missing_rupture_signal():
    r = G.gate_tensions(
        "## Tensions\n"
        "- kind: legitimacy_debt\n  claim: a\n  rupture_signal: obs\n"
        "- kind: coupling_divergence\n  claim: b\n"  # no rupture_signal
    )
    assert not r.ok


def test_gate_tensions_accepts_two_complete_items():
    d = yaml.safe_load(DESCRIPTION_YAML)
    r = G.gate_tensions(d["description"])
    assert r.ok and r.value == 2


def test_gate_tensions_rejects_heading_welded_to_first_item():
    """The folded-scalar corruption the first live batch shipped."""
    r = G.gate_tensions(
        "prose.\n## Tensions - kind: legitimacy_debt\n  claim: a\n"
        "  rupture_signal: b\n- kind: coupling_divergence\n  claim: c\n"
        "  rupture_signal: d\n"
    )
    assert not r.ok
    assert "own line" in r.error


# --------------------------------------------------------------------------- #
# Folded-scalar layout repair                                                 #
# --------------------------------------------------------------------------- #


def test_normalize_splits_heading_from_first_item():
    out = G.normalize_tensions_layout(
        "prose here.\n## Tensions - kind: legitimacy_debt\n  claim: a\n"
        "  rupture_signal: b\n"
    )
    assert "## Tensions\n- kind: legitimacy_debt" in out


def test_normalize_splits_welded_subsequent_items():
    out = G.normalize_tensions_layout(
        "## Tensions\n- kind: legitimacy_debt\n  claim: a\n  rupture_signal: b\n"
        "  phase: loading - kind: heretic_incubation\n  claim: c\n"
    )
    assert out.count("\n- kind:") == 2


def test_normalize_leaves_prose_above_heading_untouched():
    prose = "Founded 1493 by Askia Muhammad I. Ended 1591.\n"
    out = G.normalize_tensions_layout(prose + "## Tensions - kind: legitimacy_debt\n")
    assert out.startswith(prose)


def test_normalize_is_idempotent():
    src = yaml.safe_load(DESCRIPTION_YAML)["description"]
    once = G.normalize_tensions_layout(src)
    assert G.normalize_tensions_layout(once) == once


def test_normalize_noop_without_heading():
    s = "Just prose, no tensions section at all."
    assert G.normalize_tensions_layout(s) == s


def test_normalized_folded_description_passes_the_gate():
    """End to end: what a folded scalar produces must survive repair."""
    folded = (
        "Prose about the polity. ## Tensions - kind: legitimacy_debt "
        "counterparty: machine:x claim: The claim sentence. "
        "rupture_signal: An observable event. phase: loading "
        "- kind: coupling_divergence counterparty: machine:y "
        "claim: Another claim. rupture_signal: Another observable. phase: latent"
    )
    assert G.gate_tensions(G.normalize_tensions_layout(folded)).ok


def test_dump_card_writes_description_as_literal_block():
    d = {
        "id": "machine:x",
        "name": "X",
        "description": "line one\n## Tensions\n- kind: legitimacy_debt\n",
    }
    text = G._dump_card(d)
    assert "description: |" in text
    # and it must round-trip with the newlines intact
    assert "## Tensions\n- kind:" in yaml.safe_load(text)["description"]


# --------------------------------------------------------------------------- #
# Response cleaning                                                            #
# --------------------------------------------------------------------------- #


def test_fence_strip_removes_markdown_fence():
    assert G._fence_strip("Here you go:\n```yaml\nid: x\n```\nHope that helps!") == "id: x"


def test_fence_strip_removes_bare_preamble():
    assert G._fence_strip("Sure, here is the fragment.\nid: x\nname: y") == "id: x\nname: y"


def test_fence_strip_passes_clean_yaml():
    assert G._fence_strip("id: x\nname: y") == "id: x\nname: y"


# --------------------------------------------------------------------------- #
# Exemplar slicing                                                            #
# --------------------------------------------------------------------------- #


def test_extract_top_level_blocks_picks_only_wanted_keys():
    raw = textwrap.dedent("""\
        id: machine:a
        name: A
        inputs:
          - name: x
            flow_type: matter
        outputs:
          - name: y
        regime: complicated
        """)
    out = G.extract_top_level_blocks(raw, ["inputs", "outputs"])
    assert "inputs:" in out and "outputs:" in out
    assert "regime:" not in out and "id: machine:a" not in out
    assert "flow_type: matter" in out  # nested content preserved


def test_extract_top_level_blocks_keeps_comment_header():
    raw = "# ---- section ----\ninputs:\n  - name: x\nregime: complicated\n"
    out = G.extract_top_level_blocks(raw, ["inputs"])
    assert out.startswith("# ---- section ----")


def test_stage_slices_of_real_exemplar_are_nonempty_and_bounded():
    """Every stage must get a real template, and none may blow the budget."""
    raw = G.DEFAULT_EXEMPLAR.read_text(encoding="utf-8")
    for stage in G.STAGE_ORDER:
        if stage == "description":
            continue
        sl = G.extract_top_level_blocks(raw, G.STAGE_KEYS[stage])
        assert sl.strip(), f"empty exemplar slice for stage {stage}"
        # ~3.6 chars/token; keep each slice under the completion budget so a
        # model mirroring it can finish inside MAX_TOKENS.
        assert len(sl) / 3.6 < G.MAX_TOKENS, f"exemplar slice too large for {stage}"


# --------------------------------------------------------------------------- #
# run_stage — retry-with-error-feedback                                        #
# --------------------------------------------------------------------------- #


def test_run_stage_retries_with_error_feedback_then_succeeds(seed, catalog):
    fake = make_fake_model({"flows": ["not: [valid yaml", FLOWS_YAML]})
    out = G.run_stage(
        "flows", seed, exemplar_slice="", catalog=catalog, assembled={},
        model_call=fake, log=lambda _m: None,
    )
    assert out.ok and out.attempts == 2
    # the second call must carry the first failure as feedback
    assert fake.calls[1][2] is not None
    assert "YAML did not parse" in fake.calls[1][2]


def test_run_stage_gives_up_after_max_retries(seed, catalog):
    fake = make_fake_model({"flows": ["nonsense: ["]})
    out = G.run_stage(
        "flows", seed, exemplar_slice="", catalog=catalog, assembled={},
        model_call=fake, log=lambda _m: None,
    )
    assert not out.ok
    assert out.attempts == 1 + G.MAX_RETRIES_PER_STAGE


def test_run_stage_feedback_names_the_invented_enum(seed, catalog):
    bad = FLOWS_YAML.replace("commodity: grain", "commodity: kola_nut")
    fake = make_fake_model({"flows": [bad, FLOWS_YAML]})
    out = G.run_stage(
        "flows", seed, exemplar_slice="", catalog=catalog, assembled={},
        model_call=fake, log=lambda _m: None,
    )
    assert out.ok
    assert "kola_nut" in fake.calls[1][2]


# --------------------------------------------------------------------------- #
# generate_card — end to end with a fake model                                 #
# --------------------------------------------------------------------------- #


def test_generate_card_end_to_end_writes_valid_card(tmp_path, seed, catalog, monkeypatch):
    monkeypatch.setattr(G, "CARDS_DIR", tmp_path)
    monkeypatch.setattr(G.Seed, "path", property(lambda s: tmp_path / f"{s.slug}.yaml"))

    out = G.generate_card(
        seed, catalog=catalog, model_call=make_fake_model({}),
        collection=None, log=lambda _m: None,
    )
    assert out.status == "written", out.detail
    assert out.path is not None and out.path.exists()

    d = yaml.safe_load(out.path.read_text(encoding="utf-8"))
    from prime_radiant import Machine

    card = Machine(**d)  # the written file must be schema-valid
    assert card.id == "machine:test-polity-1400"
    assert card.parent_machine.value == "MM"
    assert "## Tensions" in card.description


def test_generate_card_never_overwrites_existing(tmp_path, seed, catalog, monkeypatch):
    monkeypatch.setattr(G, "CARDS_DIR", tmp_path)
    monkeypatch.setattr(G.Seed, "path", property(lambda s: tmp_path / f"{s.slug}.yaml"))
    target = tmp_path / f"{seed.slug}.yaml"
    target.write_text("id: precious-existing-card\n", encoding="utf-8")

    fake = make_fake_model({})
    out = G.generate_card(
        seed, catalog=catalog, model_call=fake, collection=None, log=lambda _m: None,
    )
    assert out.status == "skipped-exists"
    assert target.read_text(encoding="utf-8") == "id: precious-existing-card\n"
    assert fake.calls == []  # and it must not have burned any model calls


def test_generate_card_dry_run_writes_nothing(tmp_path, seed, catalog, monkeypatch):
    monkeypatch.setattr(G, "CARDS_DIR", tmp_path)
    monkeypatch.setattr(G.Seed, "path", property(lambda s: tmp_path / f"{s.slug}.yaml"))

    out = G.generate_card(
        seed, catalog=catalog, model_call=make_fake_model({}),
        dry_run=True, collection=None, log=lambda _m: None,
    )
    assert out.status == "dry-run"
    assert not (tmp_path / f"{seed.slug}.yaml").exists()


def test_generate_card_optional_stage_failure_is_not_fatal(
    tmp_path, seed, catalog, monkeypatch
):
    """`instances` is all-optional schema-wise: losing it degrades, not kills."""
    monkeypatch.setattr(G, "CARDS_DIR", tmp_path)
    monkeypatch.setattr(G.Seed, "path", property(lambda s: tmp_path / f"{s.slug}.yaml"))

    out = G.generate_card(
        seed, catalog=catalog,
        model_call=make_fake_model({"instances": ["not valid ["]}),
        collection=None, log=lambda _m: None,
    )
    assert out.status == "written"
    d = yaml.safe_load(out.path.read_text(encoding="utf-8"))
    assert "notable_instances" not in d


def test_generate_card_required_stage_failure_is_fatal(
    tmp_path, seed, catalog, monkeypatch
):
    monkeypatch.setattr(G, "CARDS_DIR", tmp_path)
    monkeypatch.setattr(G.Seed, "path", property(lambda s: tmp_path / f"{s.slug}.yaml"))

    out = G.generate_card(
        seed, catalog=catalog,
        model_call=make_fake_model({"state": ["still not valid ["]}),
        collection=None, log=lambda _m: None,
    )
    assert out.status == "fail-stage-state"
    assert not (tmp_path / f"{seed.slug}.yaml").exists()


def test_generate_card_rejects_hallucinated_coupling_target(
    tmp_path, seed, catalog, monkeypatch
):
    monkeypatch.setattr(G, "CARDS_DIR", tmp_path)
    monkeypatch.setattr(G.Seed, "path", property(lambda s: tmp_path / f"{s.slug}.yaml"))
    bad = COUPLINGS_YAML.replace(
        "machine:mali-empire-mansa-musa-1312", "machine:invented-empire-1234"
    )
    out = G.generate_card(
        seed, catalog=catalog, model_call=make_fake_model({"couplings": [bad]}),
        collection=None, log=lambda _m: None,
    )
    assert out.status == "fail-stage-couplings"
    assert "invented-empire-1234" in out.detail


# --------------------------------------------------------------------------- #
# Catalog                                                                      #
# --------------------------------------------------------------------------- #


def test_catalog_indexes_real_cards_by_era():
    cat = G.CardCatalog.load()
    assert len(cat.by_id) > 250
    assert cat.era_of("machine:mali-empire-mansa-musa-1312") == "MM"
    assert cat.era_of("machine:wikipedia-2001") == "DM"
    assert cat.era_of("machine:nonexistent") is None
    assert set(cat.by_id.values()) == {"MM", "DM", "LM"}


def test_roster_seeds_are_well_formed():
    for s in G.SEEDS:
        assert s.card_id == f"machine:{s.slug}"
        assert s.era in ("MM", "DM", "LM")
        assert s.hint
