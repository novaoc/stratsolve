"""Core game matrix representation and I/O."""

from __future__ import annotations

import csv
import io
import json
from dataclasses import dataclass, field
from typing import Sequence


@dataclass
class GameMatrix:
    """Two-player normal-form game.

    Attributes:
        row_strategies: Labels for the row player's strategies.
        col_strategies: Labels for the column player's strategies.
        row_payoffs: Row player's payoff matrix (list of lists).
        col_payoffs: Column player's payoff matrix (list of lists).
    """

    row_strategies: list[str]
    col_strategies: list[str]
    row_payoffs: list[list[float]]
    col_payoffs: list[list[float]]

    @property
    def rows(self) -> int:
        return len(self.row_strategies)

    @property
    def cols(self) -> int:
        return len(self.col_strategies)

    def validate(self) -> None:
        if self.rows < 1 or self.cols < 1:
            raise ValueError("Matrix must be at least 1x1")
        for i, row in enumerate(self.row_payoffs):
            if len(row) != self.cols:
                raise ValueError(
                    f"Row {i} has {len(row)} columns, expected {self.cols}"
                )
        for i, row in enumerate(self.col_payoffs):
            if len(row) != self.cols:
                raise ValueError(
                    f"Col payoff row {i} has {len(row)} columns, expected {self.cols}"
                )
        if len(self.row_payoffs) != self.rows:
            raise ValueError(
                f"Row payoffs have {len(self.row_payoffs)} rows, expected {self.rows}"
            )
        if len(self.col_payoffs) != self.rows:
            raise ValueError(
                f"Col payoffs have {len(self.col_payoffs)} rows, expected {self.rows}"
            )

    def is_zero_sum(self, tol: float = 1e-9) -> bool:
        """Check if row_payoff + col_payoff ≈ 0 for all cells."""
        for i in range(self.rows):
            for j in range(self.cols):
                if abs(self.row_payoffs[i][j] + self.col_payoffs[i][j]) > tol:
                    return False
        return True

    # ── Factory constructors ──────────────────────────────────────

    @classmethod
    def from_dict(cls, data: dict) -> GameMatrix:
        """Load from a JSON-style dict.

        Expected format:
        {
            "row_strategies": ["Cooperate", "Defect"],
            "col_strategies": ["Cooperate", "Defect"],
            "row_payoffs": [[3, 0], [5, 1]],
            "col_payoffs": [[3, 5], [0, 1]]
        }
        """
        return cls(
            row_strategies=data["row_strategies"],
            col_strategies=data["col_strategies"],
            row_payoffs=data["row_payoffs"],
            col_payoffs=data["col_payoffs"],
        )

    @classmethod
    def from_json(cls, text: str) -> GameMatrix:
        return cls.from_dict(json.loads(text))

    @classmethod
    def from_csv(cls, text: str) -> GameMatrix:
        """Load from CSV. Format: first row = col headers, first col = row headers.
        Remaining cells are "row_payoff,col_payoff" pairs.

        Example CSV:
        ,Cooperate,Defect
        Cooperate,3,0;3,5
        Defect,5,1;0,1
        """
        reader = csv.reader(io.StringIO(text.strip()))
        rows = list(reader)
        if len(rows) < 2:
            raise ValueError("CSV must have at least a header row and one data row")

        col_strategies = rows[0][1:]
        row_strategies = []
        row_payoffs = []
        col_payoffs = []

        for row in rows[1:]:
            row_strategies.append(row[0])
            rp, cp = [], []
            for cell in row[1:]:
                parts = cell.split(";")
                if len(parts) != 2:
                    raise ValueError(
                        f"Cell '{cell}' must be 'row_payoff;col_payoff'"
                    )
                rp.append(float(parts[0].strip()))
                cp.append(float(parts[1].strip()))
            row_payoffs.append(rp)
            col_payoffs.append(cp)

        return cls(row_strategies, col_strategies, row_payoffs, col_payoffs)

    @classmethod
    def from_simple(cls, payoffs: list[list[tuple[float, float]]]) -> GameMatrix:
        """Create from a list of lists of (row_payoff, col_payoff) tuples.

        Example:
            GameMatrix.from_simple([[(3,3),(0,5)],[(5,0),(1,1)]])
        """
        rows = len(payoffs)
        cols = len(payoffs[0]) if rows > 0 else 0
        row_strats = [f"R{i+1}" for i in range(rows)]
        col_strats = [f"C{i+1}" for i in range(cols)]
        rp = [[p[0] for p in row] for row in payoffs]
        cp = [[p[1] for p in row] for row in payoffs]
        return cls(row_strats, col_strats, rp, cp)

    def to_dict(self) -> dict:
        return {
            "row_strategies": self.row_strategies,
            "col_strategies": self.col_strategies,
            "row_payoffs": self.row_payoffs,
            "col_payoffs": self.col_payoffs,
        }
