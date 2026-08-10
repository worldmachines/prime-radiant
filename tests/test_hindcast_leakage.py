"""The hindcast leak regression suite (plan §10; ``trunk/hindcast.py``).

WS5's first tournament round measured the hole: a ``pivot_year=1963`` cell run
with the digest assembler was shown the subject's 2026 state and cited it,
which is ``opus-prediction-judge.md`` §2 PF1 — post-pivot leakage, a hard fail.
Every hindcast in the league would have scored 0.0 for a trunk bug.

The load-bearing test here is :func:`test_a_1963_hindcast_never_shows_the_model_1971`:
it drives a real ``ask`` through the real assembler and the real dispatcher and
asserts on **the bytes the model was handed** — the packed system prompt and
every tool response fed back into the conversation. Everything else in this
file is a unit check on one of the pieces that test exercises.
"""

from __future__ import annotations

import json
from pathlib import Path

import duckdb
import pytest

from prime_radiant.reasoning.adapter import FakeAdapter, final_turn, tool_turn
from prime_radiant.tools.dispatcher import ToolContext, dispatch
from prime_radiant.trunk.api import ask
from prime_radiant.trunk.context import DigestContextAssembler
from prime_radiant.trunk.digest import CardDigest, DigestCoupling
from prime_radiant.trunk.hindcast import (
    HindcastPolicy,
    HindcastRedactor,
    build_policy,
    filter_digests,
)

PIVOT = 1963

_FED = "machine:federal-reserve-1913"
_NIXON = "machine:central-bank-fiat-post-nixon-1971"
_CHURCH = "machine:catholic-church"
_MAINFRAME = "machine:mainframe-bureau"
_PACKET = "machine:packet-network"
_JSC_1602 = "machine:joint-stock-co-1602"

#: Strings that exist only after 1963 in the fixture corpus. If any of these
#: reaches the model under a 1963 pivot, the filter has failed.
POST_PIVOT_TELLS = (_NIXON, _PACKET, "Post-Nixon", "packet network", "1971", "1969")


@pytest.fixture
def sandbox(tmp_path, monkeypatch) -> Path:
    monkeypatch.chdir(tmp_path)
    return tmp_path


@pytest.fixture
def straddling_db(seeded_duckdb):
    """The fixture corpus plus two cards that make the pivot bite.

    ``seeded_duckdb`` alone has exactly one post-1963 card and no card whose
    active window *ends* after 1963, so it cannot show either failure mode.
    These two add both: a machine that begins before the pivot and dies after
    it (window clamping), and one that begins after it (outright withholding).
    """
    conn = seeded_duckdb
    for card_id, name, start, end, era in (
        (_MAINFRAME, "mainframe bureau", 1955, 1995, "DM"),
        (_PACKET, "packet network", 1969, None, "DM"),
    ):
        payload = {
            "id": card_id,
            "name": name,
            "t_active_start": start,
            "t_active_end": end,
            "target": f"{name} — a machine for testing.",
        }
        conn.execute(
            """
            INSERT INTO cards (id, name, description, class_or_instance,
              parent_machine, phase_in_parent, t_emerge, t_active_start,
              t_active_end, currency_index, is_currently_active, payload)
            VALUES (?, ?, ?, 'class', ?, 'day', ?, ?, ?, 0.8, TRUE, ?)
            """,
            [
                card_id,
                name,
                f"{name} — a machine for testing.",
                era,
                start,
                start,
                end,
                json.dumps(payload),
            ],
        )
        conn.execute(
            "INSERT INTO nodes (uri, kind, payload) VALUES (?, 'card', NULL)",
            [card_id],
        )
    # A snapshot on the far side of the pivot, for the fetch_snapshot check.
    conn.execute(
        """
        INSERT INTO snapshots (id, card_id, era, phase, year_from, year_to,
                               regime, state)
        VALUES (':snap-packet-dm-1969', ?, 'DM', 'dawn', 1969, NULL,
                'emergence', '{"nodes": 4}')
        """,
        [_PACKET],
    )
    return conn


# --------------------------------------------------------------------------- #
# The predicate                                                                #
# --------------------------------------------------------------------------- #


def _digest(card_id: str, start: int | None, end: int | None = None, **kw) -> CardDigest:
    return CardDigest(id=card_id, active_from=start, active_to=end, **kw)


