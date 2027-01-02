"""What the items do, on the stand's own sessions, and the way from a click to the menu."""
from stage import *
import threading
t = start(); menu, mouse = load(); ok = lambda what, x: print('ок ' if x else 'НЕТ', what) or x or sys.exit(1)
typed = lambda: open(S + r'\typed.log', encoding='utf-8').read() if os.path.exists(S + r'\typed.log') else ''
open(S + r'\typed.log', 'w').close(); notes = []; menu.sleep.herdr  # the guard's refusals are seen by what was not typed
def began(t): menu.SINCE = S + r'\since.json'; json.dump({ids['ui']: [['', True], t]}, open(menu.SINCE, 'w'))
began(time.time()); ok('команда прежнего хода: «в фон» не предлагает', 'back' not in [i.what for g in menu.of_session(mouse.snapshot(), ids['ui'])[2] for i in g]); began(N)
def item(name, what): return next(i for g in menu.of_session(mouse.snapshot(), ids[name])[2] for i in g if i.what.startswith(what))
def until(f, s=12):
    end = time.time() + s
    while time.time() < end:
        if f(): return True
        time.sleep(.3)
ok('запасная консоль Claude не мешает сну', not item('поиск', 'one').off and not item('поиск', 'one').ask)
ok('фоновая команда названа, со временем', 'train.py' in item('kit', 'one').ask and '5ч' in item('kit', 'one').ask)
ok('сессию без разговора не усыпляет: будить было бы нечего', item('atlas-ui', 'one').off == 'разговор ещё не начат')
S_ = menu.sleep; real = S_.herdr, S_.sleep, S_.spared, S_.claude; asked, slept = [], []
def fake(*a):
    if a[:2] != ('agent', 'list'): return {}
    asked.append(1); return {'agents': [dict(agent='claude', pane_id=f'p{i}', workspace_id='w', agent_status='working' if i == 2 and len(slept) else 'idle', focused=i == 3 and bool(slept)) for i in range(5)]}
