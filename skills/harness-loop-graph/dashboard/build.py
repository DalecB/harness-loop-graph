#!/usr/bin/env python3
"""Harness dashboard builder: reads allowlisted .agent/ records, emits JSON (schema 1) and one HTML file.

python3 build.py --root <dir> [--root ...] [--workspace <dir>] [--out <html>] [--json <path>]
Stdlib only. Never fails on messy input: unparsed bits become null + a warnings entry.
"""
import argparse
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
SKIP_DIRS = {'node_modules', '.git'}
# §5 allowlist, relative to .agent/
ALLOW = re.compile(r'^(?:(?:SESSIONS|DECISIONS|APPROVALS|LESSONS|PROGRESS|BASELINE)\.md'
                   r'|tasks/[^/]+/[^/]+\.md|traces/[^/]+\.jsonl)$')
DENY_NAME = re.compile(r'^\.env|\.key$|^production\.json$')
REDACT = [
    (re.compile(r'-----BEGIN [A-Z ]*KEY-----[\s\S]*?(?:-----END [A-Z ]*KEY-----|\Z)'), '‹가림›'),
    (re.compile(r'\bsk-[A-Za-z0-9_-]{8,}'), '‹가림›'),
    (re.compile(r'\bAKIA[0-9A-Z]{12,}'), '‹가림›'),
    (re.compile(r'((?:api[_-]?key|secret|token|password)\s*[:=]\s*)\S+', re.I), r'\1‹가림›'),
]
DATE = re.compile(r'\d{4}-\d{2}-\d{2}')
TIER = re.compile(r'\bT[123]\b')
CTX = re.compile(r'ctx_[0-9a-f]+')


def redact(text):
    for pat, rep in REDACT:
        text = pat.sub(rep, text)
    return text


def href(path):
    return 'file://' + quote(os.path.abspath(path))


class Ctx:
    def __init__(self):
        self.warnings = []

    def warn(self, file, line, msg):
        self.warnings.append({'file': file, 'line': line, 'msg': msg})


def safe_path(agent_dir, rel):
    """Absolute path if rel is allowlisted, has no symlink on the way and stays inside agent_dir; else None."""
    if not ALLOW.match(rel) or any(DENY_NAME.search(p) for p in rel.split('/')):
        return None
    cur = agent_dir
    for part in rel.split('/'):
        cur = os.path.join(cur, part)
        if os.path.islink(cur):
            return None
    real_base = os.path.realpath(agent_dir)
    if not os.path.realpath(cur).startswith(real_base + os.sep) or not os.path.isfile(cur):
        return None
    return cur


def read_md(ctx, agent_dir, rel):
    path = safe_path(agent_dir, rel)
    if path is None:
        return None
    try:
        with open(path, encoding='utf-8', errors='replace') as f:
            return redact(f.read())
    except OSError as e:
        ctx.warn(os.path.join(agent_dir, rel), None, f'읽기 실패: {e.strerror}')
        return None


def list_dir(path):
    """Sorted real (non-symlink) entries; [] on any error."""
    try:
        return sorted(e for e in os.listdir(path) if not os.path.islink(os.path.join(path, e)))
    except OSError:
        return []


def blocks(text, head=re.compile(r'## ')):
    """[(line_no, header_text, body_lines)] for each '## ' block (runs.md also accepts '### ')."""
    out = []
    for i, line in enumerate(text.splitlines(), 1):
        hm = head.match(line)
        if hm:
            out.append([i, line[hm.end():].strip(), []])
        elif out:
            out[-1][2].append(line)
    return out


def norm(title):
    t = re.sub(r'\([^)]*\)', '', title or '')
    return re.sub(r'[\W_]+', '', t)[:20]


def split_header(rest, features):
    """Header fragments after the id -> (title, date, tier, feature)."""
    frags = [f.strip() for f in rest.split(' · ') if f.strip()]
    date = next((m.group() for f in frags for m in [DATE.search(f)] if m), None)
    tier = next((m.group() for m in [TIER.search(rest)] if m), None)
    feature = next((f for f in frags if f in features), None)
    keep = [f for f in frags if not DATE.fullmatch(f) and not TIER.fullmatch(f) and f != feature]
    return ' · '.join(keep) or (feature or ''), date, tier, feature