def test_filter_digests_keeps_only_what_had_begun() -> None:
    kept, report = filter_digests(
        [
            _digest("machine:a", 1900),
            _digest("machine:b", 1963),  # the pivot year itself is visible
            _digest("machine:c", 1964),
            _digest("machine:undated", None),
        ],
        HindcastPolicy(pivot_year=PIVOT),
    )
    assert [d.id for d in kept] == ["machine:a", "machine:b"]
    assert report["cards_dropped"] == 2
    assert report["undated_dropped"] == 1
    assert "machine:c" in report["dropped_sample"]


def test_filter_digests_clamps_a_future_the_pivot_could_not_know() -> None:
    kept, report = filter_digests(
        [_digest("machine:a", 1955, 1995, currency_index=0.8)],
        HindcastPolicy(pivot_year=PIVOT),
    )
    assert kept[0].active_to is None, "an end after the pivot had not happened yet"
    assert kept[0].window == "1955–present"
    assert kept[0].currency_index is None, "currency is computed against ref_year"
    assert report["windows_clamped"] == 1


def test_filter_digests_drops_couplings_to_the_invisible() -> None:
    kept, _ = filter_digests(
        [
            _digest(
                "machine:a",
                1900,
                couplings=[
                    DigestCoupling(target_id="machine:b"),
                    DigestCoupling(target_id="machine:c"),
                ],
            ),
            _digest("machine:b", 1910),
            _digest("machine:c", 1990),
        ],
        HindcastPolicy(pivot_year=PIVOT),
    )
    assert [c.target_id for c in kept[0].couplings] == ["machine:b"]


def test_a_year_in_a_card_name_is_masked() -> None:
    """The leak the first live 1963 run surfaced.

    ``Bell System / AT&T (1876–1984)`` handed the model the year of the
    breakup in the one field no column clamp reaches — the name string.
    """
    kept, report = filter_digests(
        [
            _digest("machine:bell", 1876, 1984, name="Bell System / AT&T (1876–1984)"),
        ],
        HindcastPolicy(pivot_year=PIVOT),
    )
    assert "1984" not in kept[0].name
    assert "1876" in kept[0].name, "a date the pivot year could know survives"
    assert report["years_masked_in_text"] == 1


def test_a_year_in_the_index_function_line_is_masked() -> None:
    """``function`` is the card's own 2026 prose, and the index renders it."""
    kept, _ = filter_digests(
        [_digest("machine:a", 1900, function="Ran the wires until deregulation in 1984.")],
        HindcastPolicy(pivot_year=PIVOT),
    )
    assert "1984" not in kept[0].function
    assert "withheld" in kept[0].function


@pytest.mark.parametrize(
    ("text", "expect_masked"),
    [
        ("founded 1876, broken up 1984", ["1984"]),
        ("no years here", []),
        ("1963 is the pivot itself", []),
        ("a throughput of 19840 units", []),  # five digits: not a year
    ],
)
def test_year_masking_is_narrow(text, expect_masked) -> None:
    from prime_radiant.trunk.hindcast import mask_post_pivot_years

    masked, count = mask_post_pivot_years(text, PIVOT)
    assert count == len(expect_masked)
    for year in expect_masked:
        assert year not in masked


def test_undated_cards_survive_when_the_policy_says_so() -> None:
    kept, report = filter_digests(
        [_digest("machine:undated", None)],
        HindcastPolicy(pivot_year=PIVOT, drop_undated=False),
    )
    assert [d.id for d in kept] == ["machine:undated"]
    assert report["undated_dropped"] == 0


def test_build_policy_needs_both_a_year_and_a_head_that_asked() -> None:
    assert build_policy(None, enabled=True) is None
    assert build_policy(PIVOT, enabled=False) is None
    assert build_policy(PIVOT, enabled=True).pivot_year == PIVOT


# --------------------------------------------------------------------------- #
# The tool redactor                                                            #
# --------------------------------------------------------------------------- #


def _dispatch(conn, name: str, args: dict, policy: HindcastPolicy | None = None):
    context = ToolContext(
        duckdb_conn=conn,
        trace_id="t",
        ref_year=policy.pivot_year if policy else 2026,
        redactor=HindcastRedactor(conn, policy) if policy else None,
    )
    return dispatch({"name": name, "arguments": args}, context)


