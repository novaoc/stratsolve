"""Built-in classic games for quick analysis."""

from .matrix import GameMatrix


def prisoners_dilemma() -> GameMatrix:
    """The classic Prisoner's Dilemma."""
    return GameMatrix(
        row_strategies=["Cooperate", "Defect"],
        col_strategies=["Cooperate", "Defect"],
        row_payoffs=[[3, 0], [5, 1]],
        col_payoffs=[[3, 5], [0, 1]],
    )


def battle_of_sexes() -> GameMatrix:
    """Battle of the Sexes coordination game."""
    return GameMatrix(
        row_strategies=["Opera", "Football"],
        col_strategies=["Opera", "Football"],
        row_payoffs=[[3, 0], [0, 2]],
        col_payoffs=[[2, 0], [0, 3]],
    )


def matching_pennies() -> GameMatrix:
    """Matching Pennies — a zero-sum game with no pure NE."""
    return GameMatrix(
        row_strategies=["Heads", "Tails"],
        col_strategies=["Heads", "Tails"],
        row_payoffs=[[1, -1], [-1, 1]],
        col_payoffs=[[-1, 1], [1, -1]],
    )


def chicken_game() -> GameMatrix:
    """Chicken / Hawk-Dove game."""
    return GameMatrix(
        row_strategies=["Swerve", "Straight"],
        col_strategies=["Swerve", "Straight"],
        row_payoffs=[[0, -1], [1, -10]],
        col_payoffs=[[0, 1], [-1, -10]],
    )


def stag_hunt() -> GameMatrix:
    """Stag Hunt — coordination with risk dominance."""
    return GameMatrix(
        row_strategies=["Stag", "Hare"],
        col_strategies=["Stag", "Hare"],
        row_payoffs=[[5, 0], [3, 3]],
        col_payoffs=[[5, 3], [0, 3]],
    )


def rock_paper_scissors() -> GameMatrix:
    """Rock Paper Scissors — no pure NE, symmetric mixed NE."""
    return GameMatrix(
        row_strategies=["Rock", "Paper", "Scissors"],
        col_strategies=["Rock", "Paper", "Scissors"],
        row_payoffs=[[0, -1, 1], [1, 0, -1], [-1, 1, 0]],
        col_payoffs=[[0, 1, -1], [-1, 0, 1], [1, -1, 0]],
    )


GAMES = {
    "prisoners": ("Prisoner's Dilemma", prisoners_dilemma),
    "bos": ("Battle of the Sexes", battle_of_sexes),
    "pennies": ("Matching Pennies", matching_pennies),
    "chicken": ("Chicken / Hawk-Dove", chicken_game),
    "stag": ("Stag Hunt", stag_hunt),
    "rps": ("Rock Paper Scissors", rock_paper_scissors),
}
