import sys


def solve():
    data = sys.stdin.read().split()
    if not data:
        return

    it = iter(data)
    N = int(next(it))
    M = int(next(it))
    L = int(next(it))

    vertical = [[False] * M for _ in range(N + 1)]
    horizontal = [[False] * (M + 1) for _ in range(N)]

    for _ in range(L):
        x1, y1, x2, y2 = (int(next(it)) for _ in range(4))

        if x1 == x2:
            for y in range(min(y1, y2), max(y1, y2)):
                vertical[x1][y] = True
        elif y1 == y2:
            for x in range(min(x1, x2), max(x1, x2)):
                horizontal[x][y1] = True

    R = int(next(it))
    words = list(it)

    visited = [[False] * M for _ in range(N)]
    boxes = []

    for x in range(N):
        for y in range(M):
            if visited[x][y]:
                continue

            stack = [(x, y)]
            visited[x][y] = True
            cells = []

            while stack:
                cx, cy = stack.pop()
                cells.append((cx, cy))

                neighbors = [
                    (cx - 1, cy, vertical[cx][cy]),
                    (cx + 1, cy, vertical[cx + 1][cy]),
                    (cx, cy - 1, horizontal[cx][cy]),
                    (cx, cy + 1, horizontal[cx][cy + 1])
                ]

                for nx, ny, wall in neighbors:
                    if (0 <= nx < N and 0 <= ny < M
                            and not wall and not visited[nx][ny]):
                        visited[nx][ny] = True
                        stack.append((nx, ny))

            min_x = min(cx for cx, cy in cells)
            max_x = max(cx for cx, cy in cells) + 1
            min_y = min(cy for cx, cy in cells)
            max_y = max(cy for cx, cy in cells) + 1

            if len(cells) != (max_x - min_x) * (max_y - min_y):
                raise ValueError("A region is not rectangular")

            boxes.append((min_x, min_y, max_x, max_y))

    # Input strings are assigned from bottom to top,
    # left to right within each row.
    boxes.sort(key=lambda b: (b[1], b[0]))

    if len(boxes) != len(words):
        raise ValueError("Number of boxes and strings does not match")

    word_by_box = {box: words[i] for i, box in enumerate(boxes)}

    # Rank by area descending, then x ascending, then y ascending.
    ranked = sorted(
        boxes,
        key=lambda b: (
            -(b[2] - b[0]) * (b[3] - b[1]),
            b[0],
            b[1]
        )
    )

    word = word_by_box[ranked[R - 1]]
    print(sum(ord(ch) for ch in word))


if __name__ == "__main__":
    solve()