def test_fetch_card_payload_refuses_a_post_pivot_card(straddling_db) -> None:
    policy = HindcastPolicy(pivot_year=PIVOT)
    plain = _dispatch(straddling_db, "fetch_card_payload", {"id": _PACKET})
    assert plain["result"]["name"] == "packet network"

    redacted = _dispatch(straddling_db, "fetch_card_payload", {"id": _PACKET}, policy)
    assert redacted["error"]["code"] == "hindcast_redacted"
    assert "1963" in redacted["error"]["message"]


def test_a_visible_card_keeps_its_past_and_loses_its_future(straddling_db) -> None:
    policy = HindcastPolicy(pivot_year=PIVOT)
    result = _dispatch(
        straddling_db, "fetch_card_payload", {"id": _MAINFRAME}, policy
    )["result"]
    assert result["t_active_start"] == 1955, "the card is still there"
    assert result["t_active_end"] is None, "its death in 1995 had not happened"


def test_a_tool_result_has_its_post_pivot_years_masked(straddling_db) -> None:
    policy = HindcastPolicy(pivot_year=PIVOT)
    straddling_db.execute(
        "UPDATE cards SET name = 'mainframe bureau (1955–1995)' WHERE id = ?",
        [_MAINFRAME],
    )
    result = _dispatch(
        straddling_db, "cards_active_at", {"year": 1960}, policy
    )["result"]
    names = " ".join(str(row.get("name")) for row in result)
    assert "1995" not in names
    assert "1955" in names, "a year the pivot could know survives"


def test_a_dangling_card_reference_is_dropped(straddling_db) -> None:
    """An edge to a card nobody wrote leaks whatever its slug says.

    Observed live at pivot 1963: a coupling target
    ``machine:astrazeneca-pharma-platform-1999`` that resolves to no card.
    We cannot establish it had begun, so under a hindcast it is withheld.
    """
    straddling_db.execute(
        """
        INSERT INTO edges (edge_id, src, dst, predicate, kind, weight, t_from)
        VALUES ('edge-dangling', ?, 'machine:ghost-platform-1999', ':coupledTo',
                'material', 0.9, 1600)
        """,
        [_CHURCH],
    )
    policy = HindcastPolicy(pivot_year=PIVOT)
    plain = _dispatch(straddling_db, "cards_active_at", {"year": 1700})["result"]
    assert "machine:ghost-platform-1999" in json.dumps(plain)

    redacted = _dispatch(
        straddling_db, "cards_active_at", {"year": 1700}, policy
    )["result"]
    assert "machine:ghost-platform-1999" not in json.dumps(redacted)


def test_a_property_uri_is_not_policed(straddling_db) -> None:
    """Only card-shaped ids are gated; ``:motor-pull`` is not a card."""
    policy = HindcastPolicy(pivot_year=PIVOT)
    gate = HindcastRedactor(straddling_db, policy)
    assert gate.card_visible(":motor-pull") is True
    assert gate.card_visible("path:some-walk") is True
    assert gate.card_visible("machine:ghost-platform-1999") is False


def test_an_id_is_never_masked(straddling_db) -> None:
    """Masking a year inside an id would break the citation it carries."""
    policy = HindcastPolicy(pivot_year=1900)
    result = _dispatch(straddling_db, "cards_active_at", {"year": 1700}, policy)["result"]
    assert _JSC_1602 in {row["id"] for row in result}


def test_knowing_your_successor_is_knowing_your_future(straddling_db) -> None:
    """``federal-reserve-1913`` is visible at 1963; its 1971 successor is not."""
    policy = HindcastPolicy(pivot_year=PIVOT)
    plain = _dispatch(straddling_db, "fetch_card_payload", {"id": _FED})["result"]
    assert plain["succeeded_by"] == _NIXON

    redacted = _dispatch(
        straddling_db, "fetch_card_payload", {"id": _FED}, policy
    )["result"]
    assert redacted["succeeded_by"] is None
    assert redacted["currency_index"] is None
    assert redacted["is_currently_active"] is None


def test_cards_active_at_cannot_return_the_future(straddling_db) -> None:
    policy = HindcastPolicy(pivot_year=PIVOT)
    plain = _dispatch(straddling_db, "cards_active_at", {"year": 2020})["result"]
    assert _NIXON in {row["id"] for row in plain}

    redacted = _dispatch(
        straddling_db, "cards_active_at", {"year": 2020}, policy
    )["result"]
    ids = {row["id"] for row in redacted}
    assert _NIXON not in ids and _PACKET not in ids
    assert _CHURCH in ids, "a machine that had begun is still answerable"