def parse_table(text):
    """First markdown table -> (headers, rows as lists)."""
    lines = [l for l in text.splitlines()]
    start = next((i for i, l in enumerate(lines) if l.lstrip().startswith('|')), None)
    if start is None:
        return None, []
    rows = []
    for l in lines[start:]:
        if not l.lstrip().startswith('|'):
            break
        cells = [c.strip() for c in l.strip().strip('|').split('|')]
        if all(re.fullmatch(r':?-{2,}:?', c) for c in cells if c):
            continue
        rows.append(cells)
    return (rows[0], rows[1:]) if rows else (None, [])


# ---------- SESSIONS ----------
STAGE_COL = {'구현': 'impl', 'impl': 'impl', '리뷰': 'review', 'review': 'review', 'dev': 'dev',
             'master': 'master', '완료': 'done', 'done': 'done'}
# shortcut: stage guessed from free text by first keyword hit; drop once the §6 '단계' column is used
# master is never guessed: "master merge" in notes usually means master was pulled INTO the feature branch.
# Only an explicit 단계 column can say master.
STAGE_KW = [(re.compile(r'dev 반영(?! 진행)|\bdev [0-9a-f]{7,}\b|Deploy Dev \d* ?succe'), 'dev'),
            (re.compile(r'구현 완료'), 'review'), (re.compile(r'시작'), 'impl')]


def col_index(headers, *names):
    for i, h in enumerate(headers):
        if any(n in h for n in names):
            return i
    return None


HEX = re.compile(r'\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b')


def commit_times(root, text):
    """메모에 나온 커밋 해시 → 커밋 시각(ISO). 이 저장소에 없는 해시(다른 레포·서브모듈)는 뺀다."""
    import subprocess
    tokens = list(dict.fromkeys(HEX.findall(text or '')))
    if not tokens:
        return {}
    try:
        out = subprocess.run(['git', '-C', root, 'log', '--no-walk=unsorted', '--ignore-missing', '--format=%H %cI', *tokens],
                             capture_output=True, text=True, timeout=20).stdout
    except (OSError, subprocess.SubprocessError):
        return {}
    full = [line.split(' ', 1) for line in out.splitlines() if ' ' in line]
    return {t: iso for t in tokens for h, iso in full if h.startswith(t)}


def parse_sessions(ctx, repo, text, path):
    headers, rows = parse_table(text)
    if not headers:
        ctx.warn(path, None, '표를 못 찾음')
        return []
    idx = {k: col_index(headers, *n) for k, n in {
        'feature': ('기능', 'feature'), 'branch': ('브랜치', 'branch'), 'dispatch': ('dispatch',),
        'workspace': ('workspace',), 'stage': ('단계', 'stage'), 'open': ('남은 확인', 'open check'),
        'status': ('상태', 'status')}.items()}
    out = []
    for r in rows:
        get = lambda k: r[idx[k]] if idx[k] is not None and idx[k] < len(r) else None
        feature, status = get('feature'), get('status') or ''
        if not feature:
            ctx.warn(path, None, f'기능 칸 없음: {"|".join(r)[:60]}')
            continue
        ids = CTX.findall(get('dispatch') or '')
        stage, src = None, None
        col = (get('stage') or '').strip()
        if col:
            stage = next((v for k, v in STAGE_COL.items() if k in col), None)
            src = 'column' if stage else None
        if stage is None:
            stage = next((v for p, v in STAGE_KW if p.search(status)), None)
            src = 'keyword' if stage else None
        open_col = get('open')
        m = re.search(r'\d+', open_col or '')
        dates = DATE.findall(' '.join(r))
        out.append({'repo': repo, 'feature': feature, 'branch': (get('branch') or '').split(' ')[0] or None,
                    'dispatch': ids[0] if ids else None, 'dispatch_prev': ids[1:],
                    'workspace': get('workspace'), 'status_raw': status, 'stage': stage, 'stage_source': src,
                    'note_times': commit_times(os.path.dirname(os.path.dirname(path)), status),
                    'open_mentions': int(m.group()) if open_col is not None and m else status.count('확인 남음'),
                    'last_date': max(dates) if dates else None})
    return out


# ---------- DECISIONS / APPROVALS ----------
FIELD = re.compile(r'^\s*(?:-\s*)?([^:\s][^:]{0,19}?)\s*:\s*(.+)$')
DECIDER_WORDS = [('사용자', 'user'), ('user', 'user'), ('agent', 'agent'), ('reviewer', 'reviewer')]


TASK_REF = re.compile(r'(T-\d+)(?:/N\d+)?')


def deciders_in(text):
    return [v for k, v in DECIDER_WORDS if k in text]


