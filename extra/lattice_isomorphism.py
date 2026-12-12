#!/usr/bin/env python3
"""
Додаткове завдання: Ізоморфізм ґраток та булеві алгебри.
Перевіряє, чи є скінченна ЧВМ (задана діаграмою Гассе) булевою алгеброю B_k,
і якщо так — відповідає на запити SUP, INF, COMP за O(1).
"""

import sys
from collections import deque


def solve() -> None:
    data = sys.stdin.buffer.read().split()
    if not data:
        return

    it = iter(data)
    n = int(next(it))
    m = int(next(it))
    q = int(next(it))

    # 1. Булева алгебра B_k має рівно n = 2^k вершин (k >= 1) та m = k * 2^(k-1) ребер.
    if n < 2 or (n & (n - 1)) != 0:
        sys.stdout.write("NO\n")
        return

    k = n.bit_length() - 1
    if m != k * (n >> 1):
        sys.stdout.write("NO\n")
        return

    adj = [[] for _ in range(n)]
    in_deg = [0] * n
    edges_u = [0] * m
    edges_v = [0] * m

    for i in range(m):
        u = int(next(it))
        v = int(next(it))
        if u == v or u < 0 or u >= n or v < 0 or v >= n:
            sys.stdout.write("NO\n")
            return
        edges_u[i] = u
        edges_v[i] = v
        adj[u].append(v)
        in_deg[v] += 1

    # 2. Знаходимо єдиний найменший елемент (in_deg == 0).
    roots = [v for v in range(n) if in_deg[v] == 0]
    if len(roots) != 1:
        sys.stdout.write("NO\n")
        return

    bot = roots[0]
    if len(adj[bot]) != k:
        sys.stdout.write("NO\n")
        return

    # 3. Присвоюємо бітові маски за топологічним порядком (алгоритм Кана).
    mask = [0] * n
    is_atom = [False] * n
    for bit, atom in enumerate(adj[bot]):
        if is_atom[atom]:  # кратне ребро від bot
            sys.stdout.write("NO\n")
            return
        is_atom[atom] = True
        mask[atom] = 1 << bit

    rem_in = in_deg[:]
    queue = deque([bot])
    visited = 0

    while queue:
        u = queue.popleft()
        visited += 1
        mu = mask[u]
        for v in adj[u]:
            if u != bot:
                mask[v] |= mu
            rem_in[v] -= 1
            if rem_in[v] == 0:
                queue.append(v)

    if visited != n:
        sys.stdout.write("NO\n")
        return

    # 4. Перевіряємо бієктивність mask: V -> {0, ..., n - 1}.
    mask_to_node = [-1] * n
    for v in range(n):
        mv = mask[v]
        if mask_to_node[mv] != -1:
            sys.stdout.write("NO\n")
            return
        mask_to_node[mv] = v

    # 5. Перевіряємо, що кожне ребро є коректним ребром гіперкуба Q_k і немає кратних ребер.
    for u in range(n):
        seen = set()
        mu = mask[u]
        for v in adj[u]:
            if v in seen:
                sys.stdout.write("NO\n")
                return
            seen.add(v)
            mv = mask[v]
            diff = mv ^ mu
            if (mu & mv) != mu or diff == 0 or (diff & (diff - 1)) != 0:
                sys.stdout.write("NO\n")
                return

    # Оскільки mask — бієкція, немає кратних ребер, кожне ребро належить E(Q_k),
    # і |E| = m = |E(Q_k)|, граф ізоморфний діаграмі Гассе булевої алгебри B_k.
    full_mask = n - 1
    out = ["YES"]
    for _ in range(q):
        op = next(it)
        if op == b"SUP":
            u = int(next(it))
            v = int(next(it))
            out.append(str(mask_to_node[mask[u] | mask[v]]))
        elif op == b"INF":
            u = int(next(it))
            v = int(next(it))
            out.append(str(mask_to_node[mask[u] & mask[v]]))
        else:  # COMP
            u = int(next(it))
            out.append(str(mask_to_node[mask[u] ^ full_mask]))

    sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    solve()
