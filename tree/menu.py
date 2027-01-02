"""The author's menus. One thing - one menu, wherever it is clicked: a session (in the list, on its tab, inside it),
a project (its row, its heading in the list, the free part of the tab bar), all sessions (the rest of the left panel).
menu.py             - of the session in focus (F3)
menu.py wait        - loaded ahead by mouse.py, it opens one menu when told which: a fresh Python takes longer than the menu itself
menu.py <kind> <id> <x> <y> - of what mouse.py found under the right click: pane, space or all
Every item stays in its place: one that cannot run now says why, one that costs something says what and wants a second press."""
import ctypes as C, os, sys
KEY = 'herdr-menu ' + os.environ['HERDR_SOCKET_PATH'].replace('\\', '/'); K = C.WinDLL('kernel32'); K.OpenEventW.restype = C.c_void_p; K.SetEvent.argtypes = [C.c_void_p]
if __name__ == '__main__' and len(sys.argv) == 1 and (e := K.OpenEventW(2, False, KEY)): K.SetEvent(e); sys.exit()        # mouse.py has one ready
import json, re, subprocess, time, tkinter, traceback
from concurrent.futures import ThreadPoolExecutor
from popup import Item, choose, U
from tree import call, sessions, ago, asleep, read, HIDDEN, SIGNED, SINCE, STATE, STATES, SOURCE, state, KIT
SLEEP = os.path.expanduser(r'~\.herdr\sleep.py'); sys.path.insert(0, os.path.dirname(SLEEP)); import sleep
herdr = sleep.herdr

def clean(x): return (x or '').replace('\u2800', '').strip()
def text(pane): return sleep.screen(pane)
def typing(a): return 'ждёт твоего ответа' if a['agent_status'] == 'blocked' else sleep.untyped(a['pane_id'])
def capital(x): return x[:1].upper() + x[1:]
def each(f, xs):
    with ThreadPoolExecutor(8) as pool: return list(pool.map(f, xs))
def clipboard():
    r = tkinter.Tk(); r.withdraw()
    try: return r.clipboard_get().strip('\r\n')
    except tkinter.TclError: return ''             # empty, or not a text
    finally: r.destroy()

def running(pane):
    """What a console without Claude is busy with, nothing at an empty prompt."""
    return sleep.console(pane) or ([] if text(pane).rstrip().endswith('>') else [('то, что в консоли', None)])

def stopped(own): return [f'остановится {x}' + (f' ({ago(t)})' if t else '') for x, t in own]
def losses(a, pane):
    """All that closing this pane would lose, in words: the one source for a session and for a whole project."""
    if asleep(a): return []
    if a.get('agent') != 'claude': return stopped(running(pane))
    draft = a['agent_status'] != 'blocked' and sleep.untyped(pane)
    return [x for x, yes in (('прервётся работа', sleep.working(a)), ('вопрос к тебе останется без ответа', a['agent_status'] == 'blocked' or sleep.kit(a).get('asks')),
            ('пропадёт недописанный текст', draft == sleep.DRAFT), ('строку ввода не видно', draft and draft != sleep.DRAFT)) if yes] + stopped(sleep.stops(a))

def turn(pane):
    """Since when this session works on its present turn: the kit forgets the last stop as a turn begins, the list remembers."""
    (_, works), began = read(SINCE).get(pane, [[None, False], 0]); return began if works else time.time()

def ditto(items):
    """The same reason or price on the next button is not repeated at length."""
    return [x._replace(**{f: 'по той же причине' if f == 'off' else 'остановит то же самое' for f in ('off', 'note') if getattr(x, f) and getattr(x, f) == getattr(was, f)}) for was, x in zip([Item('', '')] + items, items)]

