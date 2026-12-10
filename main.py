"""Exact minimum spanning tree weight, built for speed.

Reads the single graph file in /input and writes the answer to /output.
Kruskal's algorithm over edges ordered by weight:

* The whole input is parsed in C.  For large inputs the whitespace is
  translated to commas and the result is handed to json's C scanner,
  which builds the integer list faster than split()+int(); small
  inputs take the plain split()+int() path and skip the json import.
* Edges are never materialised as tuples.  The three columns are
  sliced out of the flat integer list and an index list is sorted
  with the weight column as key, so the sort compares plain ints.
* Union-find is iterative with path halving and union by size, and
  the scan stops as soon as the tree has n-1 edges.  An edge whose
  endpoints already share a parent pointer (loops included) is
  skipped without either find.
* On a dense graph (far more edges than vertices) only a light
  slice of the edges can matter: a sample of the weights picks a
  threshold, just the edges at or under it are sorted and scanned,
  and the full sort runs only if that slice fails to connect.
"""

import os

_TABLE = bytes.maketrans(b" \n", b",,")


def scan(n, us, vs, ws, order):
    """Kruskal scan of edge indices in weight order.

    Returns the MST weight, or -1 if these edges do not connect
    all n vertices.
    """
    parent = list(range(n))
    size = [1] * n
    total = 0
    need = n - 1
    for i in order:
        u = us[i]
        v = vs[i]
        pu = parent[u]
        pv = parent[v]
        if pu == pv:
            # Same parent pointer: already one component (or a loop).
            continue
        while pu != u:
            parent[u] = parent[pu]
            u = pu
            pu = parent[u]
        while pv != v:
            parent[v] = parent[pv]
            v = pv
            pv = parent[v]
        if u != v:
            if size[u] < size[v]:
                parent[u] = v
                size[v] += size[u]
            else:
                parent[v] = u
                size[u] += size[v]
            total += ws[i]
            need -= 1
            if not need:
                break
    return total if not need else -1


def solve(data):
    # Header first: two cheap answers need no full parse.
    head = data[: data.find(b"\n")].split()
    n = int(head[0])
    m = int(head[1])
    if n == 1:
        return 0
    if m < n - 1:
        return -1

    if len(data) > 65536:
        from json import loads

        body = data.translate(_TABLE)
        if body.endswith(b","):
            body = body[:-1]
        nums = loads(b"[" + body + b"]")
    else:
        nums = list(map(int, data.split()))

    us = nums[2::3]
    vs = nums[3::3]
    ws = nums[4::3]
    del nums

    if m > 6 * (n - 1):
        # Dense: the tree is built from the lightest few edges per
        # vertex, so sort only a light slice picked by a sampled
        # threshold.  If the slice cannot connect the graph, fall
        # through to the full sort below.
        sample = sorted(ws[:: m // 2048 or 1])
        rank = len(sample) * (8 * (n - 1) + 512) // m
        threshold = sample[min(rank, len(sample) - 1)]
        light = [i for i, w in enumerate(ws) if w <= threshold]
        light.sort(key=ws.__getitem__)
        answer = scan(n, us, vs, ws, light)
        if answer != -1 or len(light) == m:
            return answer

    order = list(range(m))
    order.sort(key=ws.__getitem__)
    return scan(n, us, vs, ws, order)


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()
    answer = solve(data)
    out_name = name.rsplit(".", 1)[0] + ".out"
    with open("/output/" + out_name, "w") as f:
        f.write(str(answer) + "\n")


main()
