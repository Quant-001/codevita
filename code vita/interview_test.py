def solve():
    time = input().strip()
    X, Y = map(int, input().split())

    segments = [
        0b1111110,  # 0
        0b0110000,  # 1
        0b1101101,  # 2
        0b1111001,  # 3
        0b0110011,  # 4
        0b1011011,  # 5
        0b1011111,  # 6
        0b1110000,  # 7
        0b1111111,  # 8
        0b1111011   # 9
    ]

    original_digits = [int(ch) for ch in time if ch != ':']
    h0, m0 = map(int, time.split(':'))

    def segment_difference(a, b):
        return sum((segments[x] ^ segments[y]).bit_count() for x, y in zip(a, b))

    best_cost = float('inf')
    answer = None

    for h in range(12):
        for m in range(60):
            candidate = f"{h:02d}:{m:02d}"
            digits = [int(ch) for ch in candidate if ch != ':']

            if segment_difference(original_digits, digits) != 1:
                continue

            hour_diff = abs(h - h0)
            hour_diff = min(hour_diff, 12 - hour_diff)

            minute_diff = abs(m - m0)
            minute_diff = min(minute_diff, 60 - minute_diff)

            cost = hour_diff * 60 * X + minute_diff * Y

            if cost < best_cost:
                best_cost = cost
                answer = candidate

    if answer is None:
        print("No closest valid time possible")
    else:
        print(answer)

if __name__ == "__main__":
    solve()