def of_session(s, pane):
    p = next(x for x in s['panes'] if x['pane_id'] == pane); label = SIGNED.sub('', next(t['label'] for t in s['tabs'] if t['tab_id'] == p['tab_id']))
    space = next(w for w in s['workspaces'] if w['workspace_id'] == p['workspace_id']); a = next((a for a in s['agents'] if a['pane_id'] == pane), {}); t = a.get('tokens') or {}
    claude = a.get('agent') == 'claude'; last, talk = [], asleep(a) or sleep.begun(a)
    lost, why, own, unsent = each(lambda f: f(a) or '', [lambda a: losses(a, pane), *([sleep.why_not, sleep.stops, typing] if claude else [bool] * 3)])       # each asks Herdr: together
    if asleep(a): first, now = [Item('Разбудить и открыть', 'wake', 'разговор продолжится с того же места')], 'спит'
    elif claude:
        k = sleep.kit(a); closed = k.get('state') == 'closed' and not k.get('went_on'); price = capital(', '.join(stopped(own))); force = ' force' * bool(own)
        fill = clean(t.get('fill') or t.get('full')); full = bool(t.get('full')); now = ' · '.join(filter(None, (clean(t.get('state')), fill and f'окно {fill}')))
        plan = '/close сработает, когда закончит ход' if why == sleep.WORKS else '/close запишет итог, дальше /clear'
        first = ditto([Item('Усыпить', 'one' + force, price or 'освободит память, разговор останется', why, price),
                       Item('Перезапустить Claude', 'restart' + force, price or 'с новыми настройками, разговор останется', why, price),
                       Item('Начать чистую', '>/clear', '/clear: хендофф уже записан', unsent, call=True) if closed else
                       Item('Закрыть с хендоффом', '>/close', plan, unsent or ('' if talk else why), '' if full else f"Окно {fill or 'ещё пустое'}, место есть. Это целый ритуал", call=full)])
        # only what began in this turn holds it: older commands are in the background already
        if why == sleep.WORKS and (pid := sleep.claude(pane)) and (c := [x for x, began in sleep.commands(pid) if began > turn(pane)]): last = [[Item('Увести в фон', 'back', f'Ctrl+B: {c[-1]}')]]
    else:
        off, now, lines = 'в консоли что-то запущено или набрано' if running(pane) else '', 'консоль без Claude', len(clipboard().splitlines())
        first = [Item('Вставить', 'paste', '', '' if lines else 'в буфере нет текста', f'Строк: {lines}, консоль выполнит их сразу' if lines > 1 else ''),
                 *ditto([Item('Запустить Claude', '>claude', off=off), Item('Вернуть старую сессию', '>claude --resume', 'Claude покажет список', off)])]
    way = 'Последняя в проекте: закроется и он. Вернуть: «Открыть проект…» на пустом месте панели' if space['pane_count'] == 1 else \
          'Разговор останется: меню проекта, «Вернуть старую»' if talk else 'Разговор ещё не начат, возвращать нечего' if a else 'Закроется консоль'
    cost = '\n'.join(filter(None, (capital(', '.join(lost)), way)))
    return label if not label.isdigit() else clean(t.get('row'))[2:] or f'Консоль {label}', f"проект {space['label']} · {now}", [first,
        [Item('Переименовать', 'name', name='' if label.isdigit() else label), Item('Убрать из списка', 'shut', cost, ask=cost)], *last]

def people(s, agents):
    """How many and in what states, adding up; and who would fall asleep with the rest, who would not and why."""
    hard = read(KIT).get('hard_pct', 60); kinds = [state(a, hard)[0] for a in agents]; words = []
    for one, many, of in (('ждёт тебя', 'ждут тебя', ('answer', 'done', 'clear')), ('твой ход', 'твой ход', ('free',)), ('ждёт своих', 'ждут своих', ('own',)), ('спит', 'спят', ('asleep',)),
                          ('работает', 'работают', [k for k in STATES if k not in ('answer', 'done', 'clear', 'free', 'own', 'asleep')])):
        if n := sum(k in of for k in kinds): words.append(f'{one if n == 1 else many} {n}')
    tab = {t['tab_id']: SIGNED.sub('', t['label']) for t in s['tabs']}; up = [a for a in agents if not asleep(a)]
    why = each(lambda a: 'открыта' if a['pane_id'] == s['focused_pane_id'] else sleep.spared(a), up); order = ('открыта', 'черновик', 'команда')        # the rest the list shows itself
    go = [tab[a['tab_id']] for a, w in zip(up, why) if not w]; stay = sorted(((w, tab[a['tab_id']]) for a, w in zip(up, why) if w), key=lambda x: order.index(x[0]) if x[0] in order else 9)
    short = lambda xs, n: ', '.join(xs[:n]) + (f' и ещё {len(xs) - n}' if len(xs) > n else '')
    names, kept = short(go, 6), short([f'{n} - {w}' for w, n in stay], 4)
    return f'сессий {len(agents)}: ' + ', '.join(words) if agents else 'сессий нет', lambda what, text: Item(text, what, f"{'Уснёт' if len(go) == 1 else 'Уснут'}: {names}" + (f'\nНе тронет: {kept}' if kept else ''), '' if go else f'Некого. Не тронет: {kept}' if kept else 'все спят')

