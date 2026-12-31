#!/usr/bin/env python3
"""Deterministic steps of the Graphify build and update pipelines.

Run from the project root with the interpreter in graphify-out/.graphify_python.
All state lives in ./graphify-out. Steps that need the graphify package import it lazily.
"""
import argparse
import json
import os
import re
import shutil
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

OUT = Path('graphify-out')
CODE_EXTS = {
    '.py', '.ts', '.js', '.go', '.rs', '.java', '.cpp', '.c', '.rb', '.swift', '.kt', '.cs',
    '.scala', '.php', '.cc', '.cxx', '.hpp', '.h', '.kts', '.lua', '.toc', '.f', '.F', '.f90',
    '.F90', '.f95', '.F95', '.f03', '.F03', '.f08', '.F08',
}


def read(name, default=None):
    path = OUT / name
    if not path.exists():
        if default is not None:
            return default
        sys.exit(f'error: {path} is missing - run the earlier step first')
    return json.loads(path.read_text(encoding='utf-8'))


def write(name, data, indent=2):
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(json.dumps(data, indent=indent, ensure_ascii=False), encoding='utf-8')


def empty():
    return {'nodes': [], 'edges': [], 'hyperedges': [], 'input_tokens': 0, 'output_tokens': 0}


def remove(*names):
    for name in names:
        (OUT / name).unlink(missing_ok=True)


# --- build ---------------------------------------------------------------

def cmd_detect(args):
    from graphify.detect import detect
    result = detect(Path(args.path))
    write('.graphify_detect.json', result, indent=None)
    total = result.get('total_files', 0)
    if not total:
        sys.exit(f'No supported files found in {args.path}.')
    print(f"Corpus: {total} files, ~{result.get('total_words', 0):,} words")
    for kind, files in result.get('files', {}).items():
        if files:
            exts = ' '.join(e for e, _ in Counter(Path(f).suffix for f in files).most_common(5) if e)
            print(f'  {kind}: {len(files)} files ({exts})')
    if result.get('skipped_sensitive'):
        print(f"  skipped as sensitive: {len(result['skipped_sensitive'])} files")
    large = result.get('total_words', 0) > 2_000_000 or total > 500
    if result.get('warning') or large:
        print(f"WARNING: {result.get('warning') or 'large corpus - extraction will be slow and use many tokens'}")
    if large:
        root = result.get('scan_root') or str(Path(args.path).resolve())
        counts = Counter()
        for path in (f for files in result.get('files', {}).values() for f in files):
            if path.startswith(root + '/graphify-out/'):
                continue
            parts = path.removeprefix(root).lstrip('/').split('/')
            counts[parts[0] if len(parts) > 1 else '(root)'] += 1
        if set(counts) <= {'(root)'}:
            print('NO SUBFOLDERS: suggest --no-cluster and proceed')
        else:
            print('ASK which subfolder to run on:')
            for name, count in counts.most_common(5):
                print(f'  {name}: {count} files')


def cmd_ast(args):
    detected = read('.graphify_detect.json')
    listed = detected.get('files', {}).get('code', [])
    if not listed:
        write('.graphify_ast.json', {'nodes': [], 'edges': [], 'input_tokens': 0, 'output_tokens': 0})
        print('No code files - skipping AST extraction')
        return
    from graphify.extract import collect_files, extract
    code_files = []
    for f in listed:
        code_files.extend(collect_files(Path(f)) if Path(f).is_dir() else [Path(f)])
    result = extract(code_files, cache_root=Path('.'))
    write('.graphify_ast.json', result)
    print(f"AST: {len(result['nodes'])} nodes, {len(result['edges'])} edges")


def cmd_cache_check(args):
    from graphify.cache import check_semantic_cache
    all_files = [f for files in read('.graphify_detect.json')['files'].values() for f in files]
    nodes, edges, hyperedges, uncached = check_semantic_cache(all_files)
    if nodes or edges or hyperedges:
        write('.graphify_cached.json', {'nodes': nodes, 'edges': edges, 'hyperedges': hyperedges}, indent=None)
    (OUT / '.graphify_uncached.txt').write_text('\n'.join(uncached), encoding='utf-8')
    print(f'Cache: {len(all_files) - len(uncached)} files hit, {len(uncached)} files need extraction')


