# MazeBytePath: a speed-optimized solver for shortest paths in grid mazes.
#
# Strategy, chosen per maze from its wall density and the Manhattan
# distance between S and E:
#   * No walls at all: the answer is the Manhattan distance.
#   * Sparse, large mazes whose shortest path cannot be much longer
#     than the Manhattan distance: breadth-first search over Python
#     integers used as bit sets, widening the whole reached area by
#     one step per level with a handful of C-speed big-integer ops.
#     A level cap and a frontier-width check abandon this search to
#     the byte search below if the maze turns out to be a winding
#     corridor where bit sets would lose.
#   * Everything else: bidirectional breadth-first search, one level
#     at a time from each end, over a padded byte grid. Visited cells
#     are marked in the grid itself (1 from S, 2 from E), so the inner
#     loop is four byte comparisons per cell with no bounds checks:
#     the padding row and the former newline column are walls, which
#     also stops moves wrapping around any edge.
import os

# Translation table mapping open cells to the bit '1' and every
# other byte (walls and newlines) to '0', for int(..., 2) parsing.
_BITS = bytes(49 if c in b".SE" else 48 for c in range(256))


def byte_search(chunk, width, start, exit_):
    """Bidirectional level-by-level BFS over a padded byte grid."""
    stride = width + 1
    grid = bytearray(b"#" * stride)
    grid += chunk.replace(b"\n", b"#")
    grid += b"#"
    grid += b"#" * stride
    s = stride + start
    e = stride + exit_
    grid[s] = 1
    grid[e] = 2
    front_a = [s]
    front_b = [e]
    dist_a = 0
    dist_b = 0
    g = grid
    while front_a and front_b:
        dist_a += 1
        new = []
        append = new.append
        for p in front_a:
            q = p - 1
            b = g[q]
            if b == 46:  # '.'
                g[q] = 1
                append(q)
            elif b == 2:
                return dist_a + dist_b
            q = p + 1
            b = g[q]
            if b == 46:
                g[q] = 1
                append(q)
            elif b == 2:
                return dist_a + dist_b
            q = p - stride
            b = g[q]
            if b == 46:
                g[q] = 1
                append(q)
            elif b == 2:
                return dist_a + dist_b
            q = p + stride
            b = g[q]
            if b == 46:
                g[q] = 1
                append(q)
            elif b == 2:
                return dist_a + dist_b
        front_a = new
        if not front_a:
            break
        dist_b += 1
        new = []
        append = new.append
        for p in front_b:
            q = p - 1
            b = g[q]
            if b == 46:
                g[q] = 2
                append(q)
            elif b == 1:
                return dist_a + dist_b
            q = p + 1
            b = g[q]
            if b == 46:
                g[q] = 2
                append(q)
            elif b == 1:
                return dist_a + dist_b
            q = p - stride
            b = g[q]
            if b == 46:
                g[q] = 2
                append(q)
            elif b == 1:
                return dist_a + dist_b
            q = p + stride
            b = g[q]
            if b == 46:
                g[q] = 2
                append(q)
            elif b == 1:
                return dist_a + dist_b
        front_b = new
    return -1


def bitset_search(chunk, width, start, exit_, cap):
    """Bit-set BFS; returns None if it gives up past the level cap.

    The maze bytes, translated to '0'/'1', parse as one big binary
    integer whose bits are the cells (newline bits are 0, so moves
    cannot wrap). Each level widens the frontier bit set by one
    step in the four directions at once.
    """
    stride = width + 1
    size = len(chunk)
    open_cells = int(chunk.translate(_BITS), 2)
    frontier = 1 << (size - 1 - start)
    target = 1 << (size - 1 - exit_)
    visited = frontier
    dist = 0
    while frontier:
        if frontier & target:
            return dist
        if dist >= cap:
            return None
        # A frontier only a few cells wide means a winding corridor:
        # widening the whole grid per step would lose to byte search.
        if dist and dist & 63 == 0 and frontier.bit_count() < 8:
            return None
        frontier = (
            (frontier << 1)
            | (frontier >> 1)
            | (frontier << stride)
            | (frontier >> stride)
        ) & open_cells & ~visited
        visited |= frontier
        dist += 1
    return -1


def solve(chunk):
    newline = chunk.find(b"\n")
    width = newline if newline >= 0 else len(chunk)
    stride = width + 1
    start = chunk.find(b"S")
    exit_ = chunk.find(b"E")
    s_row, s_col = divmod(start, stride)
    e_row, e_col = divmod(exit_, stride)
    manhattan = abs(s_row - e_row) + abs(s_col - e_col)
    if manhattan == 1:
        return 1
    walls = chunk.count(35)  # '#'
    if walls == 0:
        return manhattan
    # An endpoint shut in by walls (or edges) can never be reached.
    rows = (len(chunk) + 1) // stride
    for pos, row, col in ((start, s_row, s_col), (exit_, e_row, e_col)):
        if (
            (col == 0 or chunk[pos - 1] == 35)
            and (col == width - 1 or chunk[pos + 1] == 35)
            and (row == 0 or chunk[pos - stride] == 35)
            and (row == rows - 1 or chunk[pos + stride] == 35)
        ):
            return -1
    cells = len(chunk)
    # Bit sets win when the path is short relative to the grid:
    # sparse walls keep the shortest path near the Manhattan bound.
    if cells >= 30000 and manhattan <= 1150 and walls * 100 <= cells * 22:
        cap = manhattan + max(80, manhattan // 4)
        answer = bitset_search(chunk, width, start, exit_, cap)
        if answer is not None:
            return answer
    return byte_search(chunk, width, start, exit_)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as handle:
        data = handle.read()
    answers = [str(solve(chunk)) for chunk in data.rstrip(b"\n").split(b"\n\n")]
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as handle:
        handle.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
