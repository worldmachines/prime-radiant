"""Register Kedro pipelines.

Each pipeline lives under ``src/prime_radiant/pipelines/<name>/`` and
exposes a ``create_pipeline()`` callable from its ``pipeline.py``.

Add new pipelines here:

    from prime_radiant.pipelines.<name> import pipeline as <name>
    pipelines["<name>"] = <name>.create_pipeline()
"""
from __future__ import annotations

from kedro.framework.project import find_pipelines
from kedro.pipeline import Pipeline


def register_pipelines() -> dict[str, Pipeline]:
    """Auto-discover pipelines under ``prime_radiant.pipelines``.

    ``find_pipelines()`` introspects each subpackage that exports a
    ``create_pipeline()`` callable. The default pipeline is the union
    of all discovered pipelines.
    """
    pipelines = find_pipelines()
    pipelines["__default__"] = sum(pipelines.values(), Pipeline([]))
    return pipelines