S_.herdr, S_.spared, S_.sleep = fake, lambda a: 'работает' if a['agent_status'] == 'working' else None, lambda a, *_: slept.append(a['pane_id']) or True
S_.main('p0', 'idle'); S_.herdr, S_.sleep, S_.spared, S_.claude = real; ok('групповой сон: занявшуюся и открытую за это время не трогает', slept == ['p1', 'p4'])
menu.clipboard = lambda: 'echo из буфера'
def shut(name): return next(i for g in menu.of_project(mouse.snapshot(), spaces[name])[2] for i in g if i.what == 'shut').ask
x = shut('Misc'); print(x); ok('закрыть проект: команда с возрастом, черновик, занятая консоль', all(w in x for w in ('kit: остановится команда python train.py --epochs 40 (5ч)', 'отчёт: пропадёт недописанный текст', 'сервер: остановится команда python train.py')) and 'поиск' not in x)
x = shut('Orion'); print(x); ok('и агенты, и работа вместе с её командой', 'Orion: остановится работа своих агентов (9м)' in x and 'ui: прервётся работа, остановится команда python train.py' in x); ok('и вопрос', 'анализ: вопрос к тебе' in shut('Atlas'))
ok('убрать сессию: те же потери теми же словами', 'Пропадёт недописанный текст' in item('отчёт', 'shut').ask and 'Прервётся работа, остановится команда' in item('ui', 'shut').ask and 'Остановится команда python train.py' in item('сервер', 'shut').ask)
for head, now, *_ in (menu.of_all(mouse.snapshot(), ''), menu.of_project(mouse.snapshot(), spaces['Atlas'])): n = list(map(int, re.findall(r'\d+', now))); ok(f'счёт сходится: {now}', n[0] == sum(n[1:]))
m = [i.what for g in menu.of_session(mouse.snapshot(), ids['ui'])[2] for i in g]; ok('«в фон» последним, остальные на своих местах', m[-1] == 'back' and [w.split()[0] for w in m[:-1]] == [i.what.split()[0] for g in menu.of_session(mouse.snapshot(), ids['kit'])[2] for i in g]); ok('и назвал команду', 'train.py' in item('ui', 'back').note)
ok('у ждущей своих агентов его нет', 'back' not in [i.what for g in menu.of_session(mouse.snapshot(), ids['Orion'])[2] for i in g]); ok('/close: цена при свободном окне', item('поиск', '>/close').ask and not item('atlas-ui', '>/clear').ask)
ok('черновик закрывает все три команды', all(item('отчёт', w).off for w in ('>/close', 'one', 'restart')))
ok('работающую не усыпить, но можно увести команду', item('ui', 'one').off and item('ui', 'back'))
herdr('pane', 'run', ids['анализ'], '?'); time.sleep(1.5); herdr('pane', 'report-agent', ids['анализ'], '--source', 'user:probe', '--agent', 'claude', '--state', 'blocked'); time.sleep(1); print([a['agent_status'] for a in mouse.snapshot()['agents'] if a['pane_id'] == ids['анализ']]); ok('открытый вопрос: ни закрыть, ни усыпить', until(lambda: item('анализ', 'one').off and item('анализ', '>/close').off, 4))
menu.do('pane', ids['анализ'], '>/close'); menu.do('pane', ids['отчёт'], '>/close'); menu.do('pane', ids['отчёт'], 'one'); time.sleep(1); ok('сторож повторно проверяет перед отправкой', typed() == '')
row = lambda n: (t.screen.display[y][:45] if (y := t.find(n, 46, 20)) else '').replace('\u2800', ' ')
ok('отказ: «засыпает» не осталось', until(lambda: 'черновик' not in row('отчёт') and 'твой ход' in row('отчёт'), 4))
mouse.call('pane.report_metadata', pane_id=ids['отчёт'], source='plugin:local.tree', tokens={'doing': 'sleeping'}, ttl_ms=3000); ok('слово видно', until(lambda: 'засыпает' in row('отчёт'), 3)); ok('и само уходит, если исполнитель погиб', until(lambda: 'твой ход' in row('отчёт'), 6))
menu.do('pane', ids['atlas-ui'], '>/clear'); ok('/clear дошёл', until(lambda: 'atlas-ui: /clear' in typed()))
menu.do('pane', ids['kit'], 'one'); ok('без согласия команду не останавливает', 'kit:' not in typed())
menu.do('pane', ids['kit'], 'one force'); ok('с согласием: /exit, ответ Claude, сон', until(lambda: 'kit: <enter>' in typed() and os.path.exists(HOME + r'\nap.log')))
n = lambda: open(HOME + r'\nap.log').read().count('nap'); before = n(); menu.do('space', spaces['Atlas'], 'idle ' + spaces['Atlas']); ok('усыпить свободные проекта не трогает чужих и открытую', 'поиск' not in typed() and 'Atlas: /exit' not in typed())
ok('пункт «все свободные» называет, кого', menu.of_all(mouse.snapshot(), '')[2][0][0].note.splitlines()[0] == 'Уснёт: поиск'); menu.do('all', '', 'idle'); ok('усыпляет ровно их', until(lambda: n() == before + 1) and 'поиск: /exit' in typed())
seen = []; th = threading.Thread(target=menu.do, args=('pane', ids['поиск'], 'wake')); th.start(); until(lambda: seen.append(row('поиск')) or not th.is_alive(), 12)
ok('разбудить: слово в списке', any('просыпается' in x for x in seen)); ok('и сессия открыта', mouse.snapshot()['focused_pane_id'] == ids['поиск']); ok('проснулась', until(lambda: 'твой ход' in row('поиск'), 5))
seen = []; th = threading.Thread(target=menu.do, args=('pane', ids['поиск'], 'restart')); th.start(); until(lambda: seen.append(row('поиск')) or not th.is_alive(), 12); ok('перезапуск: слово есть и ушло', any('перезапускается' in x for x in seen) and until(lambda: 'твой ход' in row('поиск'), 5)); focus('Atlas')
menu.do('pane', ids['ui'], 'name', 'ui-новая'); ok('имя сессии, знак вернулся', until(lambda: '◐ ui-новая' in [x['label'] for x in mouse.snapshot()['tabs']]))
menu.do('space', spaces['Orion'], 'name', 'Орион'); ok('имя проекта', 'Орион' in [w['label'] for w in mouse.snapshot()['workspaces']])
menu.do('all', '', 'naps'); ok('спящие спрятаны', until(lambda: t.find('дизайн', 46) is None, 5)); rows = [w[1] for w in mouse.panel(mouse.snapshot())]; ok('и места в списке сдвинулись за ними', ids['дизайн'] not in rows and ids['ui'] in rows); menu.do('all', '', 'naps')
menu.do('pane', ids['игра'], 'shut'); ok('убрана из списка', until(lambda: ids['игра'] not in [p['pane_id'] for p in mouse.snapshot()['panes']]))
ok('последняя в проекте: предупреждает о проекте', 'проект' in item('дизайн', 'shut').ask)
menu.do('space', spaces['Vega'], 'shut'); ok('проект закрыт', until(lambda: spaces['Vega'] not in [w['workspace_id'] for w in mouse.snapshot()['workspaces']]))
menu.folder = lambda s: HOME + r'\проект'; os.makedirs(HOME + r'\проект'); menu.do('all', '', 'project'); s = mouse.snapshot(); w = next((w for w in s['workspaces'] if w['label'] == 'проект'), {}); ok('открыть проект', w.get('focused')); p = s['focused_pane_id']; time.sleep(2)
menu.do('all', '', 'project'); ok('второй раз - тот же, не копия', [w['label'] for w in mouse.snapshot()['workspaces']].count('проект') == 1)
m = menu.of_session(mouse.snapshot(), p); ok('пустая консоль: «Вставить» первым', m[2][0][0].what == 'paste' and not m[2][0][0].off and not m[2][0][1].off); menu.do('pane', p, 'paste'); ok('вставилось, не выполнилось', until(lambda: menu.text(p).rstrip().endswith('>echo из буфера'), 4))
menu.clipboard = lambda: 'a\nb'; ok('много строк - с ценой', '2' in menu.of_session(mouse.snapshot(), p)[2][0][0].ask); ok('последняя в проекте: обратный путь назван', 'Открыть проект' in next(i for g in menu.of_session(mouse.snapshot(), p)[2] for i in g if i.what == 'shut').ask); menu.do('space', w['workspace_id'], 'shut')
s = mouse.snapshot(); s['layouts'] = [{**l, 'area': {**l['area'], 'height': 27}} for l in s['layouts']]; ok('список не влез из-за спящих', ('all', 'naps') in mouse.panel(s) and 'F4' in menu.of_all(s, 'naps')[1]); s['listed'] = s['listed'] * 2; ok('не влез и без них', ('all', 'long') in mouse.panel(s))
# the click: a stand-in for Windows, the hook is never set
import ctypes; seen = []; mouse.herdr_window = lambda s: 1; mouse.under = lambda at=None: 1; mouse.grid = lambda h, s: (0, 0, 10, 20, 46); mouse.open_menu = lambda *a: seen.append(a[:2]); mouse.U.CallNextHookEx = lambda *a: 'мимо'
focus('Atlas'); mouse.threading.Thread(target=mouse.look, daemon=True).start(); time.sleep(1.5)
def rc(c, r):
    m = mouse.Mouse(pt=mouse.W.POINT(c * 10 + 5, r * 20 + 10)); d, u = (mouse.on_mouse(0, k, ctypes.addressof(m)) for k in (mouse.DOWN, mouse.UP)); time.sleep(.4); return (d, u), seen[-1:] and seen.pop()
