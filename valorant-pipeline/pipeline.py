"""Load the raw VCT files into valorant.db.   Usage: python pipeline.py

Every raw row is either loaded or written to rejected_rows with a reason.
Each run rebuilds the tables inside one transaction, so running it twice gives
the same database, and a crash halfway leaves the previous one untouched.
"""
import argparse
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd

from checks import check_map, check_rounds

HERE = Path(__file__).parent
YEARS = [2024, 2025, 2026]
IDS = "ids/tournaments_stages_matches_games_ids.csv"
SCORES = "matches/maps_scores.csv"
ROUNDS = "matches/win_loss_methods_round_number.csv"

# The scores and rounds files have no Game ID, so these columns identify a map.
KEY = ["year", "Tournament", "Stage", "Match Type", "Match Name", "Map"]


def read_years(raw, filename, columns, years):
    """Read one file for every year, as text, keeping only the columns we use."""
    frames = []
    for year in years:
        path = Path(raw) / f"vct_{year}" / filename
        # keep_default_na=False: otherwise pandas reads a team called "NA" as missing
        frame = pd.read_csv(path, dtype=str, keep_default_na=False)
        missing = [c for c in columns if c not in frame.columns]
        if missing:
            raise SystemExit(f"{path}: missing columns {missing}. Found {list(frame.columns)}")
        frame = frame[columns].apply(lambda column: column.str.strip())
        frame.insert(0, "year", year)
        frames.append(frame)
    return pd.concat(frames, ignore_index=True)


def to_int(text):
    """'13' or '13.0' -> 13. Anything that is not a whole number -> None."""
    try:
        number = float(text)
        return int(number) if number == int(number) else None
    except (ValueError, OverflowError):
        return None


def key_text(key):
    return " | ".join(str(part) for part in key)


def reject(conn, source, keys, reason):
    conn.executemany(
        "INSERT INTO rejected_rows VALUES (?, ?, ?)",
        [(source, key, reason) for key in keys],
    )


def load_teams(conn, scores):
    names = sorted((set(scores["Team A"]) | set(scores["Team B"])) - {""})
    conn.executemany("INSERT INTO teams (team_name) VALUES (?)", [(n,) for n in names])
    return dict(conn.execute("SELECT team_name, team_id FROM teams"))


def load_matches(conn, ids):
    """Load matches. Returns {map key: [(match_id, game_id), ...]}."""
    matches, games, seen = {}, defaultdict(list), set()
    for row in ids.itertuples(index=False, name=None):
        key, match_id, game_id = row[:6], to_int(row[6]), to_int(row[7])
        label = f"{key_text(key)} | game {row[7]}"
        if key[5] == "All Maps":
            reject(conn, IDS, [label], "All Maps total row, not a real map")
        elif match_id is None or game_id is None:
            reject(conn, IDS, [label], "missing Match ID or Game ID")
        elif game_id in seen:
            reject(conn, IDS, [label], "repeated Game ID")
        else:
            seen.add(game_id)
            matches.setdefault(match_id, (match_id, key[0], key[1], key[4]))
            games[key].append((match_id, game_id))
    conn.executemany("INSERT INTO matches VALUES (?, ?, ?, ?)", matches.values())
    return games


def read_rounds(conn, rounds):
    """Group round wins by map key: {key: [(round_number, winner, method), ...]}."""
    wins, seen = defaultdict(list), set()
    for row in rounds[rounds["Outcome"] == "Win"].itertuples(index=False, name=None):
        key, number, winner, method = row[:6], to_int(row[6]), row[7], row[8]
        label = f"{key_text(key)} | round {row[6]}"
        if number is None:
            reject(conn, ROUNDS, [label], "round number is not a number")
        elif (key, number, winner) in seen:
            reject(conn, ROUNDS, [label], "repeated round")
        else:
            seen.add((key, number, winner))
            wins[key].append((number, winner, method or None))
    # Each round is stored twice, once per team. "Loss" is the mirror of "Win"
    # and carries nothing new, so it is skipped. Any other value is a bad row.
    other = rounds[~rounds["Outcome"].isin(["Win", "Loss"])]
    labels = [f"{key_text(r[:6])} | round {r[6]}" for r in other.itertuples(index=False, name=None)]
    reject(conn, ROUNDS, labels, "Outcome is not Win or Loss")
    return wins