def parse_decisions(ctx, repo, text, path, features):
    out = []
    bl = blocks(text)
    if not bl:
        ctx.warn(path, None, '결정 머리줄(## D-####) 없음')
    for line, header, body in bl:
        m = re.match(r'(D-\d+)\s*(?:·\s*)?(.*)$', header)
        if not m:
            ctx.warn(path, line, f'결정 머리줄 형식 아님: {header[:40]}')
            continue
        title, date, tier, feature = split_header(m.group(2), features)
        title = re.sub(r'\s*\([^)]*\)', '', title).strip() or title
        fields = {}
        for b in body:
            fm = FIELD.match(b)
            if fm:
                k = fm.group(1).strip()
                fields[k] = (fields[k] + '\n' if k in fields else '') + fm.group(2).strip()
        task = TASK_REF.fullmatch(title)
        if task:
            title = (fields.get('Decision') or title).split('\n')[0]
        explicit = fields.get('결정자') or fields.get('Decided by')
        who = deciders_in(explicit) if explicit else deciders_in(header + '\n' + '\n'.join(body))
        if date is None:
            ctx.warn(path, line, f'{m.group(1)} 날짜 없음')
        out.append({'key': f'{date or ""}|{norm(title)}', 'date': date, 'title': title, 'tier': tier,
                    'scope': feature, 'task': task and task.group(1), 'deciders': list(dict.fromkeys(who)),
                    'refs': [{'repo': repo, 'id': m.group(1)}], 'fields': fields,
                    'raw': '\n'.join(['## ' + header] + body).strip()})
    return out


STATUS_KW = [('승인됨', 'approved'), ('approved', 'approved'), ('종료', 'closed'), ('하지 않음', 'closed'),
             ('closed', 'closed'), ('거절', 'rejected'), ('rejected', 'rejected'), ('blocked', 'blocked'),
             ('막힘', 'blocked'), ('대기', 'pending'), ('pending', 'pending')]


def status_of(text):
    return next((v for k, v in STATUS_KW if k in text), None)


def parse_approvals(ctx, repo, text, path, features):
    out = []
    for line, header, body in blocks(text):
        m = re.match(r'((?:A|APR)-\d+)\s*(?:·\s*)?(.*)$', header)
        if not m:
            ctx.warn(path, line, f'승인 머리줄 형식 아님: {header[:40]}')
            continue
        body = [b for b in body if b.strip() != '(없음)']
        title, date, tier, feature = split_header(re.sub(r'\s*·?\s*\bstatus\s*:.*$', '', m.group(2)), features)
        task = TASK_REF.fullmatch(title)
        if task:  # English header "A-0003 · T-003 · status: x" -> title from Request:
            title = next((rm.group(1).strip() for b in body for rm in [re.match(r'^\s*Request\s*:\s*(.+)', b)] if rm), title)
        # Korean: a '상태:' body line. English: 'status: x' in the header (formats.md)
        field = next((sm.group(1) for b in [header] + body
                      for sm in [re.search(r'(?:^\s*(?:-\s*)?상태|\bstatus)\s*:\s*(.*)$', b)] if sm), None)
        if field is not None:
            status, src = status_of(field) or 'unknown', 'field'
            if status == 'unknown':
                ctx.warn(path, line, f'{m.group(1)} 상태를 못 읽음 → unknown')
        else:
            status = status_of(header) or status_of('\n'.join(body))
            src = 'keyword' if status else 'default'
            if not status:
                status = 'pending'
                ctx.warn(path, line, f'{m.group(1)} 상태 표시 없음 → pending')
        rec = next((rm.group(1).strip() for b in [header] + body
                    for rm in [re.search(r'(?:추천|Recommend)\s*:\s*(.+)', b)] if rm), None)
        out.append({'key': f'{m.group(1)}|{norm(title)}', 'id': m.group(1), 'title': title, 'status': status,
                    'status_source': src, 'tier': tier, 'date': date, 'feature': feature, 'task': task and task.group(1),
                    'refs': [{'repo': repo}], 'recommend': rec,
                    'raw': '\n'.join(['## ' + header] + body).strip()})
    return out


def merge(items):
    """Same key across repos -> one item; refs concatenated, deciders unioned, first non-null wins."""
    byk = {}
    for it in items:
        cur = byk.get(it['key'])
        if cur is None:
            byk[it['key']] = it
            continue
        cur['refs'] += it['refs']
        if 'deciders' in cur:
            cur['deciders'] = list(dict.fromkeys(cur['deciders'] + it['deciders']))
        for k, v in it.items():
            if cur.get(k) is None and v is not None:
                cur[k] = v
    return list(byk.values())


