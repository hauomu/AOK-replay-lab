import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "discord_bot/src"), str(ROOT / "discord_bot/external/s2protocol")]

from aok_bot.models import PlayerStats, ReplaySummary
from collections import defaultdict

from aok_bot.replay_parser import _record_tribute, _remove_market_trades, _remove_tributes, parse_replay
from aok_bot.reporting import make_match_embed, markdown_report

REPLAY_164 = Path("C:/Users/Sherman/Documents/StarCraft II/Accounts/250707847/2-S2-1-8333926/Replays/Multiplayer/Age of Knights (164).SC2Replay")
REPLAY = Path("C:/Users/Sherman/Documents/StarCraft II/Accounts/250707847/2-S2-1-8333926/Replays/Multiplayer/Age of Knights (160).SC2Replay")


def _setup():
    players = [PlayerStats(name="A", team_id=1), PlayerStats(name="B", team_id=1), PlayerStats(name="C", team_id=2)]
    summary = ReplaySummary(source_path=Path("x.SC2Replay"), players=players, parser_ok=True)
    return summary, players


TEAMS = [1, 1, 2]


def _nofood():
    summary, players = _setup()
    _record_tribute(summary, players, 0, _event(2, [0, 0, 5, 0]), 5, TEAMS)
    return summary


def _event(recipient, resources):
    return {"m_recipientId": recipient, "m_resources": resources}


