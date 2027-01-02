"""The menu loaded ahead: from the click to the window, and the handing over from mouse.py and F3. Nothing is shown on the live desktop."""
from stage import *
import threading
t = start(); menu, mouse = load(); ok = lambda what, x: print('ок ' if x else 'НЕТ', what) or x or sys.exit(1)
code = f"import sys,time;sys.path[:0]=[r'{S}',r'{RUN}'];import hidden;p=hidden.go();import menu;P=p.Popup;P.watch=lambda s:(print('win',time.time(),flush=True),s.close());print('ready',flush=True);menu.wait()"
for name in ('поиск', 'kit', 'отчёт'):
    p = subprocess.Popen([PY + r'\python.exe', '-X', 'utf8', '-c', code], env=os.environ, stdin=subprocess.PIPE, stdout=subprocess.PIPE); p.stdout.readline(); time.sleep(.5)
    b = time.time(); p.stdin.write(json.dumps(['pane', ids[name], 900, 400]).encode() + b'\n'); p.stdin.close(); print(name, 'от щелчка до окна, с: %.2f' % (float(p.stdout.readline().split()[1]) - b)); p.wait(5)
LOG = S + r'\ready.log'; open(LOG, 'w').close(); f = RUN + r'\menu.py'; x = open(f, encoding='utf-8').read(); a = "if got := choose(*menu, front, at):"; assert a in x
open(f, 'w', encoding='utf-8').write(x.replace(a, f"open(r'{LOG}', 'a', encoding='utf-8').write(menu[0] + str(at) + '\\n')\n    if got := ():"))
def log(n):
    for _ in range(50):
        if len(l := open(LOG, encoding='utf-8').read().split('\n')[:-1]) >= n: break
        time.sleep(.1)
    return l
mouse.herdr_window = lambda s: 0; mouse.sys.executable = PY + r'\pythonw.exe'; mouse.menu = mouse.ready(); kids = [mouse.menu.pid]; threading.Thread(target=mouse.look, daemon=True).start(); time.sleep(1)
mouse.open_menu('pane', ids['kit'], 0, 5); ok('щелчок открыл нужное, и у края экрана', log(1) == ['kit(0, 5)']); ok('следующее уже наготове', mouse.menu.pid != kids[0] and mouse.menu.poll() is None)
mouse.open_menu('space', spaces['Orion'], 1, 1); ok('второй щелчок сразу за первым', len(log(2)) == 2)
mouse.menu.kill(); mouse.menu.wait(); mouse.open_menu('all', '', 1, 1); ok('убитое заменено', log(3)[-1].startswith('Все сессии'))
b = time.time(); subprocess.run([PY + r'\pythonw.exe', '-X', 'utf8', f], env=os.environ); print('F3 передан за %.2f с' % (time.time() - b)); ok('F3 открыл меню открытой сессии', len(log(4)) == 4 and log(4)[-1] == 'AtlasNone')
p = mouse.menu; p.stdin.close(); p.wait(5); ok('mouse.py не стало - запасное уходит само', p.returncode == 0)
