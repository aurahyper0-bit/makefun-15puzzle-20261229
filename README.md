[![make.fun](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/aurahyper0-bit/makefun-15puzzle-20261229/rank.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/aurahyper0-bit/makefun-15puzzle-20261229/reward.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

# Sliding 15-Puzzle Blitz Solver

An optimal 4x4 sliding 15-puzzle solver in a single Python file, no
dependencies. It reads a board from standard input (4 lines of 4
space-separated integers, 0 for the blank) and prints the minimum number
of single-tile slides needed to reach the solved state.

The search is IDA* guided by Manhattan distance plus linear conflicts.
The conflict term is admissible: per row and column it counts twice the
minimum number of tiles that must leave the line to fix its order (tiles
in the line minus the longest subsequence already in goal order). Both
heuristic parts are maintained incrementally as tiles slide, moves are
tried best-first by Manhattan delta, and a transposition table prunes
boards already reached no deeper in the current iteration.

Run it with:

```sh
python3 main.py < sample.txt
```

For the public sample board it prints `9`.
