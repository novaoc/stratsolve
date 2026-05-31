# stratsolve

A game theory payoff matrix solver for the terminal. Analyze strategic interactions — find Nash equilibria, identify dominant strategies, and compute Pareto-optimal outcomes.

Built for analysts, students, and anyone who thinks in payoff matrices.

## Install

```bash
pip install stratsolve
```

Or run directly:

```bash
git clone https://github.com/novaoc/stratsolve.git
cd stratsolve
pip install -e .
```

## Usage

### Analyze a game from JSON

```bash
stratsolve solve --json examples/prisoners_dilemma.json
```

**Output:**
```
══════════════════════════════════════════════════════════════
  STRATSOLVE — Game Theory Analysis
══════════════════════════════════════════════════════════════

Payoff Matrix
─────────────────────────────────────────────────
           │  Cooperate     │   Defect      │
─────────────────────────────────────────────────
 Cooperate │   ( 3, 3)   │   ( 0, 5)   │
    Defect │   ( 5, 0)   │   ( 1, 1)   │
─────────────────────────────────────────────────

Game Type: Non-zero-sum

Pure Strategy Nash Equilibria
  ✓ (Defect, Defect)  →  payoffs (1, 1)

Mixed Strategy Nash Equilibrium
  Not applicable or none found (2x2 only)

Dominated Strategies
  ✗ Row strategy Cooperate is strictly dominated

Pareto-Optimal Outcomes
  ◆ (Cooperate, Cooperate)  →  (3, 3)
```

### Run a built-in demo

```bash
stratsolve demo prisoners   # Prisoner's Dilemma
stratsolve demo rps         # Rock Paper Scissors
stratsolve demo chicken     # Chicken / Hawk-Dove
stratsolve demo stag        # Stag Hunt
stratsolve demo bos         # Battle of the Sexes
stratsolve demo pennies     # Matching Pennies
```

### Build a game interactively

```bash
stratsolve interactive
```

### List available demos

```bash
stratsolve list-games
```

## JSON Format

```json
{
    "row_strategies": ["Cooperate", "Defect"],
    "col_strategies": ["Cooperate", "Defect"],
    "row_payoffs": [[3, 0], [5, 1]],
    "col_payoffs": [[3, 5], [0, 1]]
}
```

## CSV Format

```csv
,Cooperate,Defect
Cooperate,3,0;3,5
Defect,5,1;0,1
```

Cells are `row_payoff;col_payoff` pairs.

## What It Finds

| Analysis | Description |
|---|---|
| **Pure Nash Equilibria** | Strategy pairs where neither player benefits from unilateral deviation |
| **Mixed Nash Equilibrium** | Randomized strategy mixtures where players are indifferent (2×2 games) |
| **Dominated Strategies** | Strategies that are always worse than another (strictly or weakly) |
| **Pareto-Optimal Outcomes** | Outcomes where no player can do better without making someone worse off |
| **Zero-sum detection** | Whether the game is purely competitive |

## Python API

```python
from stratsolve.matrix import GameMatrix
from stratsolve.solver import solve

game = GameMatrix.from_simple([[(3,3),(0,5)],[(5,0),(1,1)]])
result = solve(game)

print(f"Pure Nash: {len(result.pure_nash)}")
for eq in result.pure_nash:
    print(f"  ({eq.row_label}, {eq.col_label})")
```

## Built-in Games

| Key | Game | Description |
|---|---|---|
| `prisoners` | Prisoner's Dilemma | Classic cooperation vs defection |
| `bos` | Battle of the Sexes | Coordination with conflicting preferences |
| `pennies` | Matching Pennies | Zero-sum, no pure NE |
| `chicken` | Chicken / Hawk-Dove | Brinkmanship and commitment |
| `stag` | Stag Hunt | Coordination with risk dominance |
| `rps` | Rock Paper Scissors | Symmetric, cyclic dominance |

## License

MIT
