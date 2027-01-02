"""Pictures of every menu over the realistic screen of the stand, at the place of its click."""
from stage import *
import hidden
os.makedirs(S + r'\shots', exist_ok=True); t = start(); menu, mouse = load(); popup = hidden.go(); CW, CH = 14, 28
menu.clipboard = lambda: 'текст'; menu.SINCE = S + r'\since.json'; json.dump({ids['ui']: [['', True], N]}, open(menu.SINCE, 'w'))        # the stand's command began before the list saw the turn
def picture(file, cell, what, over=None, then=None, key=False):
    s = mouse.snapshot(); kind, id = what; began = time.time()
    m = menu.of_session(s, id) if kind == 'pane' else menu.of_project(s, id) if kind == 'space' else menu.of_all(s, id); took = time.time() - began
    x, y = cell[0] * CW + 7, cell[1] * CH + 14; p = popup.Popup(*m, 1, None if key else (x, y)); p.root.update(); hidden.mouse['keys'] = ()
    if over is not None: p.hover(over, key)
    if then: then(p)
    h = hidden.U.GetParent(p.root.winfo_id())
    for _ in range(20):
        p.root.update(); time.sleep(.05); im = hidden.shot(h)
        if len(im.getcolors(1 << 20)) > 9: break
    t.png(S + rf'\shots\{file}.png'); full = Image.open(S + rf'\shots\{file}.png')
    x0, y0 = ((full.width - im.width) // 2, (full.height - im.height) // 2) if key else (x + p.px(6), min(max(0, y - p.px(16)), full.height - im.height)); full.paste(im, (x0, y0)); d = ImageDraw.Draw(full)
    if p.lit is not None and not key: x, y = x0 + im.width - 60, y0 + p.tops[p.lit] + 18        # the pointer lies on what it lights
    if not key: d.polygon([(x, y), (x, y + 24), (x + 6, y + 18), (x + 15, y + 17)], fill='white', outline='black')
    full.save(S + rf'\shots\{file}.png'); print(f'{file}: содержание за {took:.2f} с;', m[0], '|', m[1]); p.close()
row = lambda name: next(y for y, w in enumerate(mouse.panel(mouse.snapshot())) if w[1] == name)
pane = lambda n: ('pane', ids[n]); at = lambda n: (12, row(ids[n])); arm = lambda i: lambda p: p.press(i)
picture('01-внутри-свободной', (90, 8), pane('Atlas'), 0)
picture('03-в-списке-свободная', at('поиск'), pane('поиск'), 0)
picture('04-в-списке-закрыта-ритуалом', at('atlas-ui'), pane('atlas-ui'), 2)
picture('05-спящая', at('дизайн'), pane('дизайн'), 0)
picture('06-недоступно-черновик', at('отчёт'), pane('отчёт'), 3)
picture('07-идёт-команда-первый-щелчок', at('kit'), pane('kit'), 0, arm(0))
picture('08-ждёт-своих-агентов', at('Orion'), pane('Orion'), 0)
picture('09-проект', (8, row(spaces['Atlas'])), ('space', spaces['Atlas']), 0)
picture('10-закрыть-проект', (8, row(spaces['Misc'])), ('space', spaces['Misc']), None, arm(5))
picture('11-пустое-место', (20, 47), ('all', ''), 0)
picture('12-переименовать', at('поиск'), pane('поиск'), None, lambda p: (setattr(p, 'hwnd', 0), p.press(3)))
picture('13-вкладка', (75, 0), pane('atlas-ui'), 2)
picture('14-хендофф-рано-первый-щелчок', at('поиск'), pane('поиск'), None, arm(2))
picture('15-клавишей-F3', (0, 0), pane('Atlas'), 1, key=True)
n = herdr('tab', 'create', '--workspace', spaces['Misc'], '--cwd', S, '--focus')['root_pane']['pane_id']; time.sleep(2); picture('16-консоль-без-Claude', (100, 9), ('pane', n), 0); herdr('pane', 'close', n)
focus('ui'); time.sleep(2); picture('02-внутри-работающей', (100, 9), pane('ui'), 5)
import threading; threading.Thread(target=menu.do, args=('pane', ids['поиск'], 'one')).start()
for _ in range(40):
    time.sleep(.05)
    if 'засыпает' in t.side(46): break
t.png(S + r'\shots\17-список-засыпает.png')
time.sleep(8)