def of_project(s, space):
    w = next(w for w in s['workspaces'] if w['workspace_id'] == space); now, idle = people(s, [a for a in s['agents'] if a['workspace_id'] == space])
    tab = {t['tab_id']: SIGNED.sub('', t['label']) for t in s['tabs']}; agent = {a['pane_id']: a for a in s['agents']}; panes = [p for p in s['panes'] if p['workspace_id'] == space]
    lost = [f"{tab[p['tab_id']]}: {', '.join(x)}" for p, x in zip(panes, each(lambda p: losses(agent.get(p['pane_id'], {}), p['pane_id']), panes)) if x]
    naps = ', '.join(tab[p['tab_id']] for p in panes if asleep(agent.get(p['pane_id'], {})))
    cost = '\n'.join([*lost, *([f'Уйдут и спящие: {naps}'] if naps else []), f"Закроется вкладок: {w['tab_count']}. «Открыть проект…» вернёт его пустым,", 'разговоры - по одному через «Вернуть старую сессию»'])
    return f"Проект {w['label']}", now, [[Item('Новая сессия', 'new'), Item('Вернуть старую сессию', 'old', 'Claude покажет список'), Item('Открыть папку', 'folder')],
        [idle('idle ' + space, 'Усыпить всех без дела')], [Item('Переименовать', 'name', name=w['label']), Item('Закрыть проект', 'shut', cost, ask=cost)]]

def of_all(s, long):
    now, idle = people(s, s['agents']); n = sum(map(asleep, s['agents'])); hidden = os.path.exists(HIDDEN)
    note = {'naps': 'Список не влез, щелчок по строке не узнать. F4 спрячет спящих - влезет', 'long': 'Список не влез: меню сессии - на её вкладке и внутри'}.get(long, now)
    return 'Все сессии', note, [[idle('idle', 'Усыпить всех без дела'), Item(f"{'Показать' if hidden else 'Спрятать'} спящих: {n}", 'naps', 'F4', '' if n else 'никто не спит')],
        [Item('Открыть проект…', 'project', 'выбрать папку')]]

def until(f, s):
    end = time.time() + s
    while not (got := f()) and time.time() < end: time.sleep(.3)
    return got

def doing(panes, kind, work, done):
    """Say in the list what is going on; the word goes with the work, or by itself should this process die."""
    say = lambda p, kind, **more: call('pane.report_metadata', pane_id=p, source=SOURCE, tokens={'doing': kind, **more}, ttl_ms=60000)
    for p in panes: say(p, kind, state=STATES[kind][1], fill=None, full=None)
    try:
        if work() is not False: until(lambda: all(map(done, panes)), 10)
    finally:
        for p in panes:
            try: say(p, None)
            except RuntimeError: pass              # closed meanwhile

