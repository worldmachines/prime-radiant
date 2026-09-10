"""The style-preserving citation editor: block, flow, nested-in-flow, folded
scalars, both list indents — and the proof that nothing else changed."""

from __future__ import annotations

import warnings

import pytest
import yaml

from prime_radiant import Machine, MachineCardWarning
from prime_radiant.provenance.yaml_edit import (
    apply_insertions,
    find_citation_nodes,
    find_state_variable_nodes,
    insert_fields,
    only_added_keys,
    render_scalar,
    replace_scalar,
)

from .conftest import FIXTURES

SHA = "c" * 64
FIELDS = {"url": "https://en.wikipedia.org/wiki/Grand_Canal_(China)", "oldid": 1234,
          "retrieved": "2026-09-08", "snapshot_sha256": SHA}

MIXED = """# comment above
sources:
- author: "Wikipedia"
  work: Methodism   # trailing comment
  wiki_path: en.wikipedia.org/wiki/Methodism
  notes: >
    a folded
    note
- {author: "Wikipedia contributors", work: "Pellagra", year: 2026}
- {author: "X", work: "Y", }
state_variables:
  - {name: x, value: 0.5, sources: [{author: A, work: B}, {author: C, work: D}], wave_source: w}
  - name: y
    sources:
      - author: E
        work: "F: with colon"
    wave_source: w
"""


def test_find_citation_nodes_reports_style_and_path():
    nodes = find_citation_nodes(MIXED)
    assert [(n.flow, n.path) for n in nodes] == [
        (False, ("sources", 0)), (True, ("sources", 1)), (True, ("sources", 2)),
        (True, ("state_variables", 0, "sources", 0)), (True, ("state_variables", 0, "sources", 1)),
        (False, ("state_variables", 1, "sources", 0)),
    ]
    assert nodes[0].indent == 2 and nodes[-1].indent == 8
    assert nodes[0].data["wiki_path"] == "en.wikipedia.org/wiki/Methodism"
    assert nodes[1].data == {"author": "Wikipedia contributors", "work": "Pellagra", "year": "2026"}


def test_insert_preserves_each_style():
    nodes = find_citation_nodes(MIXED)
    out = apply_insertions(MIXED, [(n, FIELDS) for n in nodes])
    lines = out.splitlines()
    # block citation: new lines after the folded scalar, at the key column, comment untouched
    assert "  work: Methodism   # trailing comment" in lines
    i = lines.index("    note")
    assert lines[i + 1:i + 5] == [
        f'  url: "{FIELDS["url"]}"', "  oldid: 1234", '  retrieved: "2026-09-08"',
        f'  snapshot_sha256: "{SHA}"']
    # flow citation: appended inside the braces
    assert ('- {author: "Wikipedia contributors", work: "Pellagra", year: 2026, '
            f'url: "{FIELDS["url"]}", oldid: 1234, retrieved: "2026-09-08", snapshot_sha256: "{SHA}"}}') in lines
    # flow with trailing comma: no double comma
    assert ", , " not in out and '- {author: "X", work: "Y", url:' in out
    # nested inside a flow state variable line
    assert "sources: [{author: A, work: B, url:" in out and "{author: C, work: D, url:" in out
    # 6-space nested block list
    j = lines.index('        work: "F: with colon"')
    assert lines[j + 1] == f'        url: "{FIELDS["url"]}"'
    # everything else is byte-identical: parse-level check
    assert only_added_keys(yaml.safe_load(MIXED), yaml.safe_load(out)) == []
    assert out.startswith("# comment above\n")


def test_insert_skips_existing_keys_and_none_values():
    text = 'sources:\n- {author: A, work: B, oldid: 9}\n'
    node = find_citation_nodes(text)[0]
    out = insert_fields(text, node, {"oldid": 10, "url": None, "retrieved": "2026-09-08"})
    assert out == 'sources:\n- {author: A, work: B, oldid: 9, retrieved: "2026-09-08"}\n'
    assert insert_fields(text, node, {"oldid": 10}) == text


def test_insert_block_at_end_of_file_without_newline():
    text = "sources:\n- author: A\n  work: B"
    node = find_citation_nodes(text)[0]
    out = insert_fields(text, node, {"oldid": 1})
    assert out == "sources:\n- author: A\n  work: B\n  oldid: 1\n"
    assert yaml.safe_load(out)["sources"][0]["oldid"] == 1


def test_render_scalar_quotes_and_escapes():
    assert render_scalar(12) == "12"
    assert render_scalar('a "q" \\ b') == '"a \\"q\\" \\\\ b"'
    assert yaml.safe_load(render_scalar('a "q" \\ b')) == 'a "q" \\ b'
    assert render_scalar(None) == "null"
    # a newline inside the value survives verbatim rather than re-folding
    assert yaml.safe_load(render_scalar("a\nb\tc")) == "a\nb\tc"


