"""Shortest Path Blitz: exact single-source shortest paths, fast.

Reads the single case in /input/<id>.in and writes answers to
/output/<id>.out, one per query: the exact minimum total weight from s
to t (arbitrary-precision integer), or -1 when t is unreachable.

Method: parse all integers at once, build adjacency lists, group the
queries by source, and run one Dijkstra per distinct source (weights
are non-negative, zero included), stopping as soon as every target
asked from that source is settled.  Two engines share that skeleton:

* a binary heap of packed integers (distance << 15 | node; node ids
  are below 25,000 < 2**15), cheaper to push/pop than tuples;
* when every weight is at most 64, Dial's circular-bucket Dijkstra,
  which replaces heap operations with bucket appends/pops.

The distance array is allocated once and only the nodes a search
touched are reset afterwards, so cases with hundreds of sources over
small components do not pay for a fresh N-entry list per source.
Self-loops are dropped while building the graph: with non-negative
weights they can never shorten a path.
"""

import os
import sys
from heapq import heappop, heappush

INF = float("inf")


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    n, m, q = nums[0], nums[1], nums[2]
    i = 3
    if m == 0:  # no edges: only s == t is reachable, at cost 0
        answers = []
        append = answers.append
        for _ in range(q):
            append(0 if nums[i] == nums[i + 1] else -1)
            i += 2
        return "\n".join(map(str, answers)) + "\n"

    adj = [[] for _ in range(n)]
    max_w = 0
    for _ in range(m):
        u, v, w = nums[i], nums[i + 1], nums[i + 2]
        i += 3
        if u != v:
            adj[u].append((v, w))
            if w > max_w:
                max_w = w

    # Group query indices by source so each source is searched once.
    by_source = {}
    for idx in range(q):
        s, t = nums[i], nums[i + 1]
        i += 2
        group = by_source.get(s)
        if group is None:
            by_source[s] = [(t, idx)]
        else:
            group.append((t, idx))

    answers = [-1] * q
    dist = [INF] * n
    is_target = bytearray(n)
    dial = max_w <= 64
    buckets = [[] for _ in range(max_w + 1)] if dial else None
    size = max_w + 1

    for s, group in by_source.items():
        targets = {t for t, _ in group}
        for t in targets:
            is_target[t] = 1
        remaining = len(targets)
        dist[s] = 0
        touched = [s]
        touched_append = touched.append

        if dial:
            buckets[0].append(s)
            queued = 1
            cur = 0
            bi = 0  # bucket index of cur
            while queued:
                bucket = buckets[bi]
                while bucket:
                    u = bucket.pop()
                    queued -= 1
                    if dist[u] != cur:
                        continue
                    if is_target[u]:
                        is_target[u] = 0
                        remaining -= 1
                        if not remaining:
                            break
                    for v, w in adj[u]:
                        nd = cur + w
                        dv = dist[v]
                        if nd < dv:
                            if dv is INF:
                                touched_append(v)
                            dist[v] = nd
                            j = bi + w
                            if j >= size:
                                j -= size
                            buckets[j].append(v)
                            queued += 1
                if not remaining:
                    break
                cur += 1
                bi += 1
                if bi == size:
                    bi = 0
            for bucket in buckets:  # drop leftovers after early exit
                del bucket[:]
        else:
            heap = [s]  # packed key: (distance << 15) | node
            while heap:
                key = heappop(heap)
                d = key >> 15
                u = key & 32767
                if d != dist[u]:
                    continue
                if is_target[u]:
                    is_target[u] = 0
                    remaining -= 1
                    if not remaining:
                        break
                for v, w in adj[u]:
                    nd = d + w
                    dv = dist[v]
                    if nd < dv:
                        if dv is INF:
                            touched_append(v)
                        dist[v] = nd
                        heappush(heap, (nd << 15) | v)

        for t, idx in group:
            d = dist[t]
            if d is not INF:
                answers[idx] = d
        for t in targets:  # clear marks of targets never settled
            is_target[t] = 0
        for node in touched:
            dist[node] = INF
    return "\n".join(map(str, answers)) + "\n"


def main():
    try:
        names = [name for name in os.listdir("/input") if name.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join("/input", name), "rb") as fh:
            data = fh.read()
        out = solve(data)
        os.makedirs("/output", exist_ok=True)
        out_path = os.path.join("/output", name[:-3] + ".out")
        with open(out_path, "w") as fh:
            fh.write(out)
    elif len(sys.argv) > 2:  # local testing: main.py in out
        with open(sys.argv[1], "rb") as fh:
            data = fh.read()
        with open(sys.argv[2], "w") as fh:
            fh.write(solve(data))


if __name__ == "__main__":
    main()