# ---------- tasks ----------
CONTRACT_KEYS = r'goal|inputs|output|constraints|assumptions|done_when|undo_tier|graph|unverified|open|contract|spec'


def parse_unverified(value, extra_lines):
    items = []
    for m in re.finditer(r'(R\d+)\b\s*[·:]?\s*(.*?)(?=\s*·?\s*\bR\d+\b|$)', value):
        items.append(m.group(1, 2))
    for l in extra_lines:  # §6 one-per-line form
        lm = re.match(r'^\s*-\s*\[?(R\d+)\]?\s*[·:]?\s*(.*)$', l)
        if lm:
            items.append(lm.group(1, 2))
    out = []
    for rid, txt in items:
        st = 'verified' if re.search(r'확인됨|verified', txt) else 'accepted' if re.search(r'수용|accepted', txt) else 'open'
        txt = re.sub(r'\s*·\s*(?:상태|status)\s*:.*$', '', txt).strip(' ·')
        out.append({'id': rid, 'text': txt, 'status': st})
    return out


def parse_contract(text):
    lines = text.splitlines()
    c = {}
    unv_extra, in_unv = [], False
    for l in lines:
        m = re.match(rf'^({CONTRACT_KEYS})\s*:\s*(.*)$', l)
        if m:
            c[m.group(1)] = m.group(2).strip()
            in_unv = m.group(1) == 'unverified'
        elif in_unv and l.lstrip().startswith('-'):
            unv_extra.append(l)
        else:
            in_unv = False
    unverified = parse_unverified(c.get('unverified', ''), unv_extra)
    head = next((l for l in lines if l.startswith('# ')), '')
    return {'goal': c.get('goal'), 'done_when': c.get('done_when'),
            'undo_tier': next((m.group() for m in [TIER.search(c.get('undo_tier', ''))] if m), None),
            'graph': c.get('graph'), 'raw': text}, unverified, head


METRICS = [('unit', re.compile(r'\bunit (\d+)')), ('browser', re.compile(r'\bbrowser (\d+)')),
           ('test', re.compile(r'\btest (\d+)/(\d+)'))]


def line_value(body, label):
    for b in body:
        m = re.match(rf'^\s*(?:-\s*)?{label}[^:]*:\s*(.*)$', b)
        if m:
            return m.group(1).strip()
    return None


def parse_runs(ctx, text, path):
    runs = {}
    bl = blocks(text, re.compile(r'#{2,3} '))
    if not bl and text.strip():
        ctx.warn(path, None, 'attempt/review 머리줄 없음')
    for line, header, body in bl:
        # '## attempt 1' (single loop) or '### N2 · attempt 1' (graph, formats.md)
        m = re.match(r'(?:(N\d+)\s*·\s*)?(attempt|review)\s+(\d+)\b\s*(.*)$', header, re.I)
        if not m:
            ctx.warn(path, line, f'runs 머리줄 형식 아님: {header[:40]}')
            continue
        node, kind, n = m.group(1), m.group(2).lower(), int(m.group(3))
        raw = '\n'.join(['## ' + header] + body).strip()
        if (node, kind, n) in runs:  # e.g. "attempt 4 지시" + "attempt 4 결과" -> one attempt
            r = runs[(node, kind, n)]
            r['raw'] += '\n\n' + raw
            for k, v in parse_run_fields(kind, header, body).items():
                if r.get(k) in (None, [], {}):
                    r[k] = v
            continue
        r = {'kind': kind, 'n': n, 'node': node}
        r.update(parse_run_fields(kind, header, body))
        r['raw'] = raw
        runs[(node, kind, n)] = r
    return list(runs.values())


def parse_run_fields(kind, header, body):
    text = header + '\n' + '\n'.join(body)
    if kind == 'review':
        verdict_src = line_value(body, '(?:판정|VERDICT)') or text
        hits = [(verdict_src.find(w), v) for w, v in
                [('approve', 'approve'), ('승인', 'approve'), ('changes', 'changes')] if w in verdict_src]
        return {'verdict': min(hits)[1] if hits else None}
    dm = DATE.search(header)
    wm = CTX.search(header)
    saw = line_value(body, 'SAW')
    ev = line_value(body, '(?:증거|evidence)')
    if ev:  # "evidence/T-001/{a.log,b.txt}" -> "evidence/T-001/a.log, evidence/T-001/b.txt"
        ev = re.sub(r'([\w./-]*)\{([^}]*)\}', lambda m: ', '.join(m.group(1) + x.strip() for x in m.group(2).split(',')), ev)
    evidence = [t for t in re.split(r'[,\s]+', ev or '') if ('/' in t or re.search(r'\.\w+$', t)) and not t.startswith('(')]
    metrics = {}
    src = saw or text
    for k, pat in METRICS:
        mm = pat.search(src)
        if mm:
            metrics[k] = int(mm.group(1))
            if k == 'test':
                metrics['test_total'] = int(mm.group(2))
    return {'date': dm.group() if dm else None, 'worker': wm.group() if wm else None,
            'expected': line_value(body, 'EXPECTED'), 'saw': saw, 'evidence': evidence, 'metrics': metrics}