def cmd_merge_semantic(args):
    """Merge chunk files, save them to the cache, then combine them with the cached results."""
    new, bad, found = empty(), 0, set()
    chunks = sorted(OUT.glob('.graphify_chunk_*.json'))
    for path in chunks:
        number = re.search(r'(\d+)\.json$', path.name)
        if number:
            found.add(int(number.group(1)))
        try:
            data = json.loads(path.read_text(encoding='utf-8'))
            if not isinstance(data['nodes'], list) or not isinstance(data['edges'], list):
                raise TypeError
        except (ValueError, KeyError, TypeError):
            bad += 1
            print(f'warning: {path.name} is not a valid extraction - skipped', file=sys.stderr)
            continue
        for key in new:
            new[key] += data.get(key, type(new[key])())
    for number in sorted(set(range(1, args.expected + 1)) - found):
        bad += 1
        print(f'warning: chunk {number} missing from disk - subagent may have been read-only. '
              'Re-run with general-purpose agent.', file=sys.stderr)
    if bad * 2 > args.expected and bad:
        sys.exit('error: more than half the chunks failed or are missing. '
                 'Re-run with subagent_type="general-purpose".')
    if chunks:
        from graphify.cache import save_semantic_cache
        saved = save_semantic_cache(new['nodes'], new['edges'], new['hyperedges'])
        print(f"Merged {len(chunks)} chunks: {new['input_tokens']:,} in / {new['output_tokens']:,} out tokens; "
              f'cached {saved} files')

    cached = read('.graphify_cached.json', empty())
    nodes = {}
    for node in cached['nodes'] + new['nodes']:
        nodes.setdefault(node['id'], node)
    merged = {
        'nodes': list(nodes.values()),
        'edges': cached['edges'] + new['edges'],
        'hyperedges': cached.get('hyperedges', []) + new['hyperedges'],
        'input_tokens': new['input_tokens'],
        'output_tokens': new['output_tokens'],
    }
    write('.graphify_semantic.json', merged)
    remove('.graphify_cached.json', '.graphify_uncached.txt')
    print(f"Extraction complete - {len(merged['nodes'])} nodes, {len(merged['edges'])} edges "
          f"({len(cached['nodes'])} from cache, {len(new['nodes'])} new)")


def cmd_merge_extract(args):
    """Merge AST and semantic results; AST nodes win on duplicate ids."""
    ast = read('.graphify_ast.json')
    sem = empty() if args.code_only else read('.graphify_semantic.json')
    nodes, seen = list(ast['nodes']), {n['id'] for n in ast['nodes']}
    for node in sem['nodes']:
        if node['id'] not in seen:
            seen.add(node['id'])
            nodes.append(node)
    merged = {
        'nodes': nodes,
        'edges': ast['edges'] + sem['edges'],
        'hyperedges': sem.get('hyperedges', []),
        'input_tokens': sem.get('input_tokens', 0),
        'output_tokens': sem.get('output_tokens', 0),
    }
    write('.graphify_extract.json', merged)
    print(f"Merged: {len(nodes)} nodes, {len(merged['edges'])} edges "
          f"({len(ast['nodes'])} AST + {len(sem['nodes'])} semantic)")


def token_counts(extraction):
    return {'input': extraction.get('input_tokens', 0), 'output': extraction.get('output_tokens', 0)}


def cmd_build(args):
    extraction, detection = read('.graphify_extract.json'), read('.graphify_detect.json')
    from graphify.analyze import god_nodes, suggest_questions, surprising_connections
    from graphify.build import build_from_json
    from graphify.cluster import cluster, score_all
    from graphify.export import to_json
    from graphify.report import generate
    graph = build_from_json(extraction, directed=True) if args.directed else build_from_json(extraction)
    communities = cluster(graph)
    cohesion = score_all(graph, communities)
    gods = god_nodes(graph)
    surprises = surprising_connections(graph, communities)
    labels = {cid: f'Community {cid}' for cid in communities}  # placeholders until `label` runs
    questions = suggest_questions(graph, communities, labels)
    report = generate(graph, communities, cohesion, labels, gods, surprises, detection,
                      token_counts(extraction), '.', suggested_questions=questions)
    (OUT / 'GRAPH_REPORT.md').write_text(report, encoding='utf-8')
    to_json(graph, communities, str(OUT / 'graph.json'))
    write('.graphify_analysis.json', {
        'communities': {str(k): v for k, v in communities.items()},
        'cohesion': {str(k): v for k, v in cohesion.items()},
        'gods': gods,
        'surprises': surprises,
        'questions': questions,
        'directed': args.directed,
    })
    if graph.number_of_nodes() == 0:
        print('ERROR: Graph is empty - extraction produced no nodes.')
        print('Possible causes: all files were skipped, binary-only corpus, or extraction failed.')
        sys.exit(1)
    print(f'Graph: {graph.number_of_nodes()} nodes, {graph.number_of_edges()} edges, '
          f'{len(communities)} communities')


