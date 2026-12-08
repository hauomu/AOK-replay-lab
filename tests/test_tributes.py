import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "discord_bot/src"), str(ROOT / "discord_bot/external/s2protocol")]

from aok_bot.models import PlayerStats, ReplaySummary
from aok_bot.replay_parser import _record_tribute, parse_replay
from aok_bot.reporting import make_match_embed, markdown_report

REPLAY = Path("C:/Users/Sherman/Documents/StarCraft II/Accounts/250707847/2-S2-1-8333926/Replays/Multiplayer/Age of Knights (160).SC2Replay")


def _setup():
    players = [PlayerStats(name="A", team_id=1), PlayerStats(name="B", team_id=1), PlayerStats(name="C", team_id=2)]
    summary = ReplaySummary(source_path=Path("x.SC2Replay"), players=players, parser_ok=True)
    return summary, players


def _event(recipient, resources):
    return {"m_recipientId": recipient, "m_resources": resources}


class TributeTests(unittest.TestCase):
    def test_totals_and_ally_flag(self):
        summary, players = _setup()
        _record_tribute(summary, players, 0, _event(2, [100, 200, 1000, 0]), 65)
        _record_tribute(summary, players, 0, _event(3, [0, 0, 500, 50]), 90)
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


if __name__ == "__main__":
    unittest.main()