def test_fetch_snapshot_after_the_pivot_is_withheld(straddling_db) -> None:
    policy = HindcastPolicy(pivot_year=PIVOT)
    redacted = _dispatch(
        straddling_db, "fetch_snapshot", {"card_id": _PACKET, "year": 2000}, policy
    )
    assert redacted["error"]["code"] == "hindcast_redacted"


def test_query_neighbors_drops_post_pivot_endpoints(straddling_db) -> None:
    policy = HindcastPolicy(pivot_year=PIVOT)
    redacted = _dispatch(
        straddling_db, "query_neighbors", {"card_id": _FED}, policy
    )
    rendered = json.dumps(redacted)
    assert _NIXON not in rendered


def test_citations_are_not_redacted(straddling_db) -> None:
    """``cite_*`` logs a claim about a card the model already named.

    Rewriting one would falsify the trace rather than protect it — and the
    module docstring lists un-gated citation as a documented residual leak, so
    this test pins the documented behaviour rather than an accident.
    """
    policy = HindcastPolicy(pivot_year=PIVOT)
    response = _dispatch(
        straddling_db, "cite_machine", {"id": _PACKET, "year": 1990}, policy
    )
    assert "error" not in response


def test_a_redactor_error_never_kills_a_run(straddling_db) -> None:
    class Exploding(HindcastRedactor):
        def _scrub(self, value):  # type: ignore[override]
            raise RuntimeError("boom")

    context = ToolContext(
        duckdb_conn=straddling_db,
        trace_id="t",
        redactor=Exploding(straddling_db, HindcastPolicy(pivot_year=PIVOT)),
    )
    response = dispatch(
        {"name": "cards_active_at", "arguments": {"year": 1500}}, context
    )
    assert "result" in response


# --------------------------------------------------------------------------- #
# The assembler                                                                #
# --------------------------------------------------------------------------- #


def test_the_digest_assembler_filters_and_says_that_it_did(
    sandbox, straddling_db
) -> None:
    bundle = DigestContextAssembler(char_budget=40_000).assemble(
        "q", None, straddling_db, root=sandbox, hindcast=HindcastPolicy(pivot_year=PIVOT)
    )
    rendered = bundle.render()
    assert _PACKET not in rendered and _NIXON not in rendered
    assert f"HINDCAST — YOU ARE STANDING IN {PIVOT}" in rendered
    assert bundle.sidecar["hindcast"]["cards_dropped"] == 2
    assert _PACKET not in bundle.sidecar["material_index"]["cards"]


def test_without_a_policy_the_assembler_is_unchanged(sandbox, straddling_db) -> None:
    bundle = DigestContextAssembler(char_budget=40_000).assemble(
        "q", None, straddling_db, root=sandbox
    )
    assert _PACKET in bundle.render()
    assert "hindcast" not in bundle.sidecar


# --------------------------------------------------------------------------- #
# End to end — the regression this whole module exists for                     #
# --------------------------------------------------------------------------- #


def _shown_to_the_model(adapter: FakeAdapter) -> str:
    """Everything the *corpus* told the model, across every turn of the run.

    System messages (the packed context) plus every ``role="tool"`` response
    fed back. Assistant turns are excluded on purpose: a model that guesses
    ``machine:packet-network`` and asks for it has not been leaked to — it has
    been refused, and its own guess is echoed back in its own message. What the
    filter owes is that the *answers* carry nothing post-pivot.
    """
    shown = [
        message
        for call in adapter.received
        for message in call["messages"]
        if message.get("role") in ("system", "tool")
    ]
    return json.dumps(shown, ensure_ascii=False, default=str)


def _probe_script() -> FakeAdapter:
    """A run that actively reaches for the future through the tools."""
    return FakeAdapter(
        [
            tool_turn("cards_active_at", {"year": 2020}, call_id="c1"),
            tool_turn("fetch_card_payload", {"id": _PACKET}, call_id="c2"),
            tool_turn("fetch_card_payload", {"id": _FED}, call_id="c3"),
            final_turn("A forecast."),
        ]
    )


