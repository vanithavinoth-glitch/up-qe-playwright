#!/usr/bin/env python3
"""Generate classic-journey diagram sources (src/*.body) from ../journeys/*.md.

Each body: first line = title; then Mermaid flowchart nodes. Content is taken only from the journey page (steps table,
preconditions, outcomes, constraints, classic-vs-FlexPlus differences, open questions); nothing is added.
"""
import glob, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
J = os.path.join(HERE, '..', 'journeys')


def clean(t, n=120):
    t = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', t)          # links -> text
    t = re.sub(r'«[^»]*»', '', t)                            # drop inline quotes (kept in the page)
    t = re.sub(r'\bQuotes?:\s*[—-]?\s*(?=[.;]|$)?', '', t)
    t = re.sub(r'\s+[—-]\s+(?=[A-Za-z/-]+(\s|$|\.))', ' ', t) if 'Quote' in t else t
    t = t.replace(' > ', ' › ')
    t = re.sub(r'[`*_]{1,2}', '', t)
    t = t.replace('"', "'").replace('<', '(').replace('>', ')').replace('|', '/').replace('&', 'and')
    t = re.sub(r'[\[\]{}#;]', ' ', t)
    t = re.sub(r'\s+', ' ', t).strip(' .;:-—')
    if len(t) > n:
        t = t[:n].rsplit(' ', 1)[0] + '...'
    return t


def sections(md):
    out, cur, buf = {}, None, []
    for line in md.split('\n'):
        m = re.match(r'^## (.*)', line)
        if m:
            if cur is not None: out[cur] = '\n'.join(buf)
            cur, buf = m.group(1).strip(), []
        elif cur is not None:
            buf.append(line)
    if cur is not None: out[cur] = '\n'.join(buf)
    return out


def table_rows(text):
    rows = [l for l in text.split('\n') if l.startswith('|')]
    rows = [[c.strip() for c in r.strip('|').split('|')] for r in rows]
    return [r for r in rows if not re.match(r'^[-: ]+$', r[0] or '-')]


def bullets(text):
    return [re.sub(r'^[-*]\s+|^\d+\.\s+', '', l.strip()) for l in text.split('\n') if re.match(r'^\s*([-*]|\d+\.)\s+', l)]


