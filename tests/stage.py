"""The stand of the menus: an isolated Herdr with a realistic set of sessions; its own home, config, state and pipe."""
from lib import *
import atexit, pathlib, psutil, re, shutil, uuid
sys.path.insert(0, os.path.dirname(S)); import install
sys.stdout.reconfigure(encoding='utf-8'); HOME, RUN = S + r'\home', S + r'\run'; PY = sys.base_prefix; M = 60; N = time.time()
for d in (XDG, XDG + '-state', HOME, RUN):
    for _ in range(40):                            # the last run's list keeper leaves a moment after its Herdr
        shutil.rmtree(d, ignore_errors=True)
        if not os.path.exists(d): break
        time.sleep(.5)
CTX = HOME + r'\.claude\ctx'; os.makedirs(CTX); os.makedirs(HOME + r'\.claude\projects\p'); os.makedirs(HOME + r'\.claude\kit'); json.dump({'hard_pct': 60}, open(HOME + r'\.claude\kit\config.json', 'w'))
install.put(pathlib.Path(HOME), pathlib.Path(PY)); shutil.move(HOME + r'\.herdr\tree', RUN); shutil.copy(PY + r'\python.exe', HOME + r'\claude.exe')
FAKE = f'%USERPROFILE%\\claude.exe "{S}/fake.py" resumed -'       # the real nap, waking the stand-in: the real Claude must never start here
x = open(HOME + r'\.herdr\nap.cmd').read(); y = x.replace('claude --resume %~1', FAKE); assert 'claude --resume' not in y and PY in y
open(HOME + r'\.herdr\nap.cmd', 'w').write(y.replace('@echo off', '@echo off\necho nap %1 >> "%USERPROFILE%\\nap.log"'))
x = open(HOME + r'\.herdr\sleep.py', encoding='utf-8').read(); y = x.replace("f'claude --resume {sid}'", repr(FAKE)); assert x != y; open(HOME + r'\.herdr\sleep.py', 'w', encoding='utf-8').write(y)
ENV |= {'USERPROFILE': HOME, 'PYTHONHOME': PY, 'PATH': PY + ';' + HOME + ';' + os.environ['PATH'], 'PYTHONUTF8': '1'}
open(HOME + r'\train.py', 'w').write('import time; time.sleep(900)')
def config():
    c = install.fill('config.toml', pathlib.Path(HOME), pathlib.Path(PY)).replace('delivery = "system"', 'delivery = "off"').replace(r'%LOCALAPPDATA%\herdr\plugins\local.tree', XDG + r'-state\herdr\plugins\local.tree')
    x = (HOME + r'\.herdr\shell.cmd').replace('\\', '\\\\'); assert x in c; return c.replace(x, 'C:\\\\Windows\\\\System32\\\\cmd.exe')
os.makedirs(XDG + r'\herdr'); open(XDG + r'\herdr\config.toml', 'w', encoding='utf-8').write(config())
x = open(RUN + r'\herdr-plugin.toml', encoding='utf-8').read(); i, j = x.index('[[startup]]'), x.index('[[actions]]'); open(RUN + r'\herdr-plugin.toml', 'w', encoding='utf-8').write(x[:i] + x[j:])
#  project: name, Herdr's status, window fill, what the kit wrote, how the stand-in behaves
W = {'Atlas': [('фото', 'nap', 0, {}, ''), ('Atlas', 'idle', 46, dict(stopped_at=N - 25 * M), ''), ('atlas-ui', 'idle', 75, dict(state='closed', went_on=False, stopped_at=N - 14 * M), ''), ('анализ', 'idle', 30, dict(stopped_at=N - 190 * M, asks=True), '')],
     'Orion': [('Orion', 'working', 41, dict(stopped_at=N - 9 * M, waits={'x': dict(type='subagent', since=N - 9 * M)}), ''), ('ui', 'working', 35, dict(stopped_at=None), 'fg')],
     'Vega': [('дизайн', 'nap', 0, {}, ''), ('игра', 'nap', 0, {}, '')],
     'Misc': [('kit', 'idle', 20, dict(stopped_at=N - 3 * M, waits={'b': dict(type='shell', since=N - 312 * M)}), 'bg'), ('отчёт', 'idle', 56, dict(stopped_at=N - 40 * M), 'draft'), ('поиск', 'idle', 53, dict(stopped_at=N - 5 * M), ''), ('сервер', 'console', 0, {}, '')]}