def load_maps_and_rounds(conn, scores, games, wins, team_ids):
    """Check each map together with its rounds, then load both or reject both."""
    key_counts = Counter(scores[KEY].itertuples(index=False, name=None))
    used = set()
    for row in scores.itertuples(index=False, name=None):
        key, team_a, team_b = row[:6], row[6], row[8]
        score_a, score_b = to_int(row[7]), to_int(row[9])
        found = games.get(key, [])
        map_rounds = wins.get(key, [])

        if key[5] == "All Maps":
            reason = "All Maps total row, not a real map"
        elif key_counts[key] > 1 or len(found) > 1:
            reason = "same map listed more than once, cannot tell which is which"
        elif not found:
            reason = "no Game ID for this map"
        else:
            reason = check_map(team_a, team_b, score_a, score_b) or check_rounds(
                team_a, team_b, score_a, score_b, [(n, w) for n, w, _ in map_rounds]
            )
        if reason:
            reject(conn, SCORES, [key_text(key)], reason)
            continue

        used.add(key)
        match_id, game_id = found[0]
        conn.execute(
            "INSERT INTO maps VALUES (?, ?, ?, ?, ?, ?, ?)",
            (game_id, match_id, key[5], team_ids[team_a], team_ids[team_b], score_a, score_b),
        )
        conn.executemany(
            "INSERT INTO rounds VALUES (?, ?, ?, ?)",
            [(game_id, n, team_ids[w], method) for n, w, method in map_rounds],
        )

    for key, map_games in games.items():
        if key not in key_counts:
            labels = [f"{key_text(key)} | game {game}" for _, game in map_games]
            reject(conn, IDS, labels, "no score for this Game ID")
    for key, map_rounds in wins.items():
        if key not in used:
            labels = [f"{key_text(key)} | round {n}" for n, _, _ in map_rounds]
            reason = "its map was rejected" if key in key_counts else "no score for this map"
            reject(conn, ROUNDS, labels, reason)


def run(conn, raw=HERE / "raw", years=YEARS):
    ids = read_years(raw, IDS, KEY[1:] + ["Match ID", "Game ID"], years)
    scores = read_years(
        raw, SCORES, KEY[1:] + ["Team A", "Team A Score", "Team B", "Team B Score"], years
    )
    rounds = read_years(raw, ROUNDS, KEY[1:] + ["Round Number", "Team", "Method", "Outcome"], years)

    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript((HERE / "schema.sql").read_text())
    with conn:  # commit if everything works, roll back if anything fails
        for table in ["rounds", "maps", "matches", "teams", "rejected_rows"]:
            conn.execute(f"DELETE FROM {table}")
        team_ids = load_teams(conn, scores)
        games = load_matches(conn, ids)
        wins = read_rounds(conn, rounds)
        load_maps_and_rounds(conn, scores, games, wins, team_ids)
    return {"ids": len(ids), "scores": len(scores), "round wins": int((rounds["Outcome"] != "Loss").sum())}


def report(conn, read):
    print("Rows read:    ", read)
    counts = {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
              for t in ["teams", "matches", "maps", "rounds", "rejected_rows"]}
    print("Rows in tables:", counts)
    print("Maps per year:", conn.execute(
        "SELECT year, COUNT(*) FROM maps JOIN matches USING (match_id) GROUP BY year").fetchall())
    print("\nRejected rows:")
    for source, reason, count in conn.execute(
        "SELECT source_file, reason, COUNT(*) FROM rejected_rows GROUP BY 1, 2 ORDER BY 1, 3 DESC"
    ):
        print(f"  {count:>6}  {source}: {reason}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Load raw VCT files into SQLite")
    parser.add_argument("--raw", default=HERE / "raw")
    parser.add_argument("--db", default=HERE / "valorant.db")
    parser.add_argument("--years", type=int, nargs="+", default=YEARS)
    args = parser.parse_args()
    connection = sqlite3.connect(args.db)
    report(connection, run(connection, args.raw, args.years))
    connection.close()
