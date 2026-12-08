# NEXT_WORK — AoK Replay Lab

What is left. Prune closed items (record closures in `SESSION_HANDOFF.md`).

> Last verified: 2026-12-06 SGT by Claude Opus 5.5. Open user decisions: `OPEN-DECISIONS.md`. Full backlog: `outputs/aok_remaining_work_and_twodie_requests.md`.

## Open

- **Ship tribute tracking (branch `feat/tribute-tracking`)** — needs user OK for push/PR/merge (0 CI runs) and deploy.
0. **Re-upload the failed 98745 replays** (2026-11-22 and 2026-12-05 uploads in Discord) now that PR #22 is live.
1. **Defense + map control (branch `feat/defense-tracking`)** — new `defense.py`: castles, guard towers, watch towers (= outposts), walls, gates, barricades per player: built/standing/lost, denied (destroyed while building / cancelled / unfinished), inferred builder kills and their outcome (resumed + delay, cancelled, destroyed, later push), denial inflicted; defense value standing on the chart; report section + embed field. 117 tests; sample `outputs/defense_test/`. Not pushed; ship needs user OK.
2. **Stale stored history** — rows from before the fixes keep old durations/results; consider `/aok_reanalyze` or a parser-version column.
3. **DB backups grow one per deploy** — cap to last N (needs user OK; deleting files).
4. Remaining backlog items B5-B15 and features in Part C of the backlog file.

## Deliberately not doing

- Never remove or hide iron (user ban, 2026-11-10). Missing iron data is derived or requested from TwoDie, not dropped.
- No `ocx-*` agents; Codex models go through the Codex plugin (hook `~/.claude/hooks/ocx_agent_guard.py` enforces it).
- Food is supply, not a spendable resource; it stays out of the spending breakdown.
