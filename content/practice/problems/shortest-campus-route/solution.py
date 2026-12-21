def campus_route(n, paths, start, end):
    from collections import deque
    graph = [[] for _ in range(n)]
    for a, b in paths:
        graph[a].append(b)
        graph[b].append(a)
    queue = deque([(start, 0)])
    visited = {start}
    while queue:
        node, distance = queue.popleft()
        if node == end:
            return distance
        for other in graph[node]:
            if other not in visited:
                visited.add(other)
                queue.append((other, distance + 1))
    return -1
