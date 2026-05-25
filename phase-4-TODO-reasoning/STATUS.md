# Phase 4 — Status

**Created**: 2026-05-24
**Phase brief**: `brief.md` (sibling)
**Closes when**: reasoning loop emits valid primitive grammar across 3 modes; parser validates; autoresearch loop runs.
**Blocked by**: Phase 3 close.

## Sub-checkboxes

- [ ] Phase 3 closed (precondition)
- [ ] `prime_radiant/reason.py` wired for both Gemma local + Sonnet API backends
- [ ] System prompt teaches all 7 primitive tag types
- [ ] `prime_radiant/parse.py` extracts + validates all 7 primitives
- [ ] `<|machine|>` refs validated against existing card set (hallucination flagging)
- [ ] `<|new_machine|>` payloads routed to `proposals/` queue
- [ ] `<|trace|>` spans validated against `snapshots` table
- [ ] Query mode round-trip
- [ ] Story mode round-trip (Calvino layer per `2026-04-27.md`)
- [ ] Cross-era prediction mode round-trip
- [ ] User-owned: autoresearch judge rubric authored (NOT supervisor work)
- [ ] `prime_radiant/judge.py` harness wired to user-owned rubric
- [ ] `prime_radiant/autoresearch.py` prompt-variant search loop runs end-to-end
- [ ] Phase 4 close: PROGRESS row appended + directory renamed `phase-4-DONE-reasoning/`

## Notes

(Append observations, blockers, decisions here as they arise.)
