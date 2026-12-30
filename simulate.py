"""Read the included IOS templates and model post-convergence shortest paths."""
import heapq
from ipaddress import IPv4Interface
from pathlib import Path
import re

ROOT = Path(__file__).parent


def load():
    links, graph, lans = {}, {}, {}
    for rid in range(1, 4):
        name = f'R{rid}'
        cfg = (ROOT / (name + '.txt')).read_text()
        if 'passive-interface GigabitEthernet0/0' not in cfg:
            raise ValueError(f'{name}: LAN must be passive')
        graph[name] = {}
        for port, addr, mask, cost in re.findall(
            r'interface GigabitEthernet0/(\d+)\s+ip address ([\d.]+) ([\d.]+)\s+ip ospf cost (\d+)\s+no shutdown', cfg
        ):
            ip = IPv4Interface(f'{addr}/{mask}')
            net = ip.network
            if f'network {net.network_address} {net.hostmask} area 0' not in cfg:
                raise ValueError(f'{name}: missing area 0 for {net}')
            if port == '0':
                lans[name] = (str(net), int(cost))
            else:
                links.setdefault(net, []).append((name, ip.ip, int(cost)))
    if len(links) != 3 or len(lans) != 3:
        raise ValueError('Expected three transit networks and three LANs')
    for net, ends in links.items():
        if len(ends) != 2 or {x[1] for x in ends} != set(net.hosts()):
            raise ValueError(f'{net}: invalid point-to-point addressing')
        (a, _, ca), (b, _, cb) = ends
        graph[a][b], graph[b][a] = ca, cb
    return graph, lans


def route(graph, lans, start, dest, down=()):
    blocked = {frozenset(pair) for pair in down}
    queue, seen = [(0, start, [start])], set()
    while queue:
        cost, node, path = heapq.heappop(queue)
        if node in seen:
            continue
        seen.add(node)
        if node == dest:
            return path, cost + lans[dest][1]
        for peer, weight in graph[node].items():
            if peer not in seen and frozenset((node, peer)) not in blocked:
                heapq.heappush(queue, (cost + weight, peer, path + [peer]))
    return None


if __name__ == '__main__':
    graph, lans = load()
    print('Destination', lans['R2'][0])
    for label, down in [('Normal', []), ('Direct link down', [('R1', 'R2')]),
                        ('R1 isolated', [('R1', 'R2'), ('R1', 'R3')]), ('Restored', [])]:
        result = route(graph, lans, 'R1', 'R2', down)
        print(label, '->'.join(result[0]) + f' metric {result[1]}' if result else 'unreachable')