def parse_graph(text):
    headers, rows = parse_table(text)
    nodes = [dict(zip(headers, r)) for r in rows] if headers else []
    edges = next((l.split(':', 1)[1].strip() for l in text.splitlines() if l.startswith('edges:')), None)
    return nodes, edges


def best_feature(text, features):
    hits = [f for f in features if f and f in text]
    return max(hits, key=len) if hits else None


def parse_tasks(ctx, repo, agent_dir, features, progress):
    out = []
    tdir = os.path.join(agent_dir, 'tasks')
    for tid in list_dir(tdir):
        if not os.path.isdir(os.path.join(tdir, tid)):
            continue
        rd = lambda name: read_md(ctx, agent_dir, f'tasks/{tid}/{name}')
        contract_txt, runs_txt, graph_txt, summary_txt = rd('contract.md'), rd('runs.md'), rd('graph.md'), rd('summary.md')
        task = {'repo': repo, 'id': tid, 'title': None, 'feature': None, 'contract': None, 'unverified': [],
                'runs': [], 'nodes': [], 'edges_raw': None, 'summary_raw': summary_txt, 'done': summary_txt is not None}
        head = ''
        if contract_txt is not None:
            task['contract'], task['unverified'], head = parse_contract(contract_txt)
            parts = [p.strip() for p in head.lstrip('# ').split(' · ')]
            task['title'] = (re.sub(r'\s*\([^)]*\)\s*$', '', parts[1]).strip() if len(parts) > 1
                             else task['contract']['goal'])  # English contracts have no '# T-### · title' line
            if not task['contract']['goal']:
                ctx.warn(os.path.join(tdir, tid, 'contract.md'), None, 'goal 줄 없음')
        prog = '\n'.join(l for l in (progress or '').splitlines() if tid in l)
        task['feature'] = best_feature(head, features) or best_feature(prog, features)
        if runs_txt is not None:
            task['runs'] = parse_runs(ctx, runs_txt, os.path.join(tdir, tid, 'runs.md'))
        if graph_txt is not None:
            task['nodes'], task['edges_raw'] = parse_graph(graph_txt)
        if summary_txt:
            for l in summary_txt.splitlines():
                m = re.match(r'^\s*(?:-\s*)?unverified\s*:\s*(.+)$', l)
                if m:
                    task['unverified'].append({'id': None, 'text': m.group(1).strip(), 'status': 'open'})
        out.append(task)
    return out


# ---------- evidence / traces ----------
KINDS = {'image': {'png', 'jpg', 'jpeg', 'gif', 'webp', 'svg'}, 'video': {'mp4', 'mov', 'webm', 'm4v'},
         'log': {'log', 'txt', 'out'}, 'diff': {'diff', 'patch'}}


def list_evidence(repo, agent_dir):
    out = []
    base = os.path.join(agent_dir, 'evidence')
    if os.path.islink(base) or not os.path.isdir(base):
        return out
    for root, dirs, files in os.walk(base):  # os.walk does not follow symlinked dirs by default
        dirs[:] = sorted(d for d in dirs if not os.path.islink(os.path.join(root, d)))
        for fn in sorted(files):
            p = os.path.join(root, fn)
            if os.path.islink(p):
                continue
            try:
                st = os.stat(p, follow_symlinks=False)
            except OSError:
                continue
            parts = os.path.relpath(p, base).split(os.sep)
            task, rel = (parts[0], '/'.join(parts[1:])) if len(parts) > 1 else (None, parts[0])
            ext = fn.rsplit('.', 1)[1].lower() if '.' in fn else ''
            out.append({'repo': repo, 'task': task, 'rel': rel, 'href': href(p),
                        'kind': next((k for k, v in KINDS.items() if ext in v), 'doc'), 'ext': ext,
                        'bytes': st.st_size,
                        'mtime': datetime.fromtimestamp(st.st_mtime).astimezone().isoformat(timespec='seconds')})
    return out


