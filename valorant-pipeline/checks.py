"""Data quality rules. Plain functions with no database, so they are easy to test."""


def valid_final_score(score_a, score_b):
    """True if a finished map can end with this score.

    Regulation ends 13 to 11 or less. From 12-12, overtime is won by exactly 2.
    """
    winner, loser = max(score_a, score_b), min(score_a, score_b)
    if loser < 0:
        return False
    if winner == 13:
        return loser <= 11
    return winner > 13 and winner - loser == 2


def check_map(match_name, team_a, team_b, score_a, score_b):
    """Check a map on its own. Returns why it fails, or None if it is fine."""
    if not team_a or not team_b:
        return "missing team name"
    if team_a == team_b:
        return "both teams are the same"
    if match_name not in (f"{team_a} vs {team_b}", f"{team_b} vs {team_a}"):
        return "teams do not fit the match name"
    if score_a is None or score_b is None:
        return "missing final score"
    if not valid_final_score(score_a, score_b):
        return "impossible final score"
    return None


def check_rounds(team_a, team_b, score_a, score_b, rounds):
    """Check a map against its rounds, a list of (round_number, winner).

    Returns why it fails, or None if it is fine.
    """
    if not rounds:
        return "no round data"
    numbers = [number for number, _ in rounds]
    if len(set(numbers)) != len(numbers):
        return "a round has two winners"
    winners = [winner for _, winner in rounds]
    if any(winner not in (team_a, team_b) for winner in winners):
        return "round won by a team not on the map"
    if sorted(numbers) != list(range(1, max(numbers) + 1)):
        return "round numbers are missing"
    if len(rounds) != score_a + score_b:
        return "rounds do not add up to final score"
    if winners.count(team_a) != score_a:
        return "round winners do not match final score"
    return None
