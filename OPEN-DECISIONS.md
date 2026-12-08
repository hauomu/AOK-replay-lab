# OPEN-DECISIONS — AoK Replay Lab

Decisions that are the user's to make and are still open. Nothing here is decided until the user says so;
choosing to work on one item first does not close the others. Closed items move to `DECISIONS.md`.

> Last updated: 2026-12-09 (evening) by Claude Opus 5.5.

## Strategy mining (branch `feat/strategy-mining-v1`, not pushed)

1. **Next step after the archetype results.** Facts: only Map control stands out (+12.4 win-rate points
   skill-adjusted, 90% interval +3.5 to +21.4, 88 player-games); not conclusive after correcting for
   8 archetypes; winning teams may push towers because they are already ahead.
   Options: (a) test Map control properly (were forward-tower players already ahead before building them?
   does it hold on games not used so far?), roughly one Sonnet unit; (b) draft the timing guide now
   (Sonnet draft with cited numbers, Opus claim check, user review). Asked 2026-11-20; user paused it
   to fix build 98745 first.
2. **Forward cut-off for Turtle vs Map control:** 0.35 (65th percentile of tower positions). Verdicts
   did not change at 0.30 or 0.40. Keep or tune.
3. **Automatic clustering direction.** Set aside for user-defined archetypes after k-means found only
   two weak openings (silhouette 0.12, stability 0.59). Still open: a smaller feature set or a GMM at
   k=3 (silhouette 0.166) might separate openings better.
4. **Infantry rush verdict** depends on the user's own games (becomes "worse" without them). How to
   present it in a guide.
5. **Whether and when to open a PR for the strategy branch** (code only; outputs hold player names and
   stay untracked). 0 CI runs (the repo has no workflows).

## Bot

6. **Stale stored history:** rows saved before the parser fixes keep old durations and results.
   Options: an `/aok_reanalyze` admin command (needs the replay files; most older ones are gone after the
   30-day cache) or a parser-version column that flags outdated rows in profiles.
7. **Database backups grow by one per deploy** (`~/aok-bot/data/backups/`). Cap to the last N? Deleting
   files needs the user's yes; N not chosen.
8. **Unsupported-build early warning.** Build 98745 (Blizzard decoder released 2026-11-21 SGT) broke
   uploads from 2026-11-22 until the fix; nobody was alerted. Options: a scheduled check of Blizzard's
   s2protocol repo for new builds, or a bot message to an admin channel when a replay's build is
   unsupported. Not decided.
9. **7 map versions still missing from the cost tables** (not in the local Battle.net cache); they use the
   newest known prices of the same map, which can be far off after a patch (35% high for the 98745-era
   Age of Knights). Options: get the map files, or label fallback-priced iron more prominently.
10. **Spending shortfall in some build-98745 games.** With the new exact price tables, priced gold/wood vs
    the replay's recorded spending has median 0.92 / 0.91 over 8 new-patch games (older versions: 1.00),
    with an uneven per-player spread (0.57-1.38) in games 157, 159 and 160. Not missing prices (every
    unit/research is in the table) and not the new script-spawned House2-5 tiers (pricing them overshoots,
    so they look like free age-up upgrades). Suspected: resources passing between players (tributes/trades),
    which replays cannot show (TwoDie request A3). Options: investigate further (one unit), or accept and
    note it in reports. Iron spent in those games may be similarly low. Data: `outputs/validate_spent_98745.csv`.
    2026-12-09: tributes are not the cause. Correcting recorded spending for the replay's resource-send
    events made the match worse in 139 of 178 player values (the existing stockpile-jump trade detection
    already absorbs them). Cause still unknown.

12. **Tribute events: what is left.** Tribute tracking is built on `feat/tribute-tracking` (per-player gold/
    wood/iron sent and received, a report section and embed field; sends removed from the gathered estimate
    and rates; 171 sends in 57 of 283 AoK replays). Still open: whether to replace the stockpile-jump trade
    guess entirely with exact events (the branch already stops the guess from misreading sends as trades;
    in game 160 it had booked a fake 374 gold bought and 214 wood sold), and whether a send to the other
    lobby team (4 in the corpus) should be shown differently. Ship decision pending (PR + deploy).
13. **Which iron route to ask TwoDie for.** Research (`outputs/iron_routes_research_2026-12-09.md`):
    (a) hidden upgrades (`AoKIronGathered`/`AoKIronCurrent`, levels only go up, so "current" needs care),
    channel confirmed in replays; (b) script-written score values: `PlayerScoreValueSetFromInt` exists
    and real maps use it; writing iron into an always-zero stats field (e.g. MineralsFriendlyFireTechnology)
    would put it in every replay stats record, but it is unverified whether replays pick up script-written
    values; a 10-minute test game settles it. Follow-up draft `outputs/twodie_followup_2026-12-09.md`
    currently asks for (a) only; bot-side support for either is not built.

## Requests to TwoDie (map side)

11. **Requests A1-A5** in `outputs/aok_remaining_work_and_twodie_requests.md` (iron visible in replays,
    real victory/defeat, trade markers, version marker). Reply draft about Terrazine:
    `outputs/twodie_reply_2026-11-19.md` (user to paste).
    2026-12-09: TwoDie enabled Terrazine score tracking in the map. Checked Age of Knights (164) and all
    13 AoK replays from the last 30 days: no Terrazine data reaches replays (the protocol has no Terrazine
    stat field; no new marker upgrades or units; a raw scan of the self-describing tracker data with s2protocol's
    skip path hooked (`outputs/scan_unknown_fields.py`) found 0 skipped fields in the 9 replays of the last
    14 days, and every resource-stats record holds exactly 39 fields, none Terrazine). The hidden-upgrade workaround (A1) is still needed;
    follow-up draft for the user to send: `outputs/twodie_followup_2026-12-09.md`. Open: whether to add
    bot-side support for `AoKIronGathered` / `AoKIronCurrent` now or after TwoDie confirms the names.
