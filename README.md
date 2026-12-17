# MazeBytePath

[![make.fun bounty](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/c/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/nonicon/MazeBytePath/rank.svg)](https://make.fun/c/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/nonicon/MazeBytePath/reward.svg)](https://make.fun/c/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

A speed-tuned Python 3.13 shortest-path solver for grid mazes, built for the
make.fun bounty "Fastest Python 3.13 Maze Shortest-Path Solver". It
reads every maze in the input file and writes, one per line, the number
of moves in a shortest path from `S` to `E`, or `-1` when `E` cannot
be reached. Standard library only, no network.

## How it works

Each maze is routed to the search that suits its shape, decided from
its wall density and the Manhattan distance between `S` and `E`:

- **No walls** — the answer is the Manhattan distance itself.
- **Sparse, large mazes** — breadth-first search over Python integers
  used as bit sets. The maze bytes translate to `0`/`1` and parse as
  one big binary integer whose bits are the cells (newline bits are
  zero, so moves cannot wrap around an edge). Each level widens the
  whole reached area by one step with a few C-speed big-integer
  operations. A level cap and a frontier-width check abandon this
  search if the maze turns out to be a winding corridor, where
  widening the whole grid per step would lose.
- **Everything else** — bidirectional breadth-first search, one level
  at a time from each end, over a padded byte grid. Visited cells are
  marked in the grid itself, so the inner loop is four byte
  comparisons per cell with no bounds checks: the padding row and the
  former newline column are walls, which also stops any move wrapping
  around an edge. Searching from both ends also settles mazes with a
  shut-in endpoint almost immediately.

An endpoint completely shut in by walls or grid edges is reported as
unreachable without searching at all.

## Layout

- `main.py` — the whole program; run as `python3 -P -s main.py`. It
  reads the single `.in` file in `$MAKEFUN_INPUT_DIR` (default
  `/input`) and writes the matching `.out` file in
  `$MAKEFUN_OUTPUT_DIR` (default `/output`).

## License

MIT — see `LICENSE`.