y = t.find('анализ', 46); ok('щелчок по строке списка', rc(10, y) == ((1, 1), ('pane', ids['анализ'])))
ok('по заголовку проекта в списке', rc(3, t.find('Misc', 46, 20)) == ((1, 1), ('space', spaces['Misc'])))
ok('по строке проекта', rc(3, t.find('Atlas', 46)) == ((1, 1), ('space', spaces['Atlas']))); ok('по пустому месту', rc(20, 51) == ((1, 1), ('all', '')))
x = t.screen.display[0].index('atlas-ui'); ok('по вкладке', rc(x, 0) == ((1, 1), ('pane', ids['atlas-ui']))); ok('по пустому в строке вкладок', rc(180, 0) == ((1, 1), ('space', spaces['Atlas'])))
ok('внутри, над строкой ввода', rc(100, 6) == ((1, 1), ('pane', ids['Atlas']))); y = t.find('❯', 60); ok('по строке ввода - в Claude, меню нет', rc(100, y) == (('мимо', 'мимо'), []))
focus('ui'); ok('вкладка сменилась - меню новой', rc(100, 6)[1] == ('pane', ids['ui']))
herdr('tab', 'rename', next(x['tab_id'] for x in mouse.snapshot()['tabs'] if x['workspace_id'] == spaces['Atlas']), 'о' * 150); focus('Atlas'); time.sleep(1.5); ok('вкладки не помещаются - остаётся меню Herdr', rc(60, 0) == (('мимо', 'мимо'), []))