def read_traces(ctx, repo, agent_dir, buckets, tools, sessions):
    tdir = os.path.join(agent_dir, 'traces')
    for name in list_dir(tdir):
        path = safe_path(agent_dir, f'traces/{name}')
        if path is None:
            continue
        bad = 0
        try:
            with open(path, encoding='utf-8', errors='replace') as f:
                for line in f:
                    if not line.strip():
                        continue
                    try:
                        d = json.loads(line)
                        # only these three keys ever leave this scope; input/raw are never kept (§5)
                        ts, sess, tool = d.get('ts'), d.get('session'), d.get('tool')
                        del d
                        when = datetime.strptime(ts, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc).astimezone()
                    except (ValueError, TypeError, AttributeError):
                        bad += 1
                        continue
                    buckets[(repo, when.strftime('%Y-%m-%d'), when.hour)] += 1
                    if isinstance(tool, str):
                        tools[tool] += 1
                    if isinstance(sess, str):
                        sessions.add(sess)
        except OSError as e:
            ctx.warn(path, None, f'읽기 실패: {e.strerror}')
        if bad:
            ctx.warn(path, None, f'못 읽은 줄 {bad}개 건너뜀')


# ---------- discovery / build ----------
def find_agent_dirs(ctx, roots):
    found = []
    for root in roots:
        root = os.path.abspath(root)
        if not os.path.isdir(root):
            ctx.warn(root, None, 'root 폴더 없음')
            continue
        cands = [(os.path.basename(root), root)] + [
            (e, os.path.join(root, e)) for e in list_dir(root)
            if e not in SKIP_DIRS and os.path.isdir(os.path.join(root, e))]
        for rid, rpath in cands:
            a = os.path.join(rpath, '.agent')
            if os.path.isdir(a) and not os.path.islink(a) and a not in [x[2] for x in found]:
                found.append((rid, rpath, a))
    return found


def workspace_docs(ws, feature):
    d = os.path.join(ws, feature) if ws else None
    if not d or os.path.islink(d) or not os.path.isdir(d):
        return []
    return [{'name': n, 'href': href(os.path.join(d, n))} for n in list_dir(d)
            if n.endswith('.md') and os.path.isfile(os.path.join(d, n))]


def build(roots, workspace=None):
    ctx = Ctx()
    agents = find_agent_dirs(ctx, roots)
    if not agents:
        ctx.warn(','.join(roots), None, '.agent 폴더를 못 찾음')
    if workspace is None and roots:
        guess = os.path.join(os.path.abspath(roots[0]), '_workspace')
        workspace = guess if os.path.isdir(guess) and not os.path.islink(guess) else None

    repos, sessions = [], []
    texts = {}
    for rid, rpath, a in agents:
        t = {n: read_md(ctx, a, f'{n}.md') for n in ('SESSIONS', 'DECISIONS', 'APPROVALS', 'LESSONS', 'PROGRESS', 'BASELINE')}
        texts[rid] = t
        if t['SESSIONS'] is not None:
            sessions += parse_sessions(ctx, rid, t['SESSIONS'], os.path.join(a, 'SESSIONS.md'))
        b = t['BASELINE']
        repos.append({'id': rid, 'path': rpath, 'agent_dir': a,
                      'baseline': {'date': (DATE.search(b.splitlines()[0]) or [None])[0] if b and b.strip() else None,
                                   'raw': b} if b is not None else None,
                      'progress_raw': t['PROGRESS'],
                      'lessons': [{'id': m.group(1), 'raw': l} for l in (t['LESSONS'] or '').splitlines()
                                  for m in [re.match(r'^(L-\d{4})', l)] if m]})

    feat_repos = {}
    for s in sessions:
        feat_repos.setdefault(s['feature'], [])
        if s['repo'] not in feat_repos[s['feature']]:
            feat_repos[s['feature']].append(s['repo'])
    features = [{'id': f, 'repos': r, 'docs': workspace_docs(workspace, f)} for f, r in feat_repos.items()]
    fnames = list(feat_repos)

    decisions, approvals, tasks, evidence = [], [], [], []
    buckets, tools, trace_sessions = Counter(), Counter(), set()
    for rid, rpath, a in agents:
        t = texts[rid]
        if t['DECISIONS'] is not None:
            decisions += parse_decisions(ctx, rid, t['DECISIONS'], os.path.join(a, 'DECISIONS.md'), fnames)
        if t['APPROVALS'] is not None:
            approvals += parse_approvals(ctx, rid, t['APPROVALS'], os.path.join(a, 'APPROVALS.md'), fnames)
        tasks += parse_tasks(ctx, rid, a, fnames, t['PROGRESS'])
        evidence += list_evidence(rid, a)
        read_traces(ctx, rid, a, buckets, tools, trace_sessions)

    # English headers name a task, not a feature: take the feature from that task
    tfeat = {(t['repo'], t['id']): t['feature'] for t in tasks}
    for x, k in [(d, 'scope') for d in decisions] + [(a, 'feature') for a in approvals]:
        if x[k] is None and x['task']:
            x[k] = tfeat.get((x['refs'][0]['repo'], x['task']))
    decisions = sorted(merge(decisions), key=lambda d: (d['date'] or '', d['title']))
    tz = datetime.now().astimezone().strftime('%z')
    return {
        'schema': 1,
        'generated_at': datetime.now().astimezone().isoformat(timespec='seconds'),
        'roots': [os.path.abspath(r) for r in roots],
        'workspace_root': os.path.abspath(workspace) if workspace else None,
        'builder': os.path.abspath(__file__),
        'repos': repos, 'features': features, 'sessions': sessions,
        'decisions': decisions, 'approvals': merge(approvals), 'tasks': tasks, 'evidence': evidence,
        'activity': {'tz': f'{tz[:3]}:{tz[3:]}',
                     'buckets': [{'repo': r, 'date': d, 'hour': h, 'count': c} for (r, d, h), c in sorted(buckets.items())],
                     'tools': dict(tools.most_common()), 'sessions': len(trace_sessions)},
        'warnings': ctx.warnings,
    }


