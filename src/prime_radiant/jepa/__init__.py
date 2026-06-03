"""JEPA thread for Prime Radiant — predictors on top of the five frozen channels.

EXPLORATORY. See ``docs/JEPA_APPROACH.md`` for the tiered plan and decision
criteria. Tier 0 (``baseline``) is a mandatory kNN go/no-go gate measured
*before* any predictor is built — if categorically-similar cards already
recover a channel's embedding, a JEPA over that channel is dead weight.
"""
