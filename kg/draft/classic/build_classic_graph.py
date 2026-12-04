#!/usr/bin/env python3
"""Build classic_graph.json from the classic journey pages (journeys/cl-*.md). Separate from ../graph.json.

Nothing is invented: every node comes from a journey page; every evidence quote is a «...» quote on that page and is kept
only if it is found, after normalisation (case, punctuation, markup removed), in a source file the page links to.
Quotes that cannot be verified are dropped and counted in `coverage_note`.
"""
import glob, importlib.util, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))      # knowledge_graph/flexplus-kg
DOC = os.path.join(ROOT, 'documentation')
spec = importlib.util.spec_from_file_location('gen', os.path.join(HERE, 'journey-diagrams', 'gen.py'))
gen = importlib.util.module_from_spec(spec); spec.loader.exec_module(gen)

_cache = {}


def norm(t):
    t = re.sub(r'<[^>]+>', ' ', t)
    t = t.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    return re.sub(r'[^a-z0-9]+', '', t.lower())


def source_text(rel):
    if rel not in _cache:
        path = os.path.join(DOC, rel)
        _cache[rel] = norm(open(path, encoding='utf8', errors='ignore').read()) if os.path.exists(path) else None
    return _cache[rel]


def links(md):
    """{stem: [doc-relative source path, ...]} for every link to an extracted output on the page."""
    out = {}
    for m in re.finditer(r'\[([^\]]*)\]\(((?:\.\./)+extracted/(src/[^)#]+?)\.json)\)', md):
        out.setdefault(os.path.basename(m.group(3)).split('.')[0], set()).add(m.group(3))
    return out


def evidence(text, cands, stats):
    ev = []
    for q in re.findall(r'«([^»]+)»', text):
        q = q.strip()
        if len(q.split()) > 25:
            q = ' '.join(q.split()[:25])
        nq = norm(q)
        if len(nq) < 8:
            continue
        hit = next((f for f in sorted(cands) if source_text(f) and nq in source_text(f)), None)
        if hit:
            ev.append({'file': hit, 'locator': 'quoted on the journey page', 'quote': q}); stats['ok'] += 1
        else:
            stats['dropped'] += 1
    return ev


def txt(t, n=260):
    t = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', t)
    t = re.sub(r'«[^»]*»', '', t)
    t = re.sub(r'[`*]{1,2}', '', t)
    t = re.sub(r'\s+', ' ', t).strip(' .;:-—')
    return t[:n].rsplit(' ', 1)[0] + '...' if len(t) > n else t


nodes, edges, stats = [], [], {'ok': 0, 'dropped': 0}
ext_refs = set()


seen = {}


def add_node(n, src_text='', stems=None):
    base = n['id']
    seen[base] = seen.get(base, 0) + 1
    if seen[base] > 1:
        n['id'] = f"{base}-{seen[base]}"
    srcs = sorted({m.group(1) for m in re.finditer(r'\((?:\.\./)+extracted/(src/[^)#]+?)\.json\)', src_text)})
    for stem, files in (stems or {}).items():  # bare source names written in the text, e.g. '— schedule', 'events_droms:'
        if stem != '_index' and re.search(r'(?<![\w-])' + re.escape(stem) + r'(?![\w-])', src_text):
            srcs = sorted(set(srcs) | set(files))
    if srcs:
        n['sources'] = srcs
    elif re.search(r'not documented|not stated|none stated|not named|no .* named', src_text, re.I):
        n['evidence_note'] = 'The page records this as not documented in the sources.'
    else:
        n['evidence_note'] = 'No source file or quote is given on the journey page for this item.'
    nodes.append(n); return n['id']


