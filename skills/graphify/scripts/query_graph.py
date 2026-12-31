#!/usr/bin/env python3
"""Query graphify-out/graph.json with NetworkX when the graphify CLI is unavailable.

Run from the project root with the interpreter in graphify-out/.graphify_python.
"""
import argparse
import json
import sys
from pathlib import Path


def load():
    path = Path('graphify-out/graph.json')
    if not path.exists():
        sys.exit('ERROR: No graph found. Run /graphify <path> first to build the graph.')
    from networkx.readwrite import json_graph
    return json_graph.node_link_graph(json.loads(path.read_text(encoding='utf-8')), edges='links')


def label(graph, node):
    return graph.nodes[node].get('label', node)


def edge_data(graph, a, b):
    raw = graph[a][b]
    return next(iter(raw.values()), {}) if graph.is_multigraph() else raw


def rank(graph, terms):
    """(score, node) pairs, best label match first."""
    return sorted(((sum(1 for t in terms if t in graph.nodes[n].get('label', '').lower()), n)
                   for n in graph.nodes()), reverse=True)


def find_node(graph, text):
    ranked = rank(graph, text.lower().split())
    return ranked[0][1] if ranked and ranked[0][0] > 0 else None


def cmd_query(graph, args):
    terms = [t.lower() for t in args.question.split() if len(t) > 3]
    start = [n for score, n in rank(graph, terms) if score > 0][:3]
    if not start:
        print('No matching nodes found for query terms:', terms)
        return
    nodes, edges = set(), []
    if args.dfs:
        # Follow one path as deep as possible, at most 6 hops.
        stack = [(n, 0) for n in reversed(start)]
        while stack:
            node, depth = stack.pop()
            if node in nodes or depth > 6:
                continue
            nodes.add(node)
            for neighbor in graph.neighbors(node):
                if neighbor not in nodes:
                    stack.append((neighbor, depth + 1))
                    edges.append((node, neighbor))
    else:
        # Explore all neighbours layer by layer, 3 layers deep.
        nodes = set(start)
        frontier = set(start)
        for _ in range(3):
            following = set()
            for node in frontier:
                for neighbor in graph.neighbors(node):
                    if neighbor not in nodes:
                        following.add(neighbor)
                        edges.append((node, neighbor))
            nodes |= following
            frontier = following

    def relevance(node):
        return sum(1 for t in terms if t in graph.nodes[node].get('label', '').lower())

    lines = [f"Traversal: {'DFS' if args.dfs else 'BFS'} | Start: {[label(graph, n) for n in start]} | {len(nodes)} nodes"]
    for node in sorted(nodes, key=relevance, reverse=True):
        d = graph.nodes[node]
        lines.append(f"  NODE {label(graph, node)} [src={d.get('source_file', '')} loc={d.get('source_location', '')}]")
    for a, b in edges:
        if a in nodes and b in nodes:
            d = edge_data(graph, a, b)
            lines.append(f"  EDGE {label(graph, a)} --{d.get('relation', '')} [{d.get('confidence', '')}]--> {label(graph, b)}")
    output = '\n'.join(lines)
    limit = args.budget * 4  # about 4 characters per token
    if len(output) > limit:
        output = output[:limit] + f'\n... (truncated at ~{args.budget} token budget - use --budget N for more)'
    print(output)


def cmd_path(graph, args):
    import networkx as nx
    source, target = find_node(graph, args.source), find_node(graph, args.target)
    if not source or not target:
        print(f'Could not find nodes matching: {args.source!r} or {args.target!r}')
        return
    try:
        path = nx.shortest_path(graph, source, target)
    except nx.NetworkXNoPath:
        print(f'No path found between {args.source!r} and {args.target!r}')
        return
    print(f'Shortest path ({len(path) - 1} hops):')
    for a, b in zip(path, path[1:]):
        d = edge_data(graph, a, b)
        print(f"  {label(graph, a)} --{d.get('relation', '')}--> [{d.get('confidence', '')}]")
    print(f'  {label(graph, path[-1])}')


def cmd_explain(graph, args):
    node = find_node(graph, args.node)
    if not node:
        print(f'No node matching {args.node!r}')
        return
    d = graph.nodes[node]
    print(f'NODE: {label(graph, node)}')
    print(f"  source: {d.get('source_file', 'unknown')}")
    print(f"  type: {d.get('file_type', 'unknown')}")
    print(f'  degree: {graph.degree(node)}')
    print('\nCONNECTIONS:')
    for neighbor in graph.neighbors(node):
        e = edge_data(graph, node, neighbor)
        print(f"  --{e.get('relation', '')}--> {label(graph, neighbor)} [{e.get('confidence', '')}] "
              f"({graph.nodes[neighbor].get('source_file', '')})")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest='command', required=True)
    sub = commands.add_parser('query', help='BFS (default) or DFS from the best-matching nodes')
    sub.set_defaults(run=cmd_query)
    sub.add_argument('question')
    sub.add_argument('--dfs', action='store_true')
    sub.add_argument('--budget', type=int, default=2000, help='output cap in tokens')
    sub = commands.add_parser('path', help='shortest path between two concepts')
    sub.set_defaults(run=cmd_path)
    sub.add_argument('source')
    sub.add_argument('target')
    sub = commands.add_parser('explain', help='one node and its connections')
    sub.set_defaults(run=cmd_explain)
    sub.add_argument('node')
    args = parser.parse_args()
    args.run(load(), args)


if __name__ == '__main__':
    main()