def to_html(data, template_path=os.path.join(HERE, 'template.html')):
    with open(template_path, encoding='utf-8') as f:
        tpl = f.read()
    if '/*__DATA__*/' not in tpl:
        raise ValueError(f'{template_path} 에 /*__DATA__*/ 자리가 없음')
    blob = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
    return tpl.replace('/*__DATA__*/', blob, 1)


def add_thumbs(data, size=360):
    # 아티팩트처럼 file:// 이 안 열리는 곳에서도 보이게, 이미지 증거를 작은 JPEG 로 줄여 data URI 로 싣는다.
    # shortcut: macOS sips 만 지원, 다른 OS 에서 필요해지면 Pillow 선택 의존성으로 교체
    import base64, shutil, subprocess, tempfile
    from urllib.parse import unquote, urlparse
    if not shutil.which('sips'):
        print('--thumbs: sips 없음, 썸네일 생략', file=sys.stderr)
        return 0
    n = 0
    with tempfile.TemporaryDirectory() as tmp:
        for i, e in enumerate(data['evidence']):
            if e.get('kind') != 'image' or e.get('ext') == 'svg':
                continue
            src, dst = unquote(urlparse(e['href']).path), os.path.join(tmp, f'{i}.jpg')
            r = subprocess.run(['sips', '-Z', str(size), '-s', 'format', 'jpeg', '-s', 'formatOptions', '70', src, '--out', dst],
                               capture_output=True)
            if r.returncode == 0 and os.path.isfile(dst):
                with open(dst, 'rb') as f:
                    e['thumb'] = 'data:image/jpeg;base64,' + base64.b64encode(f.read()).decode()
                n += 1
    return n


def icon_png(size=512):
    # 앱 아이콘: 인디고 바탕에 흰 막대 3개. 표준 라이브러리만으로 PNG 를 만든다.
    import struct, zlib
    bg, fg = (0x5b, 0x5b, 0xd6), (255, 255, 255)
    u = size / 256
    bars = [(64, 150), (113, 100), (162, 64)]
    rows = []
    for y in range(size):
        row = bytearray([0])
        for x in range(size):
            c = bg
            for bx, top in bars:
                if bx * u <= x < (bx + 30) * u and top * u <= y < 192 * u:
                    c = fg
            row += bytes(c)
        rows.append(bytes(row))
    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(b''.join(rows), 9)) + chunk(b'IEND', b''))


