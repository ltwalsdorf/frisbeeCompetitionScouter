import unittest
from snapshot_import import normalize


def snapshot():
    return {
        "schemaVersion": "1.0", "sourceEventId": "synthetic",
        "sourceUrl": "https://example.invalid/event", "scrapedAt": "2026-01-01T00:00:00Z",
        "event": {"name": "Example Tournament", "season": 2026},
        "teams": [{"name": "Nebraska", "seed": 2, "sourceTeamId": ""},
                  {"name": "Example"}],
        "stages": [{"name": "Pool play", "groups": [{"name": "A", "games": [
            {"team1": "Example", "team2": "Nebraska", "score1": 8,
             "score2": 13, "status": "Final"},
            {"team1": "Nebraska", "team2": "Example", "score1": 0,
             "score2": 0, "status": "Scheduled"}
        ]}]}],
    }


class TestSnapshot(unittest.TestCase):
    def test_score_orientation(self):
        result = normalize(snapshot(), "Nebraska")
        self.assertEqual((result["games"][0]["team_score"],
                          result["games"][0]["opponent_score"]), (13, 8))

    def test_scheduled_zero_not_result(self):
        g = normalize(snapshot(), "Nebraska")["games"][1]
        self.assertIsNone(g["team_score"])
        self.assertIsNone(g["opponent_score"])

    def test_missing_id_remains_unknown(self):
        self.assertIsNone(normalize(snapshot(), "Nebraska")["team_id"])

    def test_ambiguity_rejected(self):
        d = snapshot()
        d["teams"].append({"name": "nebraska"})
        with self.assertRaises(ValueError):
            normalize(d, "Nebraska")

    def test_missing_team_rejected(self):
        with self.assertRaises(ValueError):
            normalize(snapshot(), "Not Found")

    def test_wrong_schema_rejected(self):
        d = snapshot()
        d["schemaVersion"] = "2"
        with self.assertRaises(ValueError):
            normalize(d, "Nebraska")

    def test_invalid_score_rejected(self):
        d = snapshot()
        d["stages"][0]["groups"][0]["games"][0]["score1"] = -1
        with self.assertRaises(ValueError):
            normalize(d, "Nebraska")
