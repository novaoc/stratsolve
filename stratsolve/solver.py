"""Game theory solver: Nash equilibria, dominant strategies, expected values."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Optional

from .matrix import GameMatrix


@dataclass
class PureNash:
    row_idx: int
    col_idx: int
    row_label: str
    col_label: str
    row_payoff: float
    col_payoff: float


@dataclass
class MixedNash:
    """Mixed strategy Nash equilibrium (2-player games)."""

    row_probs: list[Fraction]
    col_probs: list[Fraction]
    row_label_probs: dict[str, Fraction]
    col_label_probs: dict[str, Fraction]
    row_expected: Fraction
    col_expected: Fraction


@dataclass
class DominantStrategy:
    player: str  # "row" or "col"
    strategy_idx: int
    strategy_label: str
    dominates: list[int]  # indices of dominated strategies
    dominance_type: str  # "strict" or "weak"


@dataclass
class SolverResult:
    game: GameMatrix
    is_zero_sum: bool
    pure_nash: list[PureNash]
    mixed_nash: Optional[MixedNash]
    row_dominant: list[DominantStrategy]
    col_dominant: list[DominantStrategy]
    pareto_optimal: list[tuple[int, int]]


def _is_best_response(
    payoffs: list[list[float]], player_row: int, player_col: int, is_row_player: bool
) -> bool:
    """Check if the given strategy is a best response."""
    val = payoffs[player_row][player_col]
    if is_row_player:
        # Row player chooses row, col is fixed
        return all(payoffs[r][player_col] <= val for r in range(len(payoffs)))
    else:
        # Col player chooses col, row is fixed
        return all(payoffs[player_row][c] <= val for c in range(len(payoffs[0])))


def find_pure_nash(game: GameMatrix) -> list[PureNash]:
    """Find all pure strategy Nash equilibria."""
    equilibria = []
    for i in range(game.rows):
        for j in range(game.cols):
            row_best = _is_best_response(game.row_payoffs, i, j, True)
            col_best = _is_best_response(game.col_payoffs, i, j, False)
            if row_best and col_best:
                equilibria.append(
                    PureNash(
                        row_idx=i,
                        col_idx=j,
                        row_label=game.row_strategies[i],
                        col_label=game.col_strategies[j],
                        row_payoff=game.row_payoffs[i][j],
                        col_payoff=game.col_payoffs[i][j],
                    )
                )
    return equilibria


def find_mixed_nash_2x2(game: GameMatrix) -> Optional[MixedNash]:
    """Find mixed strategy Nash equilibrium for 2x2 games using indifference conditions.

    For the row player to be indifferent between their two strategies,
    the column player must mix such that:
        p * R[0][0] + (1-p) * R[0][1] = p * R[1][0] + (1-p) * R[1][1]

    Solving: p = (R[0][1] - R[1][1]) / (R[1][0] - R[0][0] + R[0][1] - R[1][1])
    """
    if game.rows != 2 or game.cols != 2:
        return None

    r = game.row_payoffs
    c = game.col_payoffs

    # Column player's mixing probability (p) to make row player indifferent
    denom_p = Fraction(r[1][0] - r[0][0] + r[0][1] - r[1][1])
    if denom_p == 0:
        return None  # No mixed equilibrium exists
    p_col = Fraction(r[0][1] - r[1][1], denom_p)

    # Row player's mixing probability (q) to make column player indifferent
    denom_q = Fraction(c[0][1] - c[0][0] + c[1][0] - c[1][1])
    if denom_q == 0:
        return None
    q_row = Fraction(c[1][0] - c[0][0], denom_q)

    # Check if probabilities are valid (0 < p < 1)
    if p_col <= 0 or p_col >= 1 or q_row <= 0 or q_row >= 1:
        return None

    row_probs = [q_row, 1 - q_row]
    col_probs = [p_col, 1 - p_col]

    # Expected payoffs
    row_expected = sum(
        row_probs[i] * col_probs[j] * Fraction(r[i][j])
        for i in range(2)
        for j in range(2)
    )
    col_expected = sum(
        row_probs[i] * col_probs[j] * Fraction(c[i][j])
        for i in range(2)
        for j in range(2)
    )

    return MixedNash(
        row_probs=row_probs,
        col_probs=col_probs,
        row_label_probs={
            game.row_strategies[i]: row_probs[i] for i in range(2)
        },
        col_label_probs={
            game.col_strategies[j]: col_probs[j] for j in range(2)
        },
        row_expected=row_expected,
        col_expected=col_expected,
    )


def _dominance_matrix(payoffs: list[list[float]], is_row: bool) -> list[list[float]]:
    """Transpose payoffs if analyzing column player for uniform treatment."""
    if is_row:
        return payoffs
    rows = len(payoffs)
    cols = len(payoffs[0]) if rows > 0 else 0
    return [[payoffs[i][j] for i in range(rows)] for j in range(cols)]


def find_dominated(
    payoffs: list[list[float]], is_row: bool, labels: list[str]
) -> list[DominantStrategy]:
    """Find strictly and weakly dominated strategies."""
    mat = _dominance_matrix(payoffs, is_row)
    n = len(mat)
    dominated: list[DominantStrategy] = []

    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            # Check if strategy i strictly dominates strategy j
            strict = all(mat[i][k] > mat[j][k] for k in range(len(mat[0])))
            weak = all(mat[i][k] >= mat[j][k] for k in range(len(mat[0]))) and any(
                mat[i][k] > mat[j][k] for k in range(len(mat[0]))
            )
            if strict:
                dominated.append(
                    DominantStrategy(
                        player="row" if is_row else "col",
                        strategy_idx=j,
                        strategy_label=labels[j],
                        dominates=[],  # dominated *by* i
                        dominance_type="strict",
                    )
                )
                break  # Don't double-count
    return dominated


def find_pareto_optimal(game: GameMatrix) -> list[tuple[int, int]]:
    """Find Pareto-optimal outcomes."""
    outcomes = []
    for i in range(game.rows):
        for j in range(game.cols):
            dominated = False
            for i2 in range(game.rows):
                for j2 in range(game.cols):
                    if i2 == i and j2 == j:
                        continue
                    # (i2,j2) Pareto-dominates (i,j) if both payoffs are >= and at least one is >
                    rp_better = game.row_payoffs[i2][j2] >= game.row_payoffs[i][j]
                    cp_better = game.col_payoffs[i2][j2] >= game.col_payoffs[i][j]
                    either_strict = (
                        game.row_payoffs[i2][j2] > game.row_payoffs[i][j]
                        or game.col_payoffs[i2][j2] > game.col_payoffs[i][j]
                    )
                    if rp_better and cp_better and either_strict:
                        dominated = True
                        break
                if dominated:
                    break
            if not dominated:
                outcomes.append((i, j))
    return outcomes


def solve(game: GameMatrix) -> SolverResult:
    """Run full analysis on a game matrix."""
    game.validate()

    pure = find_pure_nash(game)
    mixed = find_mixed_nash_2x2(game)

    row_dom = find_dominated(game.row_payoffs, True, game.row_strategies)
    col_dom = find_dominated(game.col_payoffs, False, game.col_strategies)

    pareto = find_pareto_optimal(game)

    return SolverResult(
        game=game,
        is_zero_sum=game.is_zero_sum(),
        pure_nash=pure,
        mixed_nash=mixed,
        row_dominant=row_dom,
        col_dominant=col_dom,
        pareto_optimal=pareto,
    )
