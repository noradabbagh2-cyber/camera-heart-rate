import pytest

import analyze

TABLES = ["teams", "matches", "maps", "rounds", "rejected_rows"]


def dump(conn):
    return {t: conn.execute(f"SELECT * FROM {t}").fetchall() for t in TABLES}


def reasons(conn):
    return dict(conn.execute("SELECT reason, COUNT(*) FROM rejected_rows GROUP BY reason"))


def test_running_twice_changes_nothing(raw, conn):
    raw.add_map(10, "A" * 13, (13, 0))
    raw.add_map(11, "A" * 5, (13, 5), "Bind")  # a bad map, so rejected_rows is covered too
    raw.load(conn)
    first = dump(conn)
    raw.load(conn)
    assert dump(conn) == first
    assert len(first["maps"]) == 1 and len(first["rounds"]) == 13


def test_bad_map_is_recorded_with_its_rounds(raw, conn):
    raw.add_map(10, "A" * 12, (13, 0))
    raw.load(conn)
    assert dump(conn)["maps"] == []
    assert reasons(conn) == {"rounds do not add up to final score": 1, "its map was rejected": 12}


def test_total_rows_and_repeated_game_ids_are_rejected(raw, conn):
    raw.add_map(10, "A" * 13, (13, 0))
    raw.ids.append(raw.ids[0])
    raw.scores.append(raw.scores[0][:4] + ["All Maps", "Red", 13, "Blue", 0])
    raw.load(conn)
    assert len(dump(conn)["maps"]) == 1
    assert reasons(conn) == {"repeated Game ID": 1, "All Maps total row, not a real map": 1}


def test_every_row_read_is_loaded_or_rejected(raw, conn):
    raw.add_map(10, "A" * 13, (13, 0))
    raw.add_map(11, "B" * 13, (0, 12), "Bind")
    raw.add_map(12, "", (13, 4), "Haven")
    raw.rounds.append(raw.rounds[0])
    read = raw.load(conn)
    loaded = dump(conn)
    rejected = dict(conn.execute("SELECT source_file, COUNT(*) FROM rejected_rows GROUP BY 1"))
    assert len(loaded["maps"]) + rejected["matches/maps_scores.csv"] == read["scores"]
    assert (len(loaded["rounds"]) + rejected["matches/win_loss_methods_round_number.csv"]
            == read["round wins"])


def test_halftime_query(raw, conn):
    raw.add_map(1, "A" * 9 + "B" * 3 + "A" * 4, (13, 3), "Ascent")   # 9-3, holds
    raw.add_map(2, "A" * 9 + "B" * 3 + "B" * 10, (9, 13), "Bind")    # 9-3, thrown
    raw.add_map(3, "B" * 8 + "A" * 4 + "B" * 5, (4, 13), "Haven")    # 8-4, holds
    raw.add_map(4, "AB" * 6 + "A" * 7, (13, 6), "Split")             # 6-6, left out
    raw.load(conn)
    rows = analyze.halftime_table(conn)
    assert rows == [("8-4", 1, 0, 0.0), ("9-3", 2, 1, 0.5)]
    assert analyze.is_cursed(rows)


def test_wilson_interval_matches_a_known_value():
    assert analyze.wilson(10, 100) == pytest.approx((0.0552, 0.1744), abs=1e-3)
