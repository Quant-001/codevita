# strange_string.py
import sys
from functools import lru_cache


def ordered_cost(S, pieces, costs):
    """Y: min cost when each piece must be used in its original letter order.

    Greedily match as many letters of S as possible from position j with each
    piece. Matching more never hurts, so only these maximal transitions are needed.
    """
    L = len(S)
    INF = float("inf")
    dist = [INF] * (L + 1)
    dist[0] = 0

    def advance(p, j):
        k = j
        for ch in p:
            if k < L and ch == S[k]:
                k += 1
        return k

    for j in range(L):
        if dist[j] == INF:
            continue
        for p, c in zip(pieces, costs):
            nk = advance(p, j)
            if nk > j and dist[j] + c < dist[nk]:
                dist[nk] = dist[j] + c
    return dist[L]


def rearranged_cost(S, pieces, costs):
    """X: min cost when letters in a piece may be reordered.

    Each piece then supplies a multiset of letters, so we need a cheapest cover
    of S's letter counts. Branch on a piece that supplies the first still-needed letter.
    """
    # Keep only the cheapest piece for each letter-count vector.
    best_by_vec = {}
    for p, c in zip(pieces, costs):
        vec = [0] * 26
        for ch in p:
            vec[ord(ch) - 97] += 1
        key = tuple(vec)
        if key not in best_by_vec or c < best_by_vec[key]:
            best_by_vec[key] = c
    items = list(best_by_vec.items())

    need0 = [0] * 26
    for ch in S:
        need0[ord(ch) - 97] += 1

    @lru_cache(maxsize=None)
    def solve(need):
        first = next((a for a in range(26) if need[a] > 0), None)
        if first is None:
            return 0
        best = float("inf")
        for vec, c in items:
            if vec[first] == 0:
                continue
            nxt = tuple(max(0, need[a] - vec[a]) for a in range(26))
            cand = c + solve(nxt)
            if cand < best:
                best = cand
        return best

    return solve(tuple(need0))


def main():
    tokens = sys.stdin.read().split()
    S = tokens[0]
    n = int(tokens[1])
    pieces = tokens[2:2 + n]
    costs = list(map(int, tokens[2 + n:2 + 2 * n]))

    Y = ordered_cost(S, pieces, costs)
    X = rearranged_cost(S, pieces, costs)
    print(int(Y - X))


if __name__ == "__main__":
    main()