for path in sorted(glob.glob(os.path.join(HERE, 'journeys', 'cl-*.md'))):
    md = open(path, encoding='utf8').read()
    first = md.split('\n')[0]
    m = re.match(r'# (CL-[\w-]+):\s*(.*)', first)
    jid, title = m.group(1), m.group(2).strip()
    sec = gen.sections(md)
    head = {r[0]: r[1] for r in gen.table_rows(md.split('## ')[0]) if len(r) >= 2}
    lk = links(md)
    cands = set().union(*lk.values()) if lk else set()
    jnode = {'id': jid, 'type': 'Journey', 'name': title, 'status': 'proposed', 'variants': {'ui': 'classic'},
             'confidence_note': txt(head.get('Confidence', ''), 300), 'variant_note': txt(head.get('Variant', ''), 300),
             'page': 'journeys/' + os.path.basename(path)}
    # FlexPlus counterpart(s) (external references; not nodes of this graph)
    cp = head.get('FlexPlus counterpart', '')
    for fid in re.findall(r'\[((?:S|SET|EVT|MM|ADM)-\d+[a-z]?)\]', cp):
        ext_refs.add(fid)
        edges.append({'from': jid, 'to': 'flexplus:' + fid, 'type': 'VARIANT_OF', 'basis': 'stated', 'confidence': 'medium', 'status': 'proposed',
                      'note': 'Classic variant of this FlexPlus journey (the FlexPlus journey lives in ../graph.json; not duplicated here).'})
    # preconditions and constraints
    for key, kind, etype in (('precondition', 'precondition', 'REQUIRES'), ('constraint', 'constraint', 'APPLIES_TO')):
        text = next((v for k, v in sec.items() if k.lower().startswith(key)), '')
        for i, b in enumerate(gen.bullets(text)):
            nid = f'{jid}-{kind[:3]}-{i + 1}'
            add_node({'id': nid, 'type': 'Prerequisite', 'kind': kind, 'name': txt(b), 'status': 'proposed', 'variants': {'ui': 'classic'},
                      'evidence': evidence(b, cands, stats)}, b, lk)
            edges.append({'from': jid, 'to': nid, 'type': etype, 'basis': 'stated' if re.search(r'stated', b, re.I) else 'implied',
                          'confidence': 'high' if re.search(r'stated, high', b, re.I) else 'medium', 'status': 'proposed'})
            for ref in re.findall(r'\[(CL-[\w-]+)\]', b):
                edges.append({'from': jid, 'to': ref, 'type': 'RELATED_TO', 'basis': 'stated', 'confidence': 'medium', 'status': 'proposed', 'note': 'Referenced in a precondition.'})
    # steps
    gi = 0
    for k, v in sec.items():
        kl = k.lower()
        if kl.startswith(('precondition', 'outcome', 'constraint', 'classic vs', 'conflict', 'open question', 'purpose', 'api', 'per-device', 'ordering rule')):
            continue
        trs = gen.table_rows(v)
        hdr = trs[0] if trs else []
        rows = []
        for r in trs:
            if len(r) >= 2 and (re.match(r'^[A-Z]?\d+[a-z]?$', r[0]) or (hdr and hdr[0].lower() == 'task' and r is not hdr)):
                rows.append(r)
        if not rows:
            continue
        gi += 1
        independent = bool(re.search(r'independent|no overall order|no order', k, re.I))
        prev = None
        for r in rows:
            nid = f'{jid}-g{gi}-{re.sub(r"[^A-Za-z0-9]+", "", r[0])}'
            cells = ' '.join(r[2:]) if len(r) > 2 else ''
            node = {'id': nid, 'type': 'Task', 'name': txt(r[1] if re.match(r'^[A-Z]?\d', r[0]) else f'{r[0]}: {r[1]}'), 'status': 'proposed',
                    'variants': {'ui': 'classic'}, 'group': txt(k, 80), 'step': r[0], 'evidence': evidence(' '.join(r[1:]), cands, stats)}
            ui_path = r[2] if len(r) > 2 and r[2].lower() not in ('same', 'n/a', '') else ''
            if ui_path and not ui_path.startswith('['):
                node['ui_path'] = txt(ui_path, 160)
            nid = add_node(node, ' '.join(r), lk)
            edges.append({'from': nid, 'to': jid, 'type': 'PART_OF', 'basis': 'stated', 'confidence': 'high', 'status': 'proposed'})
            if prev and not independent:
                edges.append({'from': nid, 'to': prev, 'type': 'REQUIRES', 'basis': 'stated' if 'stated' in kl else 'implied',
                              'confidence': 'medium', 'status': 'proposed', 'note': 'Order of the steps on the journey page.'})
            prev = nid
    # outcomes
    text = next((v for k, v in sec.items() if k.lower().startswith('outcome')), '')
    for i, b in enumerate(gen.bullets(text)):
        nid = f'{jid}-chk-{i + 1}'
        add_node({'id': nid, 'type': 'Check', 'name': txt(b), 'status': 'proposed', 'variants': {'ui': 'classic'}, 'evidence': evidence(b, cands, stats)}, b, lk)
        edges.append({'from': jid, 'to': nid, 'type': 'VERIFIED_BY', 'basis': 'stated', 'confidence': 'medium', 'status': 'proposed'})
    # differences, conflicts, open questions go on the journey node (text, as on the page)
    diff = next((v for k, v in sec.items() if k.lower().startswith('classic vs')), '')
    drows = [r for r in gen.table_rows(diff)[1:] if len(r) >= 3]
    if drows:
        jnode['flexplus_differences'] = [{'aspect': txt(r[0], 60), 'classic': txt(r[1], 220), 'flexplus': txt(r[2], 220)} for r in drows]
    cf = next((v for k, v in sec.items() if k.lower().startswith('conflict')), '')
    if gen.bullets(cf):
        jnode['conflicts'] = [txt(b, 300) for b in gen.bullets(cf)]
    oq = next((v for k, v in sec.items() if k.lower().startswith('open question')), '')
    oqs = [txt(b, 300) for b in gen.bullets(oq)] or ([txt(' '.join(l for l in oq.split('\n') if l.strip()), 400)] if oq.strip() else [])
    if oqs:
        jnode['open_questions'] = oqs
        jnode['gap_ids'] = sorted(set(re.findall(r'CLQ-\d+', oq)))
    nodes.append(jnode)