class TributeTests(unittest.TestCase):
    def test_totals_and_ally_flag(self):
        summary, players = _setup()
        _record_tribute(summary, players, 0, _event(2, [100, 200, 1000, 0]), 65, TEAMS)
        _record_tribute(summary, players, 0, _event(3, [0, 0, 500, 50]), 90, TEAMS)
        self.assertEqual(players[0].resources_sent, {"gold": 100, "wood": 200, "iron": 1500, "food": 50})
        self.assertEqual(players[1].resources_received["iron"], 1000)
        self.assertEqual(players[2].resources_received["iron"], 500)
        self.assertEqual([t["to_ally"] for t in summary.tributes], [True, False])
        self.assertEqual(summary.tributes[0]["t"], 65)
        self.assertEqual(summary.tributes[0]["to"], "B")

    def test_unmappable_and_self_sends_skipped(self):
        summary, players = _setup()
        _record_tribute(summary, players, 0, _event(1, [0, 0, 100, 0]), 1)   # self
        _record_tribute(summary, players, 0, _event(9, [0, 0, 100, 0]), 1)   # no such player
        _record_tribute(summary, players, 0, _event(0, [0, 0, 100, 0]), 1)   # id 0
        _record_tribute(summary, players, 0, _event(2, [0, 0, 0, 0]), 1)     # empty
        self.assertEqual(summary.tributes, [])
        self.assertFalse(any(players[0].resources_sent.values()))

    def test_unmatched_recipient_returns_false(self):
        summary, players = _setup()
        self.assertFalse(_record_tribute(summary, players, 0, _event(9, [0, 0, 100, 0]), 1))
        self.assertTrue(_record_tribute(summary, players, 0, _event(2, [0, 0, 100, 0]), 1))

    def test_ffa_to_ally_is_none(self):
        summary, players = _setup()
        _record_tribute(summary, players, 0, _event(3, [0, 0, 100, 0]), 5, [0, 0, 0])
        self.assertIsNone(summary.tributes[0]["to_ally"])
        report = markdown_report(summary)
        self.assertIn("A \u2192 C: 100 iron", report)
        self.assertNotIn("(to an opponent)", report)
        _record_tribute(summary, players, 0, _event(3, [0, 0, 100, 0]), 6, TEAMS)
        self.assertIs(summary.tributes[1]["to_ally"], False)
        self.assertIn("(to an opponent)", markdown_report(summary))

    def test_names_escaped_and_food_column(self):
        summary, players = _setup()
        players[0].name = "*A*|x"
        _record_tribute(summary, players, 0, _event(2, [0, 0, 0, 7]), 5, TEAMS)
        report = markdown_report(summary)
        self.assertIn("Sent food", report)
        self.assertIn("\\*A\\*", report)
        self.assertNotIn("Sent food", markdown_report(_nofood()))

    def test_embed_field_cut_at_line_boundary(self):
        summary, players = _setup()
        for i in range(8):
            players[0].name = "N" * 60
            players[1].name = "M" * 60 + str(i)
            _record_tribute(summary, players, 0, _event(2, [1000 + i, 1000, 1000, 0]), 5, TEAMS)
        value = {f.name: f.value for f in make_match_embed(summary).fields}["Resources sent"]
        self.assertLessEqual(len(value), 400)
        for line in value.split("\n"):
            self.assertRegex(line, r"^N+ sent .+ to M+$")

    def test_gathered_estimate_correction(self):
        events = [(15, "gold", 500), (35, "wood", -300)]  # sent 500 gold at 15 s, received 300 wood at 35 s
        state = {}
        out = []
        for sec, gold, wood in [(10, 100, 50), (20, 200, 60), (30, 300, 70), (40, 400, 480)]:
            sample = {"gold": {"gathered_estimate": gold, "current": 0}, "wood": {"gathered_estimate": wood, "current": 0}}
            _remove_tributes(state, events, sample, sec)
            out.append((sample["gold"]["gathered_estimate"], sample["wood"]["gathered_estimate"], sample["gold"].get("tribute"), sample["wood"].get("tribute")))
        self.assertEqual([o[0] for o in out], [100, 700, 800, 900])
        self.assertEqual([o[1] for o in out], [50, 60, 70, 180])  # receiver: +410 jump minus 300
        self.assertEqual([o[2:] for o in out], [(None, None), (1, None), (None, None), (None, 1)])

    def test_send_not_a_market_trade(self):
        state = {}
        s1 = {"gold": {"gathered_estimate": 0, "current": 1000}, "wood": {"gathered_estimate": 0, "current": 1000}}
        _remove_market_trades(state, s1)
        # wood stockpile jumps +1000 (received send), gold drops -500 with no spending: looks like a trade
        s2 = {"gold": {"gathered_estimate": 0, "current": 500, "tribute": 1}, "wood": {"gathered_estimate": 1000, "current": 2000}}
        _remove_market_trades(state, s2)
        self.assertNotIn("bought", s2["wood"])
        self.assertNotIn("sold", s2["gold"])

    def test_report_and_embed(self):
        summary, players = _setup()
        for i in range(25):
            _record_tribute(summary, players, 0, _event(2, [0, 0, 1000, 0]), 60 + i)
        report = markdown_report(summary)
        self.assertIn("## Resources sent between players", report)
        self.assertIn("1:00 A \u2192 B: 1,000 iron", report)
        self.assertIn("and 5 more", report)
        fields = {f.name: f.value for f in make_match_embed(summary).fields}
        self.assertIn("A sent 25,000 iron to B", fields["Resources sent"])
        empty = ReplaySummary(source_path=Path("x.SC2Replay"), players=players, parser_ok=True)
        self.assertNotIn("Resources sent between players", markdown_report(empty))

    @unittest.skipUnless(REPLAY.exists(), "local replay not available")
    def test_real_replay(self):
        summary = parse_replay(REPLAY)
        two = next(p for p in summary.players if p.name == "TwoDie")
        self.assertEqual(two.resources_sent["iron"], 3000)
        self.assertEqual(two.resources_sent["wood"], 1418)  # brief said 2418; the replay has 418 + 1000
        self.assertEqual(two.resources_sent["gold"], 2000)
        for k in ("gold", "wood", "iron"):
            self.assertEqual(sum(p.resources_received[k] for p in summary.players), two.resources_sent[k])

    @unittest.skipUnless(REPLAY.exists(), "local replay not available")
    def test_real_replay_160_recipient_named(self):
        summary = parse_replay(REPLAY)
        sher = next(p for p in summary.players if p.name == "shermanator")
        self.assertEqual(sher.resources_received["iron"], 3000)
        self.assertTrue(all(t["to"] == "shermanator" and t["to_ally"] is True for t in summary.tributes))

    @unittest.skipUnless(REPLAY_164.exists(), "local replay not available")
    def test_real_replay_164_ffa(self):
        summary = parse_replay(REPLAY_164)
        pairs = {(t["from"], t["to"]): t for t in summary.tributes}
        self.assertEqual(pairs[("Melody", "shermanator")]["gold"], 3200)
        self.assertEqual(pairs[("shermanator", "Melody")]["iron"], 1200)
        self.assertTrue(all(t["to_ally"] is None for t in summary.tributes))


if __name__ == "__main__":
    unittest.main()
