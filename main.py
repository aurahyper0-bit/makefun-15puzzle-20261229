#!/usr/bin/env python3
"""Optimal 15-puzzle solver: IDA* with Manhattan distance + linear conflicts.

Reads one or more 4x4 boards (16 integers each, 0 = blank) from stdin and
prints, for each board, the minimum number of single-tile slides needed to
reach 1 2 3 4 / 5 6 7 8 / 9 10 11 12 / 13 14 15 0.

The heuristic is admissible: Manhattan distance plus twice the minimum
number of tiles that must leave each row/column to resolve linear conflicts
(per line: tiles in the line minus the longest subsequence already in goal
order). Both parts are maintained incrementally as tiles move, so a node
expansion only rescans the lines the moved tile touched.
"""

import os
import sys

# Goal position of each tile (tile t sits at index t-1 when solved).
GOAL_ROW = [0] * 16
GOAL_COL = [0] * 16
for _t in range(1, 16):
    GOAL_ROW[_t] = (_t - 1) // 4
    GOAL_COL[_t] = (_t - 1) % 4

# DIST[tile][pos]: Manhattan distance from pos to the tile's goal cell.
DIST = [[0] * 16 for _ in range(16)]
for _t in range(1, 16):
    for _p in range(16):
        DIST[_t][_p] = abs(_p // 4 - GOAL_ROW[_t]) + abs(_p % 4 - GOAL_COL[_t])

# NEIGHBORS[blank_pos]: positions a tile can slide from into the blank.
NEIGHBORS = []
for _p in range(16):
    _r, _c = divmod(_p, 4)
    _ns = []
    if _r > 0:
        _ns.append(_p - 4)
    if _r < 3:
        _ns.append(_p + 4)
    if _c > 0:
        _ns.append(_p - 1)
    if _c < 3:
        _ns.append(_p + 1)
    NEIGHBORS.append(tuple(_ns))

ROWS = [(0, 1, 2, 3), (4, 5, 6, 7), (8, 9, 10, 11), (12, 13, 14, 15)]
COLS = [(0, 4, 8, 12), (1, 5, 9, 13), (2, 6, 10, 14), (3, 7, 11, 15)]
ROW_OF = [p // 4 for p in range(16)]
COL_OF = [p % 4 for p in range(16)]


def line_extra(board, cells, goal_line, goal_coord, horizontal):
    """2 * (minimum tiles that must leave this line to fix its order)."""
    seq = []
    for p in cells:
        t = board[p]
        if t and goal_line[t] == (cells[0] // 4 if horizontal else cells[0] % 4):
            seq.append(goal_coord[t])
    n = len(seq)
    if n < 2:
        return 0
    # Longest increasing subsequence of up to 4 goal coordinates.
    best = 1
    # lis[i] = length of LIS ending at i
    lis = [1] * n
    for i in range(n):
        si = seq[i]
        li = 1
        for j in range(i):
            if seq[j] < si and lis[j] + 1 > li:
                li = lis[j] + 1
        lis[i] = li
        if li > best:
            best = li
    return 2 * (n - best)


class Solver:
    def __init__(self, board):
        self.board = board[:]
        self.blank = board.index(0)
        self.md = sum(DIST[t][p] for p, t in enumerate(board) if t)
        self.row_extra = [
            line_extra(board, ROWS[r], GOAL_ROW, GOAL_COL, True) for r in range(4)
        ]
        self.col_extra = [
            line_extra(board, COLS[c], GOAL_COL, GOAL_ROW, False) for c in range(4)
        ]
        self.lc = sum(self.row_extra) + sum(self.col_extra)
        self.seen = {}

    def solve(self):
        if self.md == 0:
            return 0
        bound = self.md + self.lc
        while True:
            self.seen.clear()
            nxt = self._dfs(0, bound, -1, self.md, self.lc)
            if nxt < 0:
                return bound
            bound = nxt

    def _dfs(self, g, bound, prev_blank, md, lc):
        """Return -1 if solved within bound, else the next bound to try."""
        f = g + md + lc
        if f > bound:
            return f
        if md == 0:
            return -1
        board = self.board
        key = bytes(board)
        seen_g = self.seen.get(key)
        if seen_g is not None and seen_g <= g:
            return bound + 2  # already explored no deeper; parity keeps steps of 2
        self.seen[key] = g

        blank = self.blank
        brow, bcol = ROW_OF[blank], COL_OF[blank]
        # Order moves by Manhattan delta so promising slides go first.
        moves = []
        for p in NEIGHBORS[blank]:
            if p == prev_blank:
                continue
            t = board[p]
            moves.append((DIST[t][blank] - DIST[t][p], p, t))
        moves.sort()

        best_next = None
        for delta, p, t in moves:
            prow, pcol = ROW_OF[p], COL_OF[p]
            # Lines whose conflict count can change: the tile's old and new
            # row and column (at most two distinct rows / columns).
            rows_touched = (brow,) if brow == prow else (brow, prow)
            cols_touched = (bcol,) if bcol == pcol else (bcol, pcol)
            old_row = [self.row_extra[r] for r in rows_touched]
            old_col = [self.col_extra[c] for c in cols_touched]

            board[blank] = t
            board[p] = 0
            self.blank = p
            new_lc = lc
            for r in rows_touched:
                v = line_extra(board, ROWS[r], GOAL_ROW, GOAL_COL, True)
                new_lc += v - self.row_extra[r]
                self.row_extra[r] = v
            for c in cols_touched:
                v = line_extra(board, COLS[c], GOAL_COL, GOAL_ROW, False)
                new_lc += v - self.col_extra[c]
                self.col_extra[c] = v

            r = self._dfs(g + 1, bound, blank, md + delta, new_lc)

            board[p] = t
            board[blank] = 0
            self.blank = blank
            for i, rr in enumerate(rows_touched):
                self.row_extra[rr] = old_row[i]
            for i, cc in enumerate(cols_touched):
                self.col_extra[cc] = old_col[i]

            if r < 0:
                return -1
            if best_next is None or r < best_next:
                best_next = r
        return best_next if best_next is not None else bound + 2


def solvable(board):
    tiles = [t for t in board if t]
    inversions = 0
    for i in range(len(tiles)):
        ti = tiles[i]
        for tj in tiles[i + 1:]:
            if tj < ti:
                inversions += 1
    blank_row_from_bottom = 4 - (board.index(0) // 4)
    return (inversions + blank_row_from_bottom) % 2 == 1


def solve_text(text):
    data = list(map(int, text.split()))
    out = []
    for i in range(0, len(data) - 15, 16):
        board = data[i:i + 16]
        if sorted(board) != list(range(16)) or not solvable(board):
            out.append("-1")
        else:
            out.append(str(Solver(board).solve()))
    return "\n".join(out) + ("\n" if out else "")


def main():
    # The grader mounts one case at /input/<id>.in and reads the answer
    # from /output/<id>.out (grade-local passes MAKEFUN_INPUT_DIR and
    # MAKEFUN_OUTPUT_DIR instead). With no input file, fall back to
    # stdin/stdout so the brief's sample can be checked by hand.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = []
    if os.path.isdir(in_dir):
        names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
    if not names:
        sys.stdout.write(solve_text(sys.stdin.read()))
        return
    os.makedirs(out_dir, exist_ok=True)
    for name in names:
        with open(os.path.join(in_dir, name), encoding="utf-8") as handle:
            answer = solve_text(handle.read())
        target = os.path.join(out_dir, name[:-3] + ".out")
        with open(target, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(answer)


if __name__ == "__main__":
    main()
