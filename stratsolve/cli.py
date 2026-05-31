"""stratsolve CLI — Game theory payoff matrix solver.

Usage:
    stratsolve solve --json game.json
    stratsolve solve --csv game.csv
    stratsolve demo prisoners
    stratsolve interactive
    stratsolve list-games
"""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .games import GAMES
from .matrix import GameMatrix
from .pretty import C, print_matrix, print_result
from .solver import solve


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="stratsolve",
        description="Game theory payoff matrix solver for the terminal.",
    )
    parser.add_argument(
        "--version", action="version", version=f"stratsolve {__version__}"
    )
    parser.add_argument(
        "--no-color", action="store_true", help="Disable ANSI colors"
    )

    sub = parser.add_subparsers(dest="command")

    # ── solve ─────────────────────────────────────────────────────
    solve_cmd = sub.add_parser("solve", help="Solve a game from a file")
    solve_cmd.add_argument("--json", type=str, help="Path to JSON game file")
    solve_cmd.add_argument("--csv", type=str, help="Path to CSV game file")

    # ── demo ──────────────────────────────────────────────────────
    demo_cmd = sub.add_parser("demo", help="Run a built-in game demo")
    demo_cmd.add_argument(
        "game",
        choices=list(GAMES.keys()),
        help="Built-in game to analyze",
    )

    # ── interactive ───────────────────────────────────────────────
    sub.add_parser("interactive", help="Build a game interactively")

    # ── list-games ────────────────────────────────────────────────
    sub.add_parser("list-games", help="List available built-in games")

    return parser


def cmd_solve(args: argparse.Namespace) -> None:
    if args.json:
        with open(args.json) as f:
            game = GameMatrix.from_json(f.read())
    elif args.csv:
        with open(args.csv) as f:
            game = GameMatrix.from_csv(f.read())
    else:
        print("Error: specify --json or --csv", file=sys.stderr)
        sys.exit(1)

    result = solve(game)
    print_result(result)


def cmd_demo(args: argparse.Namespace) -> None:
    name, factory = GAMES[args.game]
    game = factory()
    print(f"\n{C.BOLD}Demo: {name}{C.RESET}")
    result = solve(game)
    print_result(result)


def cmd_list_games(args: argparse.Namespace) -> None:
    print(f"\n{C.BOLD}Built-in Games{C.RESET}")
    print("─" * 40)
    for key, (name, _) in GAMES.items():
        print(f"  {C.CYAN}{key:12}{C.RESET}  {name}")
    print()


def cmd_interactive(args: argparse.Namespace) -> None:
    print(f"\n{C.BOLD}Interactive Game Builder{C.RESET}")
    print("─" * 40)

    rows = int(input("Number of row strategies: "))
    cols = int(input("Number of column strategies: "))

    row_strats = []
    for i in range(rows):
        row_strats.append(input(f"  Row strategy {i+1} name: "))

    col_strats = []
    for j in range(cols):
        col_strats.append(input(f"  Column strategy {j+1} name: "))

    print(f"\nEnter payoffs as 'row,col' (e.g., '3,5'):")
    row_payoffs = []
    col_payoffs = []
    for i in range(rows):
        rp_row, cp_row = [], []
        for j in range(cols):
            while True:
                raw = input(f"  ({row_strats[i]}, {col_strats[j]}): ")
                try:
                    parts = raw.split(",")
                    rp_row.append(float(parts[0].strip()))
                    cp_row.append(float(parts[1].strip()))
                    break
                except (ValueError, IndexError):
                    print("    Invalid format. Use 'row,col' (e.g., '3,5')")
        row_payoffs.append(rp_row)
        col_payoffs.append(cp_row)

    game = GameMatrix(row_strats, col_strats, row_payoffs, col_payoffs)
    result = solve(game)
    print_result(result)

    # Offer to save
    save = input("Save game to JSON? (y/n): ").strip().lower()
    if save == "y":
        fname = input("Filename (e.g., my_game.json): ").strip()
        with open(fname, "w") as f:
            json.dump(game.to_dict(), f, indent=2)
        print(f"Saved to {fname}")


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.no_color:
        C.disable()

    if args.command is None:
        parser.print_help()
        sys.exit(0)

    commands = {
        "solve": cmd_solve,
        "demo": cmd_demo,
        "interactive": cmd_interactive,
        "list-games": cmd_list_games,
    }
    commands[args.command](args)


if __name__ == "__main__":
    main()