ids, spaces = {}, {}
def stop():
    for a in (('session', 'stop', 'designtest'), ('server', 'stop')): herdr(*a, ok=False)
    for p in psutil.process_iter(['exe', 'cmdline']):                # only what this stand started
        if (p.info['exe'] or '').startswith(HOME): [c.kill() for c in p.children(recursive=True)]; p.kill()
def start(cols=198, rows=53):
    t = Tui(cols=cols, rows=rows); atexit.register(stop); time.sleep(3); herdr('plugin', 'link', RUN)
    first = herdr('workspace', 'list')['workspaces']
    for w, tabs in W.items():
        for i, (name, st, pct, kit, how) in enumerate(tabs):
            x = herdr('tab', 'create', '--workspace', spaces[w], '--cwd', S, '--no-focus', '--label', name) if i else herdr('workspace', 'create', '--label', w, '--cwd', S, '--no-focus')
            if not i: spaces[w] = x['workspace']['workspace_id']; herdr('tab', 'rename', x['tab']['tab_id'], name)
            p = ids[name] = x['root_pane']['pane_id']; sid = str(uuid.uuid5(uuid.NAMESPACE_DNS, name))
            if st == 'nap': herdr('pane', 'run', p, f'cls & {PY}\\python.exe "{S}/hold.py" {name}')
            elif st == 'console': herdr('pane', 'run', p, f'cls & {PY}\\python.exe %USERPROFILE%\\train.py')
            else: herdr('pane', 'run', p, f'cls & %USERPROFILE%\\claude.exe "{S}/fake.py" {name} {how or "-"}'); json.dump(dict(pct=pct), open(f'{CTX}/{sid}.json', 'w')); name != 'atlas-ui' and open(f'{HOME}/.claude/projects/p/{sid}.jsonl', 'w').close(); json.dump(kit, open(f'{CTX}/{sid}.state.json', 'w'))
    for w in first: herdr('workspace', 'close', w['workspace_id'], ok=False)
    time.sleep(3)
    for w, tabs in W.items():
        for name, st, *_ in tabs: st != 'console' and report(name, st)
    herdr('plugin', 'action', 'invoke', 'local.tree.watch', ok=False); focus('Atlas'); time.sleep(4)
    return t
def report(name, st):
    sid = str(uuid.uuid5(uuid.NAMESPACE_DNS, name))
    if st == 'nap': herdr('pane', 'report-agent', ids[name], '--source', 'user:nap', '--agent', 'спит', '--state', 'unknown')
    else: herdr('pane', 'report-agent', ids[name], '--source', 'user:probe', '--agent', 'claude', '--state', st); herdr('pane', 'report-agent-session', ids[name], '--source', 'herdr:claude', '--agent', 'claude', '--agent-session-id', sid)
def focus(name): herdr('pane', 'focus', '--pane', ids[name], ok=False) if 0 else herdr('agent', 'focus', ids[name])
def load():
    """The plugin's own modules, inside this process, talking to the stand."""
    sock = re.search(r'[A-Z]:\S*herdr\.sock', str(herdr('status', 'server', ok=False)))[0]
    os.environ.update(ENV | {'HERDR_PLUGIN_STATE_DIR': XDG + r'-state\herdr\plugins\local.tree', 'HERDR_SOCKET_PATH': sock, 'HERDR_BIN_PATH': H}); sys.path.insert(0, RUN)
    import menu, mouse; return menu, mouse
