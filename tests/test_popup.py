"""The menu window by itself: highlight, closing, refusals, the second press, keys, the name, the place on the screen."""
import os, sys, time, ctypes, types; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tree')); sys.stdout.reconfigure(encoding='utf-8')
import hidden; popup = hidden.go(); I = popup.Item; ok = lambda what, x: print('ок ' if x else 'НЕТ', what) or x or sys.exit(1)
M = ('kit', 'твой ход', [[I('Закрыть', 'close'), I('Усыпить', 'one', off='сейчас работает'), I('Перезапустить Claude', 'restart force', ask='Остановится команда')], [I('Имя', 'name', name='kit')]])
def up(at=(600, 500)):
    hidden.mouse.update(down=False, at=(5000, 5000), keys=()); hidden.front[0] = 7; p = popup.Popup(*M, 1, at); run(p, .1); return p
def run(p, s=.15):
    end = time.time() + s
    while time.time() < end and p.result is None:
        try: p.root.update()
        except Exception: return
        time.sleep(.01)
def click(p, i): p.c.event_generate('<ButtonRelease-1>', x=50, y=p.tops[i] + 20); run(p, .05)
def move(p, i): p.c.event_generate('<Motion>', x=50, y=p.tops[i] + 20); run(p, .05)
def words(p): return [p.c.itemcget(i, 'text') for i in p.c.find_all() if p.c.type(i) == 'text']
p = up(); move(p, 0); ok('подсветка под мышью', p.lit == 0); move(p, 1); ok('недоступный не подсвечивается', p.lit is None); click(p, 1); ok('недоступный не срабатывает, меню открыто', p.result is None)
move(p, 0); p.c.event_generate('<Leave>'); run(p, .05); ok('мышь ушла - подсветки нет', p.lit is None); click(p, 0); ok('щелчок выбирает', p.result == ('close', ''))
p = up(); click(p, 2); ok('дорогой: первый щелчок только спрашивает', p.result is None and p.armed == 2); ok('и называет действие', 'Перезапустить? Нажми ещё раз' in words(p)); click(p, 2); ok('двойной щелчок не считается вторым', p.result is None)
move(p, 0); ok('ушёл на другой - вопрос снят', p.armed is None); click(p, 2); time.sleep(.45); click(p, 2); ok('второе нажатие выполняет', p.result == ('restart force', ''))
p = up(); hidden.mouse['down'] = True; run(p); ok('нажатие мимо закрывает без выбора', p.result == ())
p = up(); hidden.mouse.update(down=True, at=(p.root.winfo_rootx() + 20, p.root.winfo_rooty() + 20)); run(p); ok('нажатие на само меню не закрывает', p.result is None); p.close()
p = up(); hidden.front[0] = 8; run(p); ok('другое окно впереди - закрывается', p.result == ())
# typing
for k in (0x31, popup.ENTER, popup.DOWN, 0x41):
    p = up(); move(p, 0); ok('мышью: держит только Esc, цифр на кнопках нет', p.keys == {popup.ESC} and '1' not in words(p)); hidden.mouse['keys'] = (k,); run(p); ok(f'мышью: клавиша {k:#x} закрывает и ничего не выполняет', p.result == ())
p = up(); click(p, 2); hidden.mouse['keys'] = (0x33,); run(p); ok('мышью: и на взведённой кнопке тоже', p.result == ())
hidden.mouse['keys'] = (0x41,); hidden.front[0] = 7; p = popup.Popup(*M, 1, (600, 500)); run(p); ok('клавиша, зажатая до меню, не закрывает', p.result is None); p.got.put(popup.ESC); run(p); ok('Esc закрывает', p.result == ())
p = up(None); ok('F3: цифры видны', '1' in words(p)); hidden.mouse['keys'] = (0x31,); run(p); ok('F3: свои клавиши идут через перехват, не закрывают', p.result is None); hidden.mouse['keys'] = (0x41,); run(p); ok('F3: прочая клавиша закрывает', p.result == ())
p = up(None); p.got.put(popup.ENTER); run(p, .1); ok('Enter без стрелок ничего не делает', p.result is None); move(p, 0); p.got.put(popup.ENTER); run(p, .1); ok('и под мышью тоже', p.result is None)
p.got.put(popup.DOWN); run(p, .1); ok('стрелка минует недоступный', p.lit == 2); p.got.put(popup.UP); p.got.put(popup.ENTER); run(p); ok('стрелка и Enter', p.result == ('close', ''))
p = up(None); p.got.put(0x32); p.got.put(0x39); run(p, .1); ok('цифры недоступного и лишняя - ничего', p.result is None); p.got.put(0x31); run(p); ok('цифра выбирает', p.result == ('close', ''))
# the name
p = up(); click(p, 3); ok('фокус не дали - имя не спрашивает, закрывается', p.result == ())
def name(new, leave):
    p = up(); p.hwnd = 7; click(p, 3); assert p.entry.get() == 'kit'; hidden.mouse['keys'] = (0x41,); run(p, .1); assert p.result is None
    p.entry.delete(0, 'end'); p.entry.insert(0, new); leave(p); run(p); return p.result
enter = lambda p: (p.entry.focus_force(), p.entry.event_generate('<Return>')); past = lambda p: hidden.mouse.update(down=True); ok('новое имя по Enter', name('кит 2', enter) == ('name', 'кит 2'))
ok('щелчок мимо сохраняет имя', name('кит 3', past) == ('name', 'кит 3')); ok('щелчок по другой кнопке - тоже', name('кит 4', lambda p: (time.sleep(.45), click(p, 0))) == ('name', 'кит 4')); ok('ушёл в другое окно - тоже', name('кит 5', lambda p: hidden.front.__setitem__(0, 9)) == ('name', 'кит 5'))
ok('пустое или прежнее не сохраняет', name(' ', past) == () and name('kit', past) == () and name('', enter) == ()); ok('Esc отменяет', name('кит 6', lambda p: (p.entry.focus_force(), p.entry.event_generate('<Escape>'))) == ())
w, h = popup.U.GetSystemMetrics(0), popup.U.GetSystemMetrics(1)
for at in ((5, 5), (w - 5, h - 5), (w // 2, h - 5), (w - 5, 5)):
    p = up(at); x0, y0 = p.place(at, 1); ok(f'у края {at}: целиком на экране, не под курсором', 0 <= x0 <= w - p.w and 0 <= y0 <= h - p.h and not (x0 <= at[0] < x0 + p.w)); p.close()
a = up(); b = popup.Popup(*M, 1, (900, 300)); run(a, .3); run(b, .05)
try: a.root.winfo_exists(); gone = False
except Exception: gone = True
ok('новое меню закрывает прежнее', gone and b.result is None); ok('окно не берёт фокус', popup.U.GetWindowLongW(b.hwnd, -20) & 0x08000000); b.close()
import tkinter; host = tkinter.Tk(); host.overrideredirect(True); host.geometry('1600x1200+400+300'); host.update(); hidden.front[0] = 7; hidden.mouse['keys'] = ()
p = popup.Popup(*M, popup.U.GetParent(host.winfo_id())); p.root.update(); ok('клавишей - посередине окна', abs(p.root.winfo_rootx() + p.w // 2 - 1200) < 3 and abs(p.root.winfo_rooty() + p.h // 2 - 900) < 3); p.close()

ok('правый щелчок по другой строке имя сохраняет', name('кит 6', lambda p: p.leave()) == ('name', 'кит 6'))