def serve(roots, workspace, port):
    """내 컴퓨터 전용 대시보드. 127.0.0.1 에만 열고, 열 때마다·갱신할 때마다 기록을 다시 읽는다."""
    import mimetypes
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    from urllib.parse import parse_qs, unquote, urlparse
    hosts = {f'127.0.0.1:{port}', f'localhost:{port}'}
    state = {'allowed': set()}
    icon = icon_png()

    def fresh():
        d = build(roots, workspace)
        ok = {unquote(urlparse(e['href']).path) for e in d['evidence']}
        ok |= {unquote(urlparse(x['href']).path) for f in d['features'] for x in f.get('docs', [])}
        state['allowed'] = ok  # 파일은 기록에 나온 증거·문서만 내준다
        return d

    manifest = json.dumps({'name': '하네스 작업 현황', 'short_name': '하네스', 'start_url': '/', 'display': 'standalone',
                           'background_color': '#ffffff', 'theme_color': '#5b5bd6',
                           'icons': [{'src': '/icon.png', 'sizes': '512x512', 'type': 'image/png'},
                                     {'src': '/icon.png', 'sizes': '192x192', 'type': 'image/png'}]}, ensure_ascii=False)

    class H(BaseHTTPRequestHandler):
        def send(self, code, body, ctype):
            if isinstance(body, str):
                body = body.encode('utf-8')
            self.send_response(code)
            self.send_header('Content-Type', ctype)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.headers.get('Host') not in hosts:  # DNS 리바인딩 차단
                return self.send(403, 'forbidden', 'text/plain; charset=utf-8')
            u = urlparse(self.path)
            try:
                if u.path == '/':
                    html = to_html(fresh()).replace('</head>', '<link rel="manifest" href="/manifest.webmanifest">'
                                                    '<link rel="icon" href="/icon.png"><meta name="theme-color" content="#5b5bd6"></head>', 1)
                    return self.send(200, html, 'text/html; charset=utf-8')
                if u.path == '/data.json':
                    return self.send(200, json.dumps(fresh(), ensure_ascii=False), 'application/json; charset=utf-8')
                if u.path == '/manifest.webmanifest':
                    return self.send(200, manifest, 'application/manifest+json; charset=utf-8')
                if u.path == '/icon.png':
                    return self.send(200, icon, 'image/png')
                if u.path == '/f':
                    p = (parse_qs(u.query).get('p') or [''])[0]
                    if p not in state['allowed'] or os.path.islink(p) or not os.path.isfile(p):
                        return self.send(404, 'not found', 'text/plain; charset=utf-8')
                    ctype = mimetypes.guess_type(p)[0] or 'application/octet-stream'
                    if ctype.startswith('text/') or p.endswith(('.md', '.log', '.txt', '.diff', '.patch', '.out')):
                        ctype = 'text/plain; charset=utf-8'
                    with open(p, 'rb') as f:
                        return self.send(200, f.read(), ctype)
                return self.send(404, 'not found', 'text/plain; charset=utf-8')
            except Exception as e:  # 기록이 깨져도 서버는 살아 있게
                return self.send(500, f'build failed: {e}', 'text/plain; charset=utf-8')

        def log_message(self, *a):
            pass

    srv = ThreadingHTTPServer(('127.0.0.1', port), H)
    print(f'http://127.0.0.1:{port}/', file=sys.stderr)
    srv.serve_forever()


def main(argv=None):
    ap = argparse.ArgumentParser(description='harness dashboard builder')
    ap.add_argument('--root', action='append', required=True)
    ap.add_argument('--workspace')
    ap.add_argument('--out')
    ap.add_argument('--json')
    ap.add_argument('--thumbs', action='store_true', help='이미지 증거를 축소 썸네일로 HTML 에 넣는다(아티팩트용, macOS sips)')
    ap.add_argument('--serve', type=int, metavar='PORT', help='127.0.0.1:PORT 에 실시간 대시보드를 연다(내 컴퓨터 전용)')
    a = ap.parse_args(argv)
    if a.serve:
        serve(a.root, a.workspace, a.serve)
        return 0
    out = a.out
    if out is None and a.json is None:
        d = os.path.join(os.path.abspath(a.root[0]), '.agent')
        if not os.path.isdir(d):
            ap.error(f'--out 필요 ({d} 없음)')
        out = os.path.join(d, 'dashboard.html')
    data = build(a.root, a.workspace)
    if a.thumbs:
        print(f'thumbs {add_thumbs(data)}', file=sys.stderr)
    if a.json:
        with open(a.json, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
    if out:
        try:
            html = to_html(data)
        except (OSError, ValueError) as e:
            print(f'HTML 생성 실패: {e} (template.html 은 build.py 옆에 있어야 함)', file=sys.stderr)
            return 2
        with open(out, 'w', encoding='utf-8') as f:
            f.write(html)
    print(f"repos {len(data['repos'])} · sessions {len(data['sessions'])} · decisions {len(data['decisions'])} · "
          f"approvals {len(data['approvals'])} · tasks {len(data['tasks'])} · evidence {len(data['evidence'])} · "
          f"warnings {len(data['warnings'])}", file=sys.stderr)
    return 0


if __name__ == '__main__':
    sys.exit(main())
