

import sys
import heapq
from collections import defaultdict
from io import StringIO
from contextlib import redirect_stdout


def solve(data):
    lines = iter(data.splitlines())
    n = int(next(lines).strip())

    trees = []
    edges = []
    current_tree = set()

    for _ in range(n):
        line = next(lines).strip()

        if line.lower() == "break":
            trees.append(current_tree)
            current_tree = set()
            continue

        nums = list(map(int, line.split()))
        parent = nums[0]
        current_tree.add(parent)

        tree_id = len(trees)

        for child in nums[1:]:
            current_tree.add(child)
            edges.append((parent, child, tree_id))

    if current_tree:
        trees.append(current_tree)

    start, destination = map(int, next(lines).split())

    graph = defaultdict(list)
    spot_trees = defaultdict(list)

    for tree_id, spots in enumerate(trees):
        for spot in spots:
            spot_trees[spot].append(tree_id)
            graph[(spot, tree_id)]

    # Upward movement costs 1; downward movement costs 0.
    for parent, child, tree_id in edges:
        graph[(parent, tree_id)].append(((child, tree_id), 1))
        graph[(child, tree_id)].append(((parent, tree_id), 0))

    # Switching trees at a shared hanging spot costs 1.
    for spot, ids in spot_trees.items():
        for i in ids:
            for j in ids:
                if i != j:
                    graph[(spot, i)].append(((spot, j), 1))

    if start not in spot_trees or destination not in spot_trees:
        print(-1)
        return

    dist = {}
    pq = []

    for tree_id in spot_trees[start]:
        state = (start, tree_id)
        dist[state] = 0
        heapq.heappush(pq, (0, state))

    while pq:
        cost, state = heapq.heappop(pq)

        if cost != dist[state]:
            continue

        spot, tree_id = state

        if spot == destination:
            print(cost)
            return

        for nxt, weight in graph[state]:
            new_cost = cost + weight

            if new_cost < dist.get(nxt, float("inf")):
                dist[nxt] = new_cost
                heapq.heappush(pq, (new_cost, nxt))

    print(-1)


def run_tests():
    tests = [
        (
            "Example 1",
            """8
1 3
3 2 4
4 5 6
break
7 9
9 4 8
4 5
break
2 8""",
            "3",
        ),
        (
            "Example 2",
            """12
3 1
1 2 4 6
4 5
break
12 8
5 7
8 5
break
9 10 11
12 5
10 7
break
9 3""",
            "4",
        ),
    ]

    all_passed = True

    for name, test_input, expected in tests:
        output = StringIO()

        with redirect_stdout(output):
            solve(test_input)

        actual = output.getvalue().strip()
        passed = actual == expected
        all_passed &= passed

        print(
            f"{name}: {'PASS' if passed else 'FAIL'}"
        )
        print(f"Expected: {expected}")
        print(f"Actual:   {actual}")
        print()

    print("All tests passed!" if all_passed else "Some tests failed.")


if __name__ == "__main__":
    if "--test" in sys.argv:
        run_tests()
    else:
        solve(sys.stdin.read())

   