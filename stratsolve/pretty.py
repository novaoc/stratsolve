"""Terminal output formatting for stratsolve."""

from __future__ import annotations

from fractions import Fraction
from typing import Optional

from .matrix import GameMatrix
from .solver import SolverResult

# ── Colors ────────────────────────────────────────────────────────

class C:
    """ANSI color codes."""

    BOLD = "\033[1m"
    DIM = "\033[2m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    CYAN = "\033[36m"
    RED = "\033[31m"
    MAGENTA = "\033[35m"
    RESET = "\033[0m"

    @staticmethod
    def disable():
        for attr in ("BOLD", "DIM", "GREEN", "YELLOW", "CYAN", "RED", "MAGENTA", "RESET"):
            setattr(C, attr, "")


def _frac_str(f: Fraction) -> str:
    """Format a fraction nicely."""
    if f.denominator == 1:
        return str(f.numerator)
    return f"{f.numerator}/{f.denominator}"


def _pct_str(f: Fraction) -> str:
    """Format a fraction as percentage."""
    return f"{float(f)*100:.1f}%"


def print_matrix(game: GameMatrix) -> None:
    """Print a formatted payoff matrix."""
    # Calculate column widths
    label_w = max(len(s) for s in game.row_strategies)
    cell_w = 8

    # Header
    header = " " * (label_w + 2) + "│"
    for cs in game.col_strategies:
        header += f" {cs:^{cell_w * 2 + 3}} │"
    print(f"\n{C.BOLD}Payoff Matrix{C.RESET}")
    print("─" * len(header))
    print(header)
    print("─" * len(header))

    # Rows
    for i, rs in enumerate(game.row_strategies):
        line = f"{C.CYAN}{rs:>{label_w}}{C.RESET} │"
        for j in range(game.cols):
            rp = game.row_payoffs[i][j]
            cp = game.col_payoffs[i][j]
            cell = f"({rp:>4},{cp:>4})"
            line += f" {cell:^{cell_w * 2 + 3}} │"
        print(line)
    print("─" * len(header))


def print_result(result: SolverResult) -> None:
    """Print a complete solver result."""
    print(f"\n{C.BOLD}{'═' * 60}{C.RESET}")
    print(f"{C.BOLD}  STRATSOLVE — Game Theory Analysis{C.RESET}")
    print(f"{C.BOLD}{'═' * 60}{C.RESET}")

    print_matrix(result.game)

    # Game type
    zs = "Yes" if result.is_zero_sum else "No"
    print(f"\n{C.BOLD}Game Type:{C.RESET} {'Zero-sum' if result.is_zero_sum else 'Non-zero-sum'}")

    # Pure Nash Equilibria
    print(f"\n{C.BOLD}{C.GREEN}Pure Strategy Nash Equilibria{C.RESET}")
    if result.pure_nash:
        for eq in result.pure_nash:
            print(
                f"  {C.GREEN}✓{C.RESET} ({eq.row_label}, {eq.col_label})"
                f"  →  payoffs ({eq.row_payoff}, {eq.col_payoff})"
            )
    else:
        print(f"  {C.DIM}None found{C.RESET}")

    # Mixed Nash Equilibrium
    print(f"\n{C.BOLD}{C.YELLOW}Mixed Strategy Nash Equilibrium{C.RESET}")
    if result.mixed_nash:
        m = result.mixed_nash
        print(f"  {C.YELLOW}Row player:{C.RESET}")
        for label, prob in m.row_label_probs.items():
            print(f"    {label}: {C.BOLD}{_pct_str(prob)}{C.RESET} ({_frac_str(prob)})")
        print(f"  {C.YELLOW}Column player:{C.RESET}")
        for label, prob in m.col_label_probs.items():
            print(f"    {label}: {C.BOLD}{_pct_str(prob)}{C.RESET} ({_frac_str(prob)})")
        print(
            f"  {C.DIM}Expected payoffs: row={_frac_str(m.row_expected)}, "
            f"col={_frac_str(m.col_expected)}{C.RESET}"
        )
    else:
        print(f"  {C.DIM}Not applicable or none found (2x2 only){C.RESET}")

    # Dominant strategies
    all_dom = result.row_dominant + result.col_dominant
    print(f"\n{C.BOLD}{C.RED}Dominated Strategies{C.RESET}")
    if all_dom:
        for d in all_dom:
            player = "Row" if d.player == "row" else "Col"
            print(
                f"  {C.RED}✗{C.RESET} {player} strategy {C.BOLD}{d.strategy_label}{C.RESET}"
                f" is {d.dominance_type}ly dominated"
            )
    else:
        print(f"  {C.DIM}No dominated strategies found{C.RESET}")

    # Pareto optimal
    print(f"\n{C.BOLD}{C.MAGENTA}Pareto-Optimal Outcomes{C.RESET}")
    if result.pareto_optimal:
        for i, j in result.pareto_optimal:
            rs = result.game.row_strategies[i]
            cs = result.game.col_strategies[j]
            rp = result.game.row_payoffs[i][j]
            cp = result.game.col_payoffs[i][j]
            print(f"  {C.MAGENTA}◆{C.RESET} ({rs}, {cs})  →  ({rp}, {cp})")
    else:
        print(f"  {C.DIM}None found{C.RESET}")

    print(f"\n{C.BOLD}{'═' * 60}{C.RESET}\n")


def print_interactive_result(
    game: GameMatrix,
    row_strategy: str,
    col_strategy: str,
    row_payoff: float,
    col_payoff: float,
) -> None:
    """Print the result of a specific strategy pair."""
    print(f"\n{C.BOLD}Your play:{C.RESET}")
    print(f"  Row:    {C.CYAN}{row_strategy}{C.RESET}")
    print(f"  Column: {C.CYAN}{col_strategy}{C.RESET}")
    print(f"  Payoffs: {C.GREEN}({row_payoff}, {col_payoff}){C.RESET}")
