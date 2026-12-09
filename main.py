# Shortest Path Blitz - fastest solver
# Strategy (see STUDY.md): one Dijkstra per distinct source, early exit when
# that source's targets are all settled; heap keys packed into a single int
# (dist<<15 | node) so heapq compares ints, never tuples; adjacency as flat
# packed ints (weight<<15 | node); distances version-stamped so no O(N)
# re-init per source; queries grouped by source and de-duplicated by target.
import os
from heapq import heappush, heappop

INF = 1 << 62
MASK = 32767  # nodes < 25000 < 2**15


def main():
    names = os.listdir('/input')
    name = names[0]
    with open('/input/' + name, 'rb') as f:
        data = f.read()
    nums = list(map(int, data.split()))
    n = nums[0]; m = nums[1]; q = nums[2]
    adj = [[] for _ in range(n)]
    for u, v, w in zip(nums[3:3+3*m:3], nums[4:4+3*m:3], nums[5:5+3*m:3]):
        adj[u].append((w << 15) | v)

    # group queries by source; de-duplicate targets per source
    by_src = {}
    base = 3 + 3 * m
    for qi, (s, t) in enumerate(zip(nums[base::2], nums[base+1::2])):
        d = by_src.get(s)
        if d is None:
            by_src[s] = {t: [qi]}
        else:
            lst = d.get(t)
            if lst is None:
                d[t] = [qi]
            else:
                lst.append(qi)

    ans = [-1] * q
    dist = [0] * n
    seen = [0] * n
    stamp = 0

    for s, tgts in by_src.items():
        # s == t answers are 0 without any search
        self_q = tgts.pop(s, None)
        if self_q is not None:
            for qi in self_q:
                ans[qi] = 0
        if not tgts:
            continue
        if not adj[s]:
            continue  # every remaining target unreachable: stays -1
        stamp += 1
        remaining = len(tgts)
        dist[s] = 0
        seen[s] = stamp
        heap = [s]  # dist 0 packed: (0 << 15) | s
        push = heappush
        pop = heappop
        while heap:
            key = pop(heap)
            d = key >> 15
            u = key & MASK
            if seen[u] != stamp or d != dist[u]:
                continue
            if u in tgts:
                dd = d
                for qi in tgts[u]:
                    ans[qi] = dd
                remaining -= 1
                if remaining == 0:
                    break
            for e in adj[u]:
                v = e & MASK
                nd = d + (e >> 15)
                if seen[v] != stamp or nd < dist[v]:
                    dist[v] = nd
                    seen[v] = stamp
                    push(heap, (nd << 15) | v)

    os.makedirs('/output', exist_ok=True)
    out_name = os.path.splitext(name)[0] + '.out'
    with open('/output/' + out_name, 'wb') as f:
        f.write('\n'.join(map(str, ans)).encode())
        f.write(b'\n')


main()
