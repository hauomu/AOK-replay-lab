# SESSION_HANDOFF — AoK Replay Lab

History, newest first. About 10 entries; older ones move to `SESSION_HANDOFF_ARCHIVE.md`.

> Last verified: 2026-12-06 by Claude Opus 5.5.

## 2026-12-09 (SGT) — Claude Code session: iron in replays, tribute tracking

- TwoDie enabled Terrazine score tracking; raw scans (`outputs/scan_unknown_fields.py`) show it never reaches replays (stats records hold exactly 39 gold/wood/food fields). Replays DO record player-to-player sends with iron (`SResourceTradeEvent`).
- Tribute tracking built by Sonnet workers on `feat/tribute-tracking` (24d21e9 + fixes 5ce9268), independently reviewed (no blockers; all 6 findings fixed). 130 tests; 283 AoK replays re-parse with 0 problems. Not pushed.
- Research on other iron routes: `outputs/iron_routes_research_2026-12-09.md` (OPEN-DECISIONS 13).

## 2026-12-06 07:00 (SGT) — Claude Code session: PR #22 shipped

- Independent Sonnet review of `fix/sc2-98745`: no blockers; its 4 doc fixes applied. All 9 local build-98745 replays (incl. Age of Knights 162/163 from 2026-12-06) parse with exact prices.
- PR #22 merged `[skip ci]` (0 runs), deployed 06:48 SGT; deployed image parsed a 98745 replay in a throwaway container. Approved clean-up: `/tmp/aok98745` and image `aok-replay-lab:test98745` removed on Tomo.

## 2026-12-06 (SGT) — Claude Code session: SC2 build 98745

- Discord uploads failed with "unsupported SC2 build 98745" (2026-11-22, 2026-12-05). Blizzard released the 98745 decoder on 2026-11-21 SGT; `S2PROTOCOL_REF` bumped to 45b18b8 on `fix/sc2-98745`. Local venv updated to the same commit.
- Cost tables rebuilt (`scripts/extract_aok_costs.py`): +6 map versions (two Age of Knights builds from 2026-12-04/05, four AoK Legacy), 0 removed, existing prices unchanged; 7 still missing. Age of Knights (161) iron spent: 163,205 with fallback prices vs 121,030 exact.
- Regression: `outputs/regress_98745.py` re-parsed 279 AoK replays (builds 71061-98745), 0 problems. 118 tests pass.
- Created `OPEN-DECISIONS.md` (user rule, 2026-12). Strategy-mining work and its continuity notes live on `feat/strategy-mining-v1` (not pushed).

## 2026-11-10 23:00 (SGT) — Claude Code session: duplicates (PR #19) + defense tracking

- PR #19 merged `[skip ci]` (0 runs), deployed 22:37 SGT; live backfill keyed 12 replays and deleted duplicate replay 12 (user-approved).
- Defense + denial tracking built on `feat/defense-tracking` (not pushed). Lesson: fetch after `gh pr merge` before branching; the first attempt branched from a stale `origin/main`.

## 2026-11-10 19:25 (SGT) — Claude Code session: player identity (PR #18)

- PR #18 merged `[skip ci]` (0 CI runs) and deployed 19:17 SGT: `account_id` (Battle.net handle) per player row; profiles/leaderboard grouped by account; `/aok_player` accepts a handle. 106 tests.
- Live DB backfilled with `scripts/backfill_account_ids.py` in a throwaway container (12 matched replay files copied to `/tmp/aokfill`, removed after): 76 rows from 13 replays; 11 replays unmatched. Profiles checked read-only (shermanator 14 games, TwoDie 20).
- User asked about iron/min n/a: replays carry no Terrazine stats; only map-side change (Part A1) fixes it.

## 2026-11-10 19:15 (SGT) — Claude Code session: PR #17 live check

- First real Discord upload after the PR #17 deploy (19:06 SGT, 8-player AoK Legacy, build 98310, replay id 34): parsed with no warnings, saved; `data/reports` and `data/uploads` empty afterwards; user confirmed the timeline chart shows in the embed. NEXT_WORK item closed.
- Note: the bot logs nothing on chart failure or embed fallback, so the embed can only be checked in Discord.
- Slip: one no-op `docker exec aok-replay-bot true` was run against the live container (no effect); use throwaway containers only.

## 2026-11-10 (SGT) — Claude Code session: SC2 patch fix through charts

- PRs merged and deployed to Tomo (all `[skip ci]`, 0 CI runs): #9 build 98310 decoder, #10 derived gather rates, #11 corpus fixes (both-Win, starting stock, leavers), #12 likely winner from leaves, #13 real-time clock (22.4 loops/s), #14 Astra review fixes (results, PvP attribution, peaks, embeds, mining), #15 market trades + file cleanup (first sweep deleted 70 old files, approved), #16 iron spent from map cost tables. Each deploy backed up the DB (`~/aok-bot/data/backups/`).
- Verified with a 269-replay corpus checker (`outputs/corpus_check_*.jsonl`) per round; validation of iron pricing in `outputs/validate_spent.csv`.
- Astra review (real, via Codex plugin, gpt-6-astra confirmed in rollout): `outputs/astra_review_codex.md`. An earlier "Astra" review via an ocx agent actually ran on Haiku: `outputs/astra_review.md` (treat as unverified).
- Backlog + TwoDie requests written: `outputs/aok_remaining_work_and_twodie_requests.md`.
- #17 spending breakdown, biggest fights, food supply (user: food = supply from houses), timeline chart — merged and deployed 19:01 SGT (backup `aok_bot-20261110T110120Z.sqlite3`). 99 tests; 269-replay corpus clean.
- Temporary Tomo artefacts removed (`/tmp/aokbuild`, test images); `/tmp/aokcorpus`, `/tmp/aokmaps`, `/tmp/aokmapx`, `/tmp/aokout` remain for reruns.