def cmd_label(args):
    """Regenerate the report with the names in graphify-out/.graphify_labels.json."""
    labels = {int(k): v for k, v in read('.graphify_labels.json').items()}
    extraction, detection = read('.graphify_extract.json'), read('.graphify_detect.json')
    analysis = read('.graphify_analysis.json')
    from graphify.analyze import suggest_questions
    from graphify.build import build_from_json
    from graphify.report import generate
    graph = build_from_json(extraction, directed=True) if analysis.get('directed') else build_from_json(extraction)
    communities = {int(k): v for k, v in analysis['communities'].items()}
    cohesion = {int(k): v for k, v in analysis['cohesion'].items()}
    questions = suggest_questions(graph, communities, labels)
    report = generate(graph, communities, cohesion, labels, analysis['gods'], analysis['surprises'],
                      detection, token_counts(extraction), '.', suggested_questions=questions)
    (OUT / 'GRAPH_REPORT.md').write_text(report, encoding='utf-8')
    print('Report updated with community labels')


def cmd_finish(args):
    """Save the manifest, add this run to cost.json, then delete the intermediate files."""
    detected, extraction = read('.graphify_detect.json'), read('.graphify_extract.json')
    from graphify.detect import save_manifest
    # After --update, 'all_files' is the full corpus and 'files' only the changed subset.
    save_manifest(detected.get('all_files') or detected['files'])
    tokens = token_counts(extraction)
    cost = read('cost.json', {'runs': [], 'total_input_tokens': 0, 'total_output_tokens': 0})
    cost['runs'].append({
        'date': datetime.now(timezone.utc).isoformat(),
        'input_tokens': tokens['input'],
        'output_tokens': tokens['output'],
        'files': detected.get('total_files', 0),
    })
    cost['total_input_tokens'] += tokens['input']
    cost['total_output_tokens'] += tokens['output']
    write('cost.json', cost)
    print(f"This run: {tokens['input']:,} input tokens, {tokens['output']:,} output tokens")
    print(f"All time: {cost['total_input_tokens']:,} input, {cost['total_output_tokens']:,} output "
          f"({len(cost['runs'])} runs)")
    remove('.graphify_detect.json', '.graphify_extract.json', '.graphify_ast.json', '.graphify_semantic.json',
           '.graphify_analysis.json', '.needs_update', *(p.name for p in OUT.glob('.graphify_chunk_*.json')))


# --- incremental update --------------------------------------------------

def cmd_update_detect(args):
    from graphify.detect import detect_incremental
    result = detect_incremental(Path(args.path))
    write('.graphify_incremental.json', result, indent=None)
    new_total, deleted = result.get('new_total', 0), result.get('deleted_files', [])
    if not new_total and not deleted:
        print('MODE none: no files changed since last run. Nothing to update.')
        return
    # 'files' drives AST and the cache check on what changed; 'all_files' keeps the full corpus.
    write('.graphify_detect.json', {
        'files': result.get('new_files', {}),
        'all_files': result.get('files', {}),
        'total_files': new_total,
        'total_words': result.get('total_words', 0),
        'skipped_sensitive': result.get('skipped_sensitive', []),
        'needs_graph': True,
    }, indent=None)
    if deleted:
        print(f'{len(deleted)} deleted file(s) to prune.')
    if not new_total:
        print('MODE deletions-only')
        return
    print(f'{new_total} new/changed file(s) to re-extract.')
    changed = [f for files in result.get('new_files', {}).values() for f in files]
    code_only = all(Path(f).suffix.lower() in CODE_EXTS for f in changed)
    print('MODE code-only' if code_only else 'MODE semantic')


