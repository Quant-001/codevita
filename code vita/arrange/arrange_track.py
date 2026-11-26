import sys

def main():
    data = sys.stdin.read().split()
    n, m = int(data[0]), int(data[1])
    s = ''.join(data[2:])                     # works with or without spaces
    g = [s[i * n:(i + 1) * n] for i in range(n)]
    k = n // m
    INF = float('inf')

    # cut the plan into sheets
    sheets = []
    for i in range(k):
        for j in range(k):
            sheets.append(tuple(g[i * m + r][j * m:(j + 1) * m] for r in range(m)))

    def rotate(sh):
        return tuple(''.join(col) for col in zip(*sh[::-1]))

    rots = []
    for sh in sheets:
        lst = [sh]
        for _ in range(3):
            lst.append(rotate(lst[-1]))
        rots.append(lst)

    sid = next(i for i, sh in enumerate(sheets) if any('S' in r for r in sh))
    did = next(i for i, sh in enumerate(sheets) if any('D' in r for r in sh))
    goal = (k - 1, k - 1)

    # BFS inside one sheet (track may not run along the sheet's edge)
    bcache = {}
    def bfs(si, ro, start):
        key = (si, ro, start)
        if key in bcache:
            return bcache[key]
        grid = rots[si][ro]
        dist = {start: 0}
        q = [start]
        for r, c in q:
            for dr, dc in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                nr, nc = r + dr, c + dc
                if not (0 <= nr < m and 0 <= nc < m):
                    continue
                if grid[nr][nc] == 'L' or (nr, nc) in dist:
                    continue
                if dr == 0 and r in (0, m - 1):
                    continue
                if dc == 0 and c in (0, m - 1):
                    continue
                dist[(nr, nc)] = dist[(r, c)] + 1
                q.append((nr, nc))
        bcache[key] = dist
        return dist

    # exits of a sheet: (dr, dc, entry cell in neighbour, cost)
    ecache = {}
    def exits(si, ro, entry):
        key = (si, ro, entry)
        if key in ecache:
            return ecache[key]
        res = []
        for (r, c), d in bfs(si, ro, entry).items():
            if r == 0:
                res.append((-1, 0, (m - 1, c), d + 1))
            if r == m - 1:
                res.append((1, 0, (0, c), d + 1))
            if c == 0:
                res.append((0, -1, (r, m - 1), d + 1))
            if c == m - 1:
                res.append((0, 1, (r, 0), d + 1))
        ecache[key] = res
        return res

    def dist_to_D(ro, entry):
        grid = rots[did][ro]
        if grid[entry[0]][entry[1]] == 'L':
            return INF
        best = INF
        for (r, c), d in bfs(did, ro, entry).items():
            if grid[r][c] == 'D':
                best = min(best, d)
        return best

    edge_cells = [(r, c) for r in range(m) for c in range(m)
                  if r in (0, m - 1) or c in (0, m - 1)]

    # sheet classes: identical sheets (up to rotation) are interchangeable
    pool = [i for i in range(k * k) if i != sid and i != did
            and any('T' in row for row in sheets[i])]
    classes = {}
    for i in pool:
        key = min(rots[i])
        classes.setdefault(key, []).append(i)
    class_list = []
    for key, members in classes.items():
        distinct = []
        seen = set()
        for ro in range(4):
            if rots[members[0]][ro] not in seen:
                seen.add(rots[members[0]][ro])
                distinct.append(ro)
        class_list.append((members, distinct))

    # relaxed graph (ignores "each sheet used once") -> lower bounds
    relax = {e: {} for e in edge_cells}
    for e in edge_cells:
        for members, distinct in class_list:
            x = members[0]
            for ro in distinct:
                if rots[x][ro][e[0]][e[1]] == 'L':
                    continue
                for dr, dc, ne, w in exits(x, ro, e):
                    kk = (dr, dc, ne)
                    if w < relax[e].get(kk, INF):
                        relax[e][kk] = w
    relax_list = {e: [(dr, dc, ne, w) for (dr, dc, ne), w in relax[e].items()]
                  for e in edge_cells}

    HG = {e: min(dist_to_D(ro, e) for ro in range(4)) for e in edge_cells}
    H = {}
    for i in range(k):
        for j in range(k):
            for e in edge_cells:
                H[(i, j, e)] = HG[e] if (i, j) == goal else INF
    changed = True
    while changed:
        changed = False
        for i in range(k):
            for j in range(k):
                if (i, j) == goal:
                    continue
                for e in edge_cells:
                    cur = H[(i, j, e)]
                    for dr, dc, ne, w in relax_list[e]:
                        ni, nj = i + dr, j + dc
                        if not (0 <= ni < k and 0 <= nj < k) or (ni, nj) == (0, 0):
                            continue
                        v = w + H[(ni, nj, ne)]
                        if v < cur:
                            cur = v
                    if cur < H[(i, j, e)]:
                        H[(i, j, e)] = cur
                        changed = True

    best = [INF]
    sys.setrecursionlimit(10000)

    def dfs(pos, si, ro, entry, cost, used, visited):
        if pos == goal:
            d = dist_to_D(ro, entry)
            if cost + d < best[0]:
                best[0] = cost + d
            return
        opts = []
        for dr, dc, ne, w in exits(si, ro, entry):
            np_ = (pos[0] + dr, pos[1] + dc)
            if not (0 <= np_[0] < k and 0 <= np_[1] < k) or np_ in visited:
                continue
            nc = cost + w
            lb = nc + H[(np_[0], np_[1], ne)]
            if lb < best[0]:
                opts.append((lb, np_, ne, nc))
        opts.sort()
        for lb, np_, ne, nc in opts:
            if lb >= best[0]:
                break
            visited.add(np_)
            if np_ == goal:
                for ro2 in range(4):
                    if rots[did][ro2][ne[0]][ne[1]] != 'L':
                        dfs(np_, did, ro2, ne, nc, used, visited)
            else:
                for members, distinct in class_list:
                    x = -1
                    for mem in members:
                        if not (used >> mem) & 1:
                            x = mem
                            break
                    if x < 0:
                        continue
                    for ro2 in distinct:
                        if rots[x][ro2][ne[0]][ne[1]] == 'L':
                            continue
                        dfs(np_, x, ro2, ne, nc, used | (1 << x), visited)
            visited.discard(np_)

    for ro in range(4):
        grid = rots[sid][ro]
        for r in range(m):
            for c in range(m):
                if grid[r][c] == 'S':
                    dfs((0, 0), sid, ro, (r, c), 0, 1 << sid, {(0, 0)})

    print(best[0] if best[0] != INF else -1)

main()
