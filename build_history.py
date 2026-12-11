"""Build the app's dated CS2 player and team histories from the original Kaggle ZIP."""

import argparse
import csv
import hashlib
import io
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parent
SOURCE_MEMBER = "cs2_all_tiers_games.csv"
SOURCE_SHA256 = "24f066d3dcfa774f6b90e960c68c972a239e73f1d8eff911beec430833c4b3f8"
FIRST_DAY = "2025-01-01"
LAST_DAY = "2026-11-07"


def number(value):
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def integer(value):
    result = number(value)
    return int(result) if result is not None and result.is_integer() else None


def finished_maps(source):
    maps = {}
    conflicts = set()
    for row in csv.DictReader(io.StringIO(source.decode("utf-8-sig"))):
        if row["is_total"].lower() != "false":
            continue
        try:
            timestamp = datetime.fromisoformat(row["datetime"])
        except ValueError:
            continue
        if timestamp.tzinfo is not None:
            timestamp = timestamp.astimezone(timezone.utc).replace(tzinfo=None)
        day = timestamp.date().isoformat()
        if not FIRST_DAY <= day <= LAST_DAY:
            continue
        match, game, score1, score2 = (
            integer(row[name]) for name in ("match_id", "game_id", "score1_game", "score2_game")
        )
        if None in (match, game, score1, score2) or game <= 0 or not row["map_name"]:
            continue
        if min(score1, score2) < 0 or max(score1, score2) < 13 or score1 == score2:
            continue
        key = (match, game)
        if key in maps and row != maps[key][3]:
            conflicts.add(key)
        maps[key] = (timestamp, score1, score2, row)
    return sorted(
        ((timestamp, *key, s1, s2, row) for key, (timestamp, s1, s2, row) in maps.items()
         if key not in conflicts),
        key=lambda item: item[:3],
    )


def player_record(row, prefix, rounds):
    kills, deaths = (integer(row[prefix + field]) for field in ("_kills", "_deaths"))
    pid = integer(row[prefix + "_id"])
    if None in (pid, kills, deaths) or not 0 <= deaths <= rounds or not 0 <= kills <= 5 * rounds:
        return None
    reported_difference = integer(row[prefix + "_kddiff"])
    if reported_difference is not None and reported_difference != kills - deaths:
        return None
    adr, kast = (number(row[prefix + field]) for field in ("_adr", "_kast"))
    return {
        "kills": kills, "deaths": deaths,
        "adr": adr if adr is not None and adr >= 0 else None,
        "kast": kast if kast is not None and 0 <= kast <= 100 else None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Original Counter-Strike Pro Matches ZIP")
    args = parser.parse_args()
    with ZipFile(args.archive) as bundle:
        contents = bundle.read(SOURCE_MEMBER)
    if hashlib.sha256(contents).hexdigest() != SOURCE_SHA256:
        raise ValueError("The archive must match the source used for this project.")

    report = json.loads((ROOT / "evaluation.json").read_text(encoding="utf-8"))
    aliases = {name.casefold(): name for name in report["categorical_values"]["player"]}
    players = {name: [] for name in aliases.values()}
    teams = {name: [] for name in report["categorical_values"]["opponent"]}
    maps = finished_maps(contents)
    for timestamp, _match, _game, score1, score2, row in maps:
        date = timestamp.date().isoformat()
        scores = (score1, score2)
        for side in (1, 2):
            own, other = row[f"team{side}"], row[f"team{3-side}"]
            context = {"date": date, "map": row["map_name"], "opponent": other}
            if own in teams:
                teams[own].append({
                    **context, "rounds_for": scores[side - 1], "rounds_against": scores[2 - side],
                })
            for slot in range(1, 6):
                prefix = f"team{side}_player{slot}"
                handle = row[prefix].split(" (", 1)[0].strip().casefold()
                if handle in aliases:
                    stats = player_record(row, prefix, score1 + score2)
                    if stats is not None:
                        players[aliases[handle]].append({**context, "team": own, **stats})

    profiles = {
        "data_from": maps[0][0].date().isoformat(), "data_through": maps[-1][0].date().isoformat(),
        "source": "https://www.kaggle.com/datasets/ektarr/counter-strike-pro-matches",
        "attribution": "Maxim (ektarr), Counter-Strike Pro Matches, CC BY-SA 4.0",
        "players": players, "teams": teams,
    }
    path = ROOT / "player_profiles.json"
    path.write_text(json.dumps(profiles, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"{len(players)} players, {sum(map(len, players.values())):,} player-map records.")
    print(f"{len(teams)} teams, {sum(map(len, teams.values())):,} team-map records.")
    print(f"Source coverage: {profiles['data_from']} to {profiles['data_through']}.")
    print(path.stat().st_size, "bytes.")


if __name__ == "__main__":
    main()