def test_a_1963_hindcast_never_shows_the_model_1971(sandbox, straddling_db) -> None:
    """The regression. Nothing dated after 1963 reaches the conversation.

    Asserted over the *whole* conversation — packed system prompt plus every
    tool response fed back — because a filter that cleans the prompt and leaves
    the tools open has closed nothing.
    """
    adapter = _probe_script()
    result = ask(
        f"Standing in {PIVOT}, what becomes of central banking by 2026?",
        head="prediction",
        pivot_year=PIVOT,
        conn=straddling_db,
        adapter=adapter,
        root=sandbox,
        write_trace=False,
    )

    shown = _shown_to_the_model(adapter)
    for tell in POST_PIVOT_TELLS:
        assert tell not in shown, f"post-pivot leak: {tell!r} reached the model"

    # The filter ran, said so, and the run recorded what it withheld.
    block = result.sidecar["hindcast"]
    assert block["pivot_year"] == PIVOT
    assert block["cards_dropped"] == 2
    assert block["tool_redaction"]["payloads_redacted"] >= 1
    assert block["tool_redaction"]["records_dropped"] >= 1


def test_a_refused_fetch_says_it_was_refused(sandbox, straddling_db) -> None:
    """The model must be able to tell "withheld" from "absent".

    A silent empty result would teach it the corpus is thin at the pivot; a
    stated redaction teaches it where the pivot's horizon is. The composer
    prompt leans on that distinction.
    """
    adapter = _probe_script()
    ask(
        "q",
        head="prediction",
        pivot_year=PIVOT,
        conn=straddling_db,
        adapter=adapter,
        root=sandbox,
        write_trace=False,
    )
    shown = _shown_to_the_model(adapter)
    assert "hindcast_redacted" in shown
    assert "has been withheld" in shown


def test_the_same_run_without_a_pivot_sees_everything(sandbox, straddling_db) -> None:
    """The control: the filter is the pivot's doing, not the head's."""
    adapter = _probe_script()
    ask(
        "What becomes of central banking?",
        head="prediction",
        conn=straddling_db,
        adapter=adapter,
        root=sandbox,
        write_trace=False,
    )
    shown = _shown_to_the_model(adapter)
    assert _PACKET in shown and _NIXON in shown


def test_hindcast_can_be_forced_off(sandbox, straddling_db) -> None:
    adapter = _probe_script()
    result = ask(
        "q",
        head="prediction",
        pivot_year=PIVOT,
        hindcast=False,
        conn=straddling_db,
        adapter=adapter,
        root=sandbox,
        write_trace=False,
    )
    assert _PACKET in _shown_to_the_model(adapter)
    assert "hindcast" not in result.sidecar


def test_hindcast_can_be_forced_on_for_another_head(sandbox, straddling_db) -> None:
    """Opt-in for query/story/prophecy — off by default so WS5's recorded
    prophecy runs do not silently change meaning under a re-run."""
    adapter = FakeAdapter(
        [tool_turn("cards_active_at", {"year": 2020}, call_id="c1"), final_turn("ok")]
    )
    default_run = ask(
        "q",
        head="query",
        pivot_year=PIVOT,
        conn=straddling_db,
        adapter=adapter,
        root=sandbox,
        write_trace=False,
    )
    assert "hindcast" not in default_run.sidecar
    assert _PACKET in _shown_to_the_model(adapter)

    adapter = FakeAdapter(
        [tool_turn("cards_active_at", {"year": 2020}, call_id="c1"), final_turn("ok")]
    )
    forced = ask(
        "q",
        head="query",
        pivot_year=PIVOT,
        hindcast=True,
        conn=straddling_db,
        adapter=adapter,
        root=sandbox,
        write_trace=False,
    )
    assert forced.sidecar["hindcast"]["pivot_year"] == PIVOT
    assert _PACKET not in _shown_to_the_model(adapter)


def test_the_tools_now_is_the_pivot_year(sandbox, straddling_db) -> None:
    """``ToolContext.ref_year`` follows the pivot, so "currently" means 1963."""
    captured: list[int] = []
    real_dispatch = dispatch

    def _capture(call, context):
        captured.append(context.ref_year)
        return real_dispatch(call, context)

    import prime_radiant.trunk.api as api_mod

    original = api_mod.dispatch
    api_mod.dispatch = _capture
    try:
        ask(
            "q",
            head="prediction",
            pivot_year=PIVOT,
            conn=straddling_db,
            adapter=FakeAdapter(
                [tool_turn("cards_active_at", {"year": 1500}, call_id="c1"), final_turn("ok")]
            ),
            root=sandbox,
            write_trace=False,
        )
    finally:
        api_mod.dispatch = original
    assert captured == [PIVOT]