def _has_proof(n):
    return bool(n.get('evidence') or n.get('sources'))


_non_j = [n for n in nodes if n['type'] != 'Journey']
stats['with_evidence'] = sum(1 for n in _non_j if n.get('evidence'))
stats['sources_only'] = sum(1 for n in _non_j if not n.get('evidence') and n.get('sources'))
stats['no_source'] = sum(1 for n in _non_j if not _has_proof(n))
nodes.sort(key=lambda n: n['type'] != 'Journey')  # journeys first (stable)
ids = {n['id'] for n in nodes}
bad = [e for e in edges if e['from'] not in ids or (e['to'] not in ids and not e['to'].startswith('flexplus:'))]
assert not bad, bad[:3]
graph = {
    'version': 1,
    'scope': 'Classic Flex UI journeys only (20 CL- journeys); separate from graph.json. Edges to `flexplus:<ID>` point at FlexPlus journeys in ../graph.json.',
    'coverage_note': f'{len([n for n in nodes if n["type"] == "Journey"])} classic journeys, {len(nodes)} nodes, {len(edges)} edges, all proposed. Evidence quotes kept after verification against the linked source: {stats["ok"]}; quotes on the pages that could not be verified and were dropped: {stats["dropped"]}. Of {len(_non_j)} non-journey nodes: {stats["with_evidence"]} carry verified quotes, {stats["sources_only"]} name their source file only, {stats["no_source"]} have no source on the page (marked with evidence_note). Differences, conflicts and open questions are carried as text on each journey node.',
    'external_flexplus_refs': sorted(ext_refs),
    'nodes': nodes, 'edges': edges}
json.dump(graph, open(os.path.join(HERE, 'classic_graph.json'), 'w'), indent=2, ensure_ascii=False)
print(graph['coverage_note'])
