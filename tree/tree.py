"""Herdr's sidebar as one list: awake sessions of every project, by project, then the sleeping ones, each with
what it waits for, since when, and how full its window is. Herdr knows only working / idle; the rest is what
the session kit leaves in ~/.claude/ctx/<session>.json (fill) and .state.json (closed, waits, asks, stopped_at).
tree.py watch - the one process that keeps the list, started with Herdr and ended with it
tree.py next  - go to the next session that waits for the author; tree.py naps - hide or show the sleeping
Tokens config.toml draws: $project / $rest - heading above the first session of a group (awake / asleep),
$row - sign and name, $state - words and time, $fill / $full - the window below and above the closing threshold,
$nap - the sort key, $naps - how many sleep in a project. turn.txt - who waits, for the right edge of the tab bar."""
import json, msvcrt, os, re, sys, time, traceback
CTX = os.path.expanduser('~/.claude/ctx'); KIT = os.path.expanduser('~/.claude/kit/config.json')
# state: (sign, words, rank for F2). A filled sign calls the author; a stop is never anything but his turn or its own work
STATES = {'answer': ('●', 'ждёт ответа', 0), 'done': ('●', 'готово', 1), 'clear': ('●', 'нажми /clear', 2), 'free': ('○', 'твой ход', 3),
          'own': ('◌', 'ждёт своих', None), 'closing': ('◐', 'закрывается', None), 'working': ('◐', 'работает', None), 'asleep': ('·', 'спит', None),
          'sleeping': ('◐', 'засыпает', None), 'waking': ('◐', 'просыпается', None), 'restarting': ('◐', 'перезапускается', None)}      # menu.py says so while it does it
DOING = ('sleeping', 'waking', 'restarting')
SIGNED = re.compile('^[●○◌◐·] ')
ASLEEP = 'спит'                                    # the agent label nap.py reports
SERVER = 3600                                      # a command, a monitor or a timer older than this is left running, not awaited
SOURCE = 'plugin:local.tree'
BLANK = '\u2800'                                   # Herdr indents an entry's first row by 1, the next by 3, and trims spaces
PASTE = set()                                      # panes already told so
NAME = WORDS = 15                                  # columns
STATE = os.environ['HERDR_PLUGIN_STATE_DIR']
HIDDEN, SINCE, TURN = (os.path.join(STATE, x) for x in ('naps-hidden', 'since.json', 'turn.txt'))

def call(method, **params):
    for _ in range(40):
        try: pipe = open('\\\\.\\pipe\\' + os.environ['HERDR_SOCKET_PATH'], 'r+b', buffering=0); break
        except OSError: time.sleep(.05)            # every pipe instance is busy for a moment
    else: raise SystemExit('Herdr is not reachable')
    with pipe:
        pipe.write((json.dumps({'id': 'tree', 'method': method, 'params': params}) + '\n').encode())
        answer = b''
        while not answer.endswith(b'\n'):
            part = pipe.read(65536)
            if not part: break
            answer += part
    answer = json.loads(answer)
    if 'error' in answer: raise RuntimeError(f"{method}: {answer['error']}")
    return answer['result']

def read(path):
    try: return json.load(open(path, encoding='utf-8'))
    except (OSError, ValueError): return {}

def asleep(a): return a.get('agent') == ASLEEP
def sid(a): return (a.get('agent_session') or {}).get('value') or ''

def sessions():
    """The snapshot and its sessions in the order of the list."""
    s = call('session.snapshot')['snapshot']
    place = {x: i for i, x in enumerate([w['workspace_id'] for w in s['workspaces']] + [t['tab_id'] for t in s['tabs']])}
    return s, sorted(s['agents'], key=lambda a: (asleep(a), place[a['workspace_id']], place[a['tab_id']]))

def state(a, hard):
    """(state, when the last turn stopped or None, window fill or None)"""
    if doing := (a.get('tokens') or {}).get('doing'): return doing, None, None
    if asleep(a): return 'asleep', None, None
    kit, now = read(f'{CTX}/{sid(a)}.state.json'), time.time()
    pct, seen, since = read(f'{CTX}/{sid(a)}.json').get('pct'), a['agent_status'], kit.get('stopped_at')
    closed = kit.get('state') == 'closed' and not kit.get('went_on')
    if seen == 'blocked': return 'answer', None, pct
    waits = (kit.get('waits') or {}).values() if since else ()
    # Herdr calls waiting for subagents work too, and so does Claude's own title; only the kit saw the turn stop
    if seen == 'working' and not any(w['type'] in ('subagent', 'workflow') for w in waits):
        return 'closing' if kit.get('blocked_at') and not kit.get('went_on') and kit.get('state') != 'closed' and (pct or 0) >= hard else 'working', None, pct
    if kit.get('asks'): return 'answer', since, pct
    if closed: return 'clear', since, pct
    # a server may run behind a finished result: unseen, it is shown as finished whatever still runs
    if seen != 'done' and any(w['type'] in ('subagent', 'workflow') or now - w['since'] < SERVER for w in waits): return 'own', since, pct
    return 'done' if seen == 'done' else 'free', since, pct

