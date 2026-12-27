"""Import locally supplied, authorized tournament snapshots into team-centric records."""
import argparse
import json
from pathlib import Path


def normalize(document, team_name):
    if document.get("schemaVersion") != "1.0":
        raise ValueError("Unsupported snapshot format")
    event = document["event"]
    teams = document["teams"]
    matches = [t for t in teams if t["name"].strip().casefold() == team_name.strip().casefold()]
    if len(matches) != 1:
        raise ValueError("Team name not found or ambiguous in tournament")
    team = matches[0]
    name = team["name"]
    games = []
    for stage in document["stages"]:
        for group in stage["groups"]:
            for game in group["games"]:
                if name not in (game.get("team1"), game.get("team2")):
                    continue
                if game.get("team1") == game.get("team2"):
                    raise ValueError("Invalid self-match")
                is_first = game["team1"] == name
                opponent = game["team2"] if is_first else game["team1"]
                status = game.get("status")
                # Scheduled zeroes are placeholders, not results.
                own = other = None
                if status == "Final":
                    own = game["score1"] if is_first else game["score2"]
                    other = game["score2"] if is_first else game["score1"]
                    if any(type(n) is not int or n < 0 for n in (own, other)):
                        raise ValueError("Invalid final score")
                games.append({
                    "opponent": opponent, "team_score": own, "opponent_score": other,
                    "status": status, "start": game.get("datetime"),
                    "stage": stage.get("name"), "group": group.get("name"),
                    "round": game.get("round"),
                })
    return {
        "event": {k: event.get(k) for k in ("name", "division", "season", "city",
                 "state", "startDate", "endDate")},
        "source_event_id": document["sourceEventId"],
        "source_url": document["sourceUrl"], "snapshot_time": document["scrapedAt"],
        "team": name, "team_id": team.get("sourceTeamId") or None,
        "seed": team.get("seed"), "games": games,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--team", default="Nebraska")
    args = parser.parse_args()
    document = json.loads(args.snapshot.read_text(encoding="utf-8"))
    print(json.dumps(normalize(document, args.team), indent=2))


if __name__ == "__main__":
    main()