def do(kind, id, what, name=''):
    """The work, after the menu is gone."""
    if what[0] == '>':                             # typed into the pane; the menu may have been open for a while
        what = what[1:]
        if what[0] == '/' and (why := typing(call('pane.get', pane_id=id)['pane'])): return herdr('notification', 'show', f'Не отправил {what}: {why}')
        return herdr('pane', 'run', id, what)
    what, *more = what.split(); s = call('session.snapshot')['snapshot']; agent = lambda p: call('pane.get', pane_id=p)['pane'].get('agent')
    def wake():
        for _ in 1, 2:                             # a session just put to sleep drops the keys of its first two seconds
            herdr('pane', 'send-keys', id, 'space')
            if until(lambda: agent(id) != 'спит', 3): return
    if what in ('one', 'restart', 'idle'):
        panes = [id] if what != 'idle' else [a['pane_id'] for a in s['agents'] if a['pane_id'] != s['focused_pane_id'] and (not more or a['workspace_id'] in more) and not asleep(a) and not sleep.spared(a)]
        run = lambda: subprocess.run([sys.executable, '-X', 'utf8', SLEEP, what, *more], env={**os.environ, 'HERDR_ACTIVE_PANE_ID': s['focused_pane_id'] if what == 'idle' else id}, creationflags=0x08000000).returncode == 0
        doing(panes, 'restarting' if what == 'restart' else 'sleeping', run, lambda p: sleep.claude(p) if what == 'restart' else agent(p) == 'спит')
    elif what == 'wake': call('pane.focus', pane_id=id); doing([id], 'waking', wake, lambda p: agent(p) == 'claude')
    elif what == 'name':
        if kind == 'space': call('workspace.rename', workspace_id=id, label=name)
        else: call('tab.rename', tab_id=call('pane.get', pane_id=id)['pane']['tab_id'], label=name)       # tree.py puts the sign back
    elif what == 'shut': call('workspace.close', workspace_id=id) if kind == 'space' else call('pane.close', pane_id=id)
    elif what == 'naps': os.remove(HIDDEN) if os.path.exists(HIDDEN) else open(HIDDEN, 'w').close()
    elif what == 'back': herdr('pane', 'send-keys', id, 'ctrl+b')
    elif what == 'paste': call('pane.send_text', pane_id=id, text='\r'.join(clipboard().splitlines()))
    elif what == 'project':
        if not (path := folder(s)): return
        same = lambda p: os.path.normcase(os.path.normpath(p['cwd'])) == os.path.normcase(os.path.normpath(path))
        if p := next((p for p in s['panes'] if p.get('cwd') and same(p)), None): call('workspace.focus', workspace_id=p['workspace_id'])
        else: herdr('workspace', 'create', '--cwd', os.path.normpath(path), '--label', os.path.basename(os.path.normpath(path)), '--focus')
    else:
        w = next(w for w in s['workspaces'] if w['workspace_id'] == id); cwd = next(p['cwd'] for p in s['panes'] if p['tab_id'] == w['active_tab_id'])
        if what == 'folder': return os.startfile(cwd)
        new = herdr('tab', 'create', '--workspace', id, '--cwd', cwd, '--focus')['root_pane']['pane_id']
        until(lambda: text(new).rstrip().endswith('>'), 30)        # the shell first turns the project's environment on
        herdr('pane', 'run', new, 'claude' if what == 'new' else 'claude --resume')

def folder(s):
    """Asks for a folder, from where the open projects lie."""
    from tkinter import filedialog
    r = tkinter.Tk(); r.withdraw(); r.attributes('-topmost', True)
    try: return filedialog.askdirectory(parent=r, title='Открыть проект', initialdir=os.path.dirname(os.path.normpath(next((p['cwd'] for p in s['panes'] if p.get('cwd')), os.path.expanduser('~')))))
    finally: r.destroy()

def show(kind=None, id='', x=None, y=None):
    U.SetProcessDpiAwarenessContext(C.c_void_p(-4)); s = sessions()[0]
    if not kind: kind, id = 'pane', s['focused_pane_id']
    build = lambda s: of_session(s, id) if kind == 'pane' else of_project(s, id) if kind == 'space' else of_all(s, id)
    price = lambda menu: [re.sub(r' \(\S+\)', '', x.ask) for g in menu[2] for x in g if x.what == 'shut']       # without the ages
    menu = build(s)
    at = (int(x), int(y)) if x is not None else None; front = U.GetAncestor(U.WindowFromPoint(C.wintypes.POINT(*at)), 2) if at else U.GetForegroundWindow()
    if got := choose(*menu, front, at):
        if got[0] == 'shut' and price(build(sessions()[0])) != price(menu): return herdr('notification', 'show', 'Не закрыл: пока меню было открыто, там что-то изменилось')
        do(kind, id, *got)

def wait():
    U.SetProcessDpiAwarenessContext(C.c_void_p(-4)); tkinter.Tk().destroy()        # its libraries are in memory from here on
    if line := sys.stdin.readline(): show(*json.loads(line))                       # empty: mouse.py is gone

if __name__ == '__main__':
    try: wait() if sys.argv[1:] == ['wait'] else show(*sys.argv[1:])
    except Exception as e:                         # without a word it would look like a dead mouse button
        open(os.path.join(STATE, 'menu.log'), 'w', encoding='utf-8').write(traceback.format_exc()); herdr('notification', 'show', f'Меню не сработало: {e}'[:200])
