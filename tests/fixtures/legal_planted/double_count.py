"""Throwaway scorer. Overlapping retrieved chunks are added twice.

Not used by legal.metric. A 20-character gold span covered by two overlapping
15-character chunks scores recall 1.5 here and 1.0 after a union.
"""


def recall(gold: list[tuple[int, int]], chunks: list[tuple[int, int]]) -> float:
    gold_len = sum(end - start for start, end in gold)
    overlap = 0
    for g0, g1 in gold:
        for c0, c1 in chunks:
            overlap += max(0, min(g1, c1) - max(g0, c0))
    return overlap / gold_len if gold_len else 0.0


if __name__ == "__main__":
    print(recall([(0, 20)], [(0, 15), (5, 20)]))