# --------------------------------------------------------------------------- #
# The generic mapping editor (§9.2 unit → note migration is the second caller) #
# --------------------------------------------------------------------------- #

SV = """state_variables:
  - name: legibility_coverage
    value: 0.5
    unit: "normalized index -- deliberately LOW, see the
      trailing clause"
    canon_flag: "[CANON]"
    sources:
      - author: A
        work: B
    wave_source: w
phase_snapshots:
  - state_variables:
      - {name: eci, value: 1.0, unit: "sigma against the 1990 cohort", canon_flag: "[CANON]", sources: [{author: A, work: B}], wave_source: w}
"""


def test_find_state_variable_nodes_covers_card_and_snapshot_levels():
    nodes = find_state_variable_nodes(SV)
    assert [(n.flow, n.path) for n in nodes] == [
        (False, ("state_variables", 0)),
        (True, ("phase_snapshots", 0, "state_variables", 0)),
    ]
    # the entry's own sources are NOT returned separately: a matched mapping is
    # not descended into.
    assert nodes[0].data["name"] == "legibility_coverage"
    assert "unit" in nodes[0].value_spans and "sources" not in nodes[0].value_spans


def test_replace_scalar_and_insert_after_key():
    block, flow = find_state_variable_nodes(SV)
    out = insert_fields(SV, block, {"note": block.data["unit"]}, after="unit")
    out = replace_scalar(out, block, "unit", "fraction")
    lines = out.splitlines()
    i = lines.index("    unit: fraction")
    assert lines[i + 1].startswith('    note: "normalized index -- deliberately LOW')
    assert lines[i + 2] == '    canon_flag: "[CANON]"'
    # the two-line folded scalar became one note line, folded to spaces
    assert yaml.safe_load(out)["state_variables"][0]["note"] == (
        "normalized index -- deliberately LOW, see the trailing clause")

    out2 = insert_fields(SV, flow, {"note": flow.data["unit"]}, after="unit")
    out2 = replace_scalar(out2, flow, "unit", "sigma")
    sv = yaml.safe_load(out2)["phase_snapshots"][0]["state_variables"][0]
    assert (sv["unit"], sv["note"]) == ("sigma", "sigma against the 1990 cohort")
    assert 'unit: sigma, note: "sigma against the 1990 cohort", canon_flag:' in out2


def test_insert_after_missing_key_is_an_error():
    node = find_state_variable_nodes(SV)[0]
    with pytest.raises(KeyError):
        insert_fields(SV, node, {"note": "x"}, after="nope")
    with pytest.raises(KeyError):
        replace_scalar(SV, node, "nope", "x")


def test_only_added_keys_catches_real_changes():
    before = {"sources": [{"author": "A", "work": "B"}], "name": "n", "xs": [1, 2]}
    assert only_added_keys(before, {"sources": [{"author": "A", "work": "B", "oldid": 1}], "name": "n", "xs": [1, 2]}) == []
    assert only_added_keys(before, {"sources": [{"author": "A", "work": "C"}], "name": "n", "xs": [1, 2]}) == ["$.sources[0].work: 'B' → 'C'"]
    assert only_added_keys(before, {"sources": [{"author": "A", "work": "B"}], "name": "n", "xs": [1]}) == ["$.xs: length 2 → 1"]
    assert only_added_keys(before, {"sources": [{"author": "A", "work": "B"}], "name": "n", "xs": [1, 2], "extra": 1}) == ["$.extra: unexpected added key"]
    assert only_added_keys(before, {"sources": [{"author": "A", "work": "B", "notes": "x"}], "name": "n", "xs": [1, 2]}) == ["$.sources[0].notes: unexpected added key"]
    assert only_added_keys(before, {"name": "n", "xs": [1, 2]}) == ["$.sources: removed"]


@pytest.mark.parametrize("name", ["quaker-society-1648.yaml", "napoleonic-code-1804.yaml"])
def test_fixture_cards_edit_and_still_validate(name):
    text = (FIXTURES / "cards" / name).read_text(encoding="utf-8")
    nodes = [n for n in find_citation_nodes(text) if n.data.get("wiki_path")]
    assert nodes, "fixture must contain wiki_path citations"
    out = apply_insertions(text, [(n, FIELDS) for n in nodes])
    assert only_added_keys(yaml.safe_load(text), yaml.safe_load(out)) == []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", MachineCardWarning)
        card = Machine(**yaml.safe_load(out))
    pinned = [s for s in card.sources if s.wiki_path]
    assert pinned and all(s.oldid == 1234 and s.snapshot_sha256 == SHA for s in pinned)
    # line count grew by exactly the inserted block lines; nothing else moved
    block_lines = sum(4 for n in nodes if not n.flow)
    assert len(out.splitlines()) == len(text.splitlines()) + block_lines
