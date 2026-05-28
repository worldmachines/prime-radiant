"""Kedro CLI entry point.

Run pipelines via ``kedro run --pipeline=<name>`` or ``python -m prime_radiant``.
"""
from __future__ import annotations

from pathlib import Path

from kedro.framework.cli.utils import find_run_command
from kedro.framework.project import configure_project


def main() -> None:
    package_name = Path(__file__).parent.name
    configure_project(package_name)
    cli = find_run_command(package_name)
    cli()


if __name__ == "__main__":
    main()