def build(path):
    md = open(path, encoding='utf8').read()
    jid = re.match(r'# (CL-[\w-]+):\s*(.*)', md.split('\n')[0])
    cid, title = jid.group(1), clean(jid.group(2), 90)
    sec = sections(md)
    head = {r[0]: r[1] for r in table_rows(md.split('## ')[0]) if len(r) >= 2}
    cp = clean(head.get('FlexPlus counterpart', 'none'), 150)
    conf = clean(head.get('Confidence', ''), 110)
    var = clean(head.get('Variant', 'Classic Flex UI'), 110)
    L = [f'{cid} · {title}', 'start(["Start"]):::start',
         f'note0["Classic UI variant<br/>{var}<br/>FlexPlus counterpart: {cp}<br/>Confidence: {conf}"]:::note', 'start --> note0']
    last = 'note0'
    # preconditions
    pre = next((v for k, v in sec.items() if k.lower().startswith('precondition')), '')
    pb = [clean(b, 110) for b in bullets(pre)][:4]
    if pb:
        L.append('pre["Preconditions<br/>' + '<br/>'.join(pb) + '"]:::pre'); L.append(f'{last} --> pre'); last = 'pre'
    # step sections
    groups = []
    for k, v in sec.items():
        kl = k.lower()
        if kl.startswith(('precondition', 'outcome', 'constraint', 'classic vs', 'conflict', 'open question', 'purpose', 'api', 'per-device', 'ordering rule')):
            continue
        trs = table_rows(v)
        hdr = trs[0] if trs else []
        rows = []
        for r in trs[1:] if trs and not re.match(r'^\d', trs[0][0]) else trs:
            if len(r) < 2: continue
            if re.match(r'^[A-Z]?\d+[a-z]?$', r[0]) or (hdr and hdr[0].lower() in ('task',)):
                rows.append(r if re.match(r'^[A-Z]?\d+[a-z]?$', r[0]) else [str(len(rows) + 1), f'{r[0]}: {r[1]}'] + r[2:3])
        if not rows and 'step' in kl:
            rows = [[m.group(1), m.group(2)] for l in v.split('\n') for m in [re.match(r'^\s*(\d+)\.\s+(.*)', l)] if m]
        if rows:
            groups.append((k, rows))
        elif re.match(r'^[A-H]\. ', k):  # lettered prose sections: one node each
            first = clean(re.sub(r'^\s*', '', ' '.join(l for l in v.split('\n') if l.strip())), 150)
            groups.append((k, [['1', f'{clean(k, 50)}: {first}']]))
    ends = []
    if len(groups) > 1:
        L.append('d1{"Which path?"}:::dec'); L.append(f'{last} --> d1')
    for gi, (k, rows) in enumerate(groups):
        label = re.sub(r'[()\'"|]', '', clean(re.sub(r'(?i)ordered steps\s*[—-]?\s*', '', k), 40)) or f'Path {gi + 1}'
        prev = 'd1' if len(groups) > 1 else last
        for ri, r in enumerate(rows[:12]):
            nid = f'g{gi}s{ri}'
            step = clean(r[1] if len(r) > 1 else r[0], 110)
            path_txt = clean(r[2], 70) if len(r) > 2 and r[2] and r[2].lower() not in ('same', 'n/a') else ''
            txt = f'{r[0]}. {step}' + (f'<br/>{path_txt}' if path_txt else '')
            L.append(f'{nid}["{txt}"]:::ui')
            edge = f'|{label}|' if (ri == 0 and len(groups) > 1) else ''
            L.append(f'{prev} -->{edge} {nid}')
            prev = nid
        if len(rows) > 12: L.append(f'g{gi}more["... {len(rows) - 12} more steps on the journey page"]:::note'); L.append(f'{prev} --> g{gi}more'); prev = f'g{gi}more'
        ends.append(prev)
    if not groups:
        L.append('nosteps["No ordered procedure on the page<br/>see the journey page for the described behaviour"]:::gap'); L.append(f'{last} --> nosteps'); ends = ['nosteps']
    # outcome
    out = next((v for k, v in sec.items() if k.lower().startswith('outcome')), '')
    ob = [clean(b, 110) for b in bullets(out)][:3] or ([clean(' '.join(l for l in out.split('\n') if l.strip() and not l.startswith('|')), 200)] if out.strip() else [])
    L.append('done["' + ('Outcomes<br/>' + '<br/>'.join(ob) if ob else 'Outcome: see the journey page') + '"]:::done')
    for e in ends: L.append(f'{e} --> done')
    # constraints
    con = next((v for k, v in sec.items() if k.lower().startswith('constraint')), '')
    cb = [clean(b, 100) for b in bullets(con)][:3]
    if cb:
        L.append('con["Constraints<br/>' + '<br/>'.join(cb) + '"]:::note'); L.append('con -.- done')
    # differences
    diff = next((v for k, v in sec.items() if k.lower().startswith('classic vs')), '')
    drows = [r for r in table_rows(diff)[1:] if len(r) >= 3][:4]
    if drows:
        L.append('diff["Classic vs FlexPlus (both kept)<br/>' + '<br/>'.join(f'{clean(r[0], 30)}: {clean(r[1], 45)} / {clean(r[2], 45)}' for r in drows) + '"]:::ref'); L.append('diff -.- done')
    # conflicts
    cf = next((v for k, v in sec.items() if k.lower().startswith('conflict')), '')
    fb = [clean(b, 110) for b in bullets(cf)][:3]
    if fb:
        L.append('cf["Conflicts recorded, not resolved<br/>' + '<br/>'.join(fb) + '"]:::gap'); L.append('cf -.- done')
    # open questions
    oq = next((v for k, v in sec.items() if k.lower().startswith('open question')), '')
    qb = [clean(b, 130) for b in bullets(oq)][:4] or ([clean(' '.join(l for l in oq.split('\n') if l.strip()), 300)] if oq.strip() else [])
    for i, q in enumerate(qb):
        L.append(f'q{i + 1}["Open question {i + 1}: {q}"]:::q'); L.append(f'q{i + 1} -.-> done')
    return cid.lower(), '\n'.join(L) + '\n'


if __name__ == '__main__':
    for p in sorted(glob.glob(os.path.join(J, 'cl-*.md'))):
        name, body = build(p)
        open(os.path.join(HERE, 'src', name + '.body'), 'w', encoding='utf8').write(body)
        print(name, body.count('\n'))