def cmd_update_merge(args):
    """Back up graph.json, then merge the new extraction into it."""
    incremental = read('.graphify_incremental.json')
    if not incremental.get('new_total', 0):
        # Deletions only: just prune. An interrupted run may have left an old extraction behind.
        write('.graphify_extract.json', empty())
    extraction = read('.graphify_extract.json')
    if not (OUT / 'graph.json').exists():
        sys.exit('error: graphify-out/graph.json is missing - run a full build first')
    from graphify.build import build_merge
    from graphify.detect import save_manifest
    shutil.copyfile(OUT / 'graph.json', OUT / '.graphify_old.json')
    # Prune changed files as well as deleted ones: otherwise the dedup pass reconciles old and new
    # versions of a file's nodes and can collapse same-named symbols across files (#1178).
    changed = [f for files in incremental.get('new_files', {}).values() for f in files]
    prune = list(dict.fromkeys(list(incremental.get('deleted_files', [])) + changed)) or None
    # build_merge reads graph.json without a NetworkX round-trip, so edge direction survives (#801).
    graph = build_merge([extraction], graph_path=str(OUT / 'graph.json'), prune_sources=prune)
    hidden = ('_src', '_tgt', 'source', 'target')
    merged = {
        'nodes': [{'id': n, **d} for n, d in graph.nodes(data=True)],
        # Explicit source/target last so they win over stale attributes.
        'edges': [{**{k: v for k, v in d.items() if k not in hidden},
                   'source': d.get('_src', a), 'target': d.get('_tgt', b)}
                  for a, b, d in graph.edges(data=True)],
        # Hyperedges of both graphs; the new extraction alone would drop earlier ones (#801).
        'hyperedges': list(graph.graph.get('hyperedges', [])),
        'input_tokens': extraction.get('input_tokens', 0),
        'output_tokens': extraction.get('output_tokens', 0),
    }
    write('.graphify_extract.json', merged, indent=None)
    print(f"Merged: {len(merged['nodes'])} nodes, {len(merged['edges'])} edges")
    # The next --update must diff against today's files, or it reports ghost nodes.
    save_manifest(incremental['files'])


def cmd_update_diff(args):
    """Print what changed against the backup of the old graph, then delete the backup."""
    extraction = read('.graphify_extract.json')
    if not (OUT / '.graphify_old.json').exists():
        return
    from graphify.analyze import graph_diff
    from graphify.build import build_from_json
    from networkx.readwrite import json_graph
    old = json_graph.node_link_graph(read('.graphify_old.json'), edges='links')
    diff = graph_diff(old, build_from_json(extraction))
    print(diff['summary'])
    if diff['new_nodes']:
        print('New nodes:', ', '.join(n['label'] for n in diff['new_nodes'][:5]))
    if diff['new_edges']:
        print('New edges:', len(diff['new_edges']))
    remove('.graphify_old.json')


# --- ingestion -----------------------------------------------------------

def cmd_transcribe(args):
    files = read('.graphify_detect.json').get('files', {}).get('video', [])
    os.environ['GRAPHIFY_WHISPER_MODEL'] = args.model  # read by graphify.transcribe
    from graphify.transcribe import transcribe_all
    write('.graphify_transcripts.json', transcribe_all(files, initial_prompt=args.prompt), indent=None)
    print(f"Transcribed {len(read('.graphify_transcripts.json'))} video file(s) -> treating as docs")


def cmd_add(args):
    from graphify.ingest import ingest
    try:
        print(f'Saved to {ingest(args.url, Path("./raw"), author=args.author, contributor=args.contributor)}')
    except (ValueError, RuntimeError) as error:
        sys.exit(f'error: {error}')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest='command', required=True)

    def command(name, function, text):
        sub = commands.add_parser(name, help=text)
        sub.set_defaults(run=function)
        return sub

    command('detect', cmd_detect, 'scan the corpus and print a summary').add_argument('path')
    command('ast', cmd_ast, 'extract structure from code files')
    command('cache-check', cmd_cache_check, 'list files without cached semantic results')
    command('merge-semantic', cmd_merge_semantic, 'merge and cache chunk results').add_argument(
        '--expected', type=int, required=True, help='number of chunks dispatched (0 if everything was cached)')
    command('merge-extract', cmd_merge_extract, 'merge AST and semantic results').add_argument(
        '--code-only', action='store_true', help='semantic extraction was skipped')
    command('build', cmd_build, 'build, cluster and analyse the graph').add_argument(
        '--directed', action='store_true')
    command('label', cmd_label, 'rewrite the report with community names')
    command('finish', cmd_finish, 'save manifest and cost, then clean up')
    command('update-detect', cmd_update_detect, 'find changed files').add_argument('path')
    command('update-merge', cmd_update_merge, 'merge changes into the existing graph')
    command('update-diff', cmd_update_diff, 'print the graph diff')
    sub = command('transcribe', cmd_transcribe, 'transcribe the detected video and audio files')
    sub.add_argument('--model', default='base')
    sub.add_argument('--prompt', default='Use proper punctuation and paragraph breaks.')
    sub = command('add', cmd_add, 'fetch a URL into ./raw')
    sub.add_argument('url')
    sub.add_argument('--author')
    sub.add_argument('--contributor')

    args = parser.parse_args()
    args.run(args)


if __name__ == '__main__':
    main()
