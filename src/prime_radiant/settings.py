"""Kedro project settings.

See https://docs.kedro.org/en/stable/api/kedro.framework.project.settings.html
for the full set of keys.
"""
from __future__ import annotations

# Conf paths (defaults shown — these are the same as Kedro's stock values).
CONF_SOURCE = "conf"

# Class to use for loading parameters/catalog.
# Default OmegaConfigLoader handles ${...} interpolation, which we rely on
# for aliasing the DuckDB filepath across multiple catalog entries.
from kedro.config import OmegaConfigLoader  # noqa: E402

CONFIG_LOADER_CLASS = OmegaConfigLoader
CONFIG_LOADER_ARGS: dict = {
    "base_env": "base",
    "default_run_env": "local",
}