def ago(t):
    m = max(0, int(time.time() - t) // 60)
    return '<1м' if not m else f'{m}м' if m < 60 else f'{m // 60}ч' if m < 1440 else f'{m // 1440}д'

def refresh(since, view):
    hidden, hard = os.path.exists(HIDDEN), read(KIT).get('hard_pct', 60)
    if view != (hidden, turn := int(time.time()) // 10):        # again and again: Herdr forgets it all when it restarts or the plugin is relinked
        PASTE.clear()
        call('agent.view.set', source=SOURCE, label='F2 ждут · F3 меню · F4 спят',
             sort=[{'field': f, 'order': 'asc'} for f in ({'token': 'nap'}, 'workspace_order', 'tab_order')],
             **({'filter': {'op': 'not', 'filter': {'op': 'eq', 'field': 'agent', 'value': ASLEEP}}} if hidden else {}))
    s, agents = sessions()
    tab = {t['tab_id']: t['label'] for t in s['tabs']}; title = {p['pane_id']: p.get('terminal_title_stripped') for p in s['panes']}
    project = {w['workspace_id']: w['label'] for w in s['workspaces']}
    for w in s['workspaces']:
        n = sum(asleep(a) and a['workspace_id'] == w['workspace_id'] for a in agents); naps = str(n) if n else None
        if (w.get('tokens') or {}).get('naps') != naps:
            call('workspace.report_metadata', workspace_id=w['workspace_id'], source=SOURCE, tokens={'naps': naps})
    group, before, his, signs = None, json.dumps(since), [], {}
    for a in agents:
        if a.get('agent') == 'claude' and a['pane_id'] not in PASTE:       # a right click goes to Claude, and Claude pastes
            call('pane.input.set', pane_id=a['pane_id'], right_click='pane'); PASTE.add(a['pane_id'])
        pane, (kind, began, pct) = a['pane_id'], state(a, hard); sign, words, _ = STATES[kind]
        key = [sid(a), kind in ('working', 'closing')]    # seen or answered, a stop began when it began
        if since.get(pane, [None])[0] != key:      # first sight after a start: what the kit remembers
            since[pane] = [key, time.time() if pane in since or not began or key[1] else began]
        name = SIGNED.sub('', tab[a['tab_id']])
        label = name
        if STATES[kind][2] in (0, 1, 2) and a['pane_id'] != s['focused_pane_id']: his.append(name)
        if name.isdigit() and title[pane] and title[pane] != 'Claude Code' and not asleep(a): name = title[pane]
        first, group = group != (asleep(a), a['workspace_id']), (asleep(a), a['workspace_id'])
        head = project[a['workspace_id']] if first else None
        short = name if len(name) <= NAME else name[:NAME - 1] + '…'
        fill = f'{pct:.0f}%' if pct else None
        tokens = {'project': None if asleep(a) else head, 'rest': head if asleep(a) else None, 'nap': str(int(asleep(a))),
                  'row': ('' if first else BLANK * 2) + f'{sign} {short}' + ('' if kind == 'asleep' else BLANK * (NAME - len(short))),
                  'state': None if kind == 'asleep' else (words if kind in DOING else f'{words} {ago(since[pane][1])}').ljust(WORDS, BLANK),
                  'fill': fill if fill and pct < hard else None, 'full': fill if fill and pct >= hard else None}
        had = a.get('tokens') or {}
        if any(had.get(k) != v for k, v in tokens.items()): call('pane.report_metadata', pane_id=pane, source=SOURCE, tokens=tokens)
        signs.setdefault(a['tab_id'], []).append((9 if STATES[kind][2] is None else STATES[kind][2], sign, label))
    for id, seen in signs.items():                 # of a split tab - the sign that calls the author most
        _, sign, label = min(seen, key=lambda x: x[0])
        if not label.isdigit() and tab[id] != (want := f'{sign} {label}'): call('tab.rename', tab_id=id, label=want)
    text = f"ждут тебя: {', '.join(his)} " if his else ''
    if not os.path.exists(TURN) or open(TURN, encoding='utf-8').read() != text: open(TURN, 'w', encoding='utf-8').write(text)
    for pane in since.keys() - {a['pane_id'] for a in agents}: del since[pane]
    if json.dumps(since) != before: json.dump(since, open(SINCE, 'w', encoding='utf-8'))
    return hidden, turn

def watch():
    lock = open(os.path.join(STATE, 'lock'), 'w')
    for _ in range(10):                            # the one of a stopped Herdr takes a moment to leave
        try: msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1); break
        except OSError: time.sleep(1)
    else: return                                   # another one keeps the list
    since, view = read(SINCE), None
    while True:
        try: view = refresh(since, view)
        except (RuntimeError, KeyError): pass      # a pane or a tab went away between the snapshot and the write
        except Exception: open(os.path.join(STATE, 'list.log'), 'w', encoding='utf-8').write(traceback.format_exc())       # the list must outlive it
        time.sleep(1)

def go_next():
    s, agents = sessions(); hard = read(KIT).get('hard_pct', 60)
    here = next((i for i, a in enumerate(agents) if a['pane_id'] == s['focused_pane_id']), -1)
    ring = [(STATES[state(a, hard)[0]][2], a) for a in agents[here + 1:] + agents[:max(here, 0)]]
    ring = [x for x in ring if x[0] is not None]
    if ring: call('pane.focus', pane_id=min(ring, key=lambda x: x[0])[1]['pane_id'])
    else: call('notification.show', title='Никто не ждёт')

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'watch': watch()
    elif mode == 'next': go_next()
    elif mode == 'naps': os.remove(HIDDEN) if os.path.exists(HIDDEN) else open(HIDDEN, 'w').close()
