"""Package entry point: the trunk's ``ask`` command, else the Kedro CLI.

``python -m prime_radiant ask "…" --head query`` runs the trunk API (WS0,
plan §4). Every other invocation is passed through to Kedro unchanged, so
``python -m prime_radiant run --pipeline=ingest_cards`` keeps working.
"""
from __future__ import annotations

import sys
from pathlib import Path

from kedro.framework.cli.utils import find_run_command
from kedro.framework.project import configure_project


def main() -> None:
    argv = sys.argv[1:]
    if argv and argv[0] == "ask":
        # Imported lazily: the Kedro path must not pay for duckdb + pydantic
        # model construction, and `ask` must not require a Kedro session.
        from prime_radiant.trunk.cli import main as ask_main

        raise SystemExit(ask_main(argv[1:]))

    package_name = Path(__file__).parent.name
    configure_project(package_name)
    cli = find_run_command(package_name)
    cli()


if __name__ == "__main__":
    main()
