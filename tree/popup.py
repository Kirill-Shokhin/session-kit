"""A menu window at the mouse, drawn by us: Herdr can show a popup only in the middle of its screen.
It never takes the keyboard from the terminal (only a new name to type does), so nothing has to be given back.
Opened by the mouse it holds only Esc, opened by a key also digits, arrows and Enter: typing must never run an item.
Any other key, a press anywhere else or another window in front closes it and goes where it was meant."""
import ctypes as C, queue, threading, time, tkinter as tk
from ctypes import wintypes as W
from tkinter.font import Font
from typing import NamedTuple
U = C.WinDLL('user32'); TITLE = 'herdr-menu'
for f in (U.GetForegroundWindow, U.FindWindowW, U.GetParent, U.MonitorFromPoint): f.restype = W.HWND
U.FindWindowW.argtypes = [W.LPCWSTR, W.LPCWSTR]; U.GetParent.argtypes = U.GetDpiForWindow.argtypes = U.SetForegroundWindow.argtypes = [W.HWND]
U.PostMessageW.argtypes = [W.HWND, W.UINT, W.WPARAM, W.LPARAM]; U.MonitorFromPoint.argtypes = [W.POINT, W.DWORD]; U.GetMonitorInfoW.argtypes = [W.HWND, C.c_void_p]
U.GetWindowLongW.argtypes = [W.HWND, C.c_int]; U.SetWindowLongW.argtypes = [W.HWND, C.c_int, C.c_long]
ESC, ENTER, UP, DOWN = 0x1B, 0x0D, 0x26, 0x28
PASSIVE = {*range(0x10, 0x13), *range(0xA0, 0xB8), 0x5B, 0x5C, 0xFF}       # Shift, Ctrl, Alt, Win, sound: not typing yet
BACK, EDGE, LIT, RED, WHITE, TEXT, NOTE, OFF, DIM, DARK, CALL = '#1e1e2e', '#6c7086', '#45475a', '#f38ba8', '#ffffff', '#cdd6f4', '#a6adc8', '#9399b2', '#7f849c', '#11111b', '#cba6f7'

class Item(NamedTuple):
    text: str
    what: str                                      # what the caller gets back
    note: str = ''
    off: str = ''                                  # why it cannot be run now
    ask: str = ''                                  # what it would cost: runs by the second press
    name: str | None = None                        # the text to edit: runs with what is typed
    call: bool = False                             # what the state of the thing asks for

def pressed(): return any([U.GetAsyncKeyState(b) & 0x8001 for b in (1, 2, 4)])      # held now or since the last look
def typed(): return {k for k in range(8, 256) if k not in PASSIVE and U.GetAsyncKeyState(k) & 0x8001}
def pointer(): p = W.POINT(); U.GetCursorPos(C.byref(p)); return p.x, p.y

def hotkeys(keys, got, stop):
    """These keys come here and nowhere else while the menu is open."""
    mine = set(); msg = W.MSG()
    while not stop.is_set():
        mine |= {k for k in keys - mine if U.RegisterHotKey(None, k, 0 if k in (UP, DOWN) else 0x4000, k)}        # held down it is one press, but for the arrows; the menu before this one may still be letting go
        while U.PeekMessageW(C.byref(msg), None, 0x312, 0x312, 1): got.put(msg.wParam)
        time.sleep(.02)
    for k in mine: U.UnregisterHotKey(None, k)

class Popup:
    """`front`: the window it belongs to. `at`: the click, None for a key: then the middle of `front`."""
    def __init__(self, head, state, groups, front, at=None):
        if old := U.FindWindowW(None, TITLE): U.PostMessageW(old, 0x10, 0, 0)
        self.items = [x for g in groups for x in g]; self.lit = self.armed = self.result = None; self.keyed = False; self.since = 0; self.back = self.entry = None
        self.keys = {ESC} if at else {ESC, ENTER, UP, DOWN, *range(0x31, 0x3A)}; self.left = 14 if at else 34       # digits are shown where they work
        k = U.GetDpiForWindow(front) / 96 if front else 1; self.px = px = lambda n: round(n * k)
        self.root = r = tk.Tk(); r.withdraw(); r.title(TITLE); r.overrideredirect(True); r.attributes('-topmost', True); r.protocol('WM_DELETE_WINDOW', self.leave)
        self.big, self.bold, self.small = Font(family='Segoe UI', size=-px(15)), Font(family='Segoe UI Semibold', size=-px(15)), Font(family='Segoe UI', size=-px(12))
        self.notes = [[self.wrap(t) for t in (x.off or x.note, x.ask)] for x in self.items]; side = px(self.left + 20)
        self.w = max(px(260), *(self.bold.measure(x.text + ('' if x.name is None and not x.ask else '? Нажми ещё раз')) + side for x in self.items),
                     *(self.small.measure(t) + side for n in self.notes for t in sum(n, [])), self.bold.measure(head) + px(28), self.small.measure(state) + px(28))
        self.head, self.state, y = head, state, px(50); self.tall = [px(42) + px(16) * max(0, *(len(t) - 1 for t in n)) for n in self.notes]; self.tops, self.rules = [], []
        for g in groups:
            self.rules.append(y); y += px(4)
            for _ in g: self.tops.append(y); y += self.tall[len(self.tops) - 1]
            y += px(4)
        self.h = y = y + px(4); self.c = tk.Canvas(r, width=self.w, height=y, bg=BACK, highlightthickness=0); self.c.pack()
        self.c.bind('<Motion>', lambda e: self.hover(self.under(e.y))); self.c.bind('<Leave>', lambda e: self.hover(None))
        self.c.bind('<ButtonRelease-1>', lambda e: self.press(self.under(e.y)))
        self.draw(); r.geometry('+%d+%d' % self.place(at, front)); r.update_idletasks()
        self.hwnd = h = U.GetParent(r.winfo_id()); U.SetWindowLongW(h, -20, U.GetWindowLongW(h, -20) | 0x08000000)       # never activated
        self.front = U.GetForegroundWindow(); self.got, self.stop = queue.Queue(), threading.Event(); self.held = True; pressed(); self.down = typed()
        r.deiconify(); threading.Thread(target=hotkeys, args=(self.keys, self.got, self.stop), daemon=True).start(); self.timer = r.after(30, self.watch)

    def place(self, at, front):
        """Beside the click, its head at the pointer: a second click by habit hits nothing. Whole on the same monitor."""
        box = W.RECT()
        if not at: U.GetWindowRect(W.HWND(front), C.byref(box)); x, y = (box.left + box.right - self.w) // 2, (box.top + box.bottom - self.h) // 2
        else: x, y = at[0] + self.px(6), at[1] - self.px(16)
        info = (W.DWORD * 10)(40); U.GetMonitorInfoW(U.MonitorFromPoint(W.POINT(x, y), 2), info); l = C.cast(C.byref(info, 20), C.POINTER(W.RECT)).contents      # the work area
        if at and x + self.w > l.right: x = at[0] - self.px(6) - self.w
        return max(l.left, x), max(l.top, min(y, l.bottom - self.h))

    def wrap(self, text):
        lines = []
        for part in text.splitlines():
            lines.append('')
            for w in part.split(' '):
                if lines[-1] and self.small.measure(f'{lines[-1]} {w}') > self.px(440): lines.append(w)
                else: lines[-1] = f'{lines[-1]} {w}'.lstrip()
        return lines

    def under(self, y): return next((i for i, (t, h) in enumerate(zip(self.tops, self.tall)) if t <= y < t + h), None)

    def draw(self):
        c, px = self.c, self.px; c.delete('all'); put = lambda x, y, text, fill, font, a='w': c.create_text(x, y, text=text, fill=fill, font=font, anchor=a)
        put(px(14), px(17), self.head, WHITE, self.bold); put(px(14), px(36), self.state, NOTE, self.small)
        for y in self.rules: c.create_line(0, y, self.w, y, fill=LIT)
        for i, (x, y) in enumerate(zip(self.items, self.tops)):
            armed = i == self.armed; text, note = (x.text.split()[0] + '? Нажми ещё раз' if armed else x.text), self.notes[i][armed]
            if i == self.lit: c.create_rectangle(0, y, self.w, y + self.tall[i], fill=RED if armed else LIT, width=0)
            on = DARK if armed else OFF if x.off else CALL if x.call else TEXT; top = y + px(13) if note else y + self.tall[i] // 2
            if self.left > 14: put(px(14), top, str(i + 1), on if i == self.lit else DIM, self.small)
            put(px(self.left), top, text, on, self.bold if armed or x.call else self.big)
            for n, line in enumerate(note): put(px(self.left), y + px(31) + n * px(16), line, DARK if armed else DIM if x.off else NOTE, self.small)
        c.create_rectangle(0, 0, self.w - 1, self.h - 1, outline=EDGE)

    def hover(self, i, keyed=False):
        if self.entry: return
        if i is not None and self.items[i].off: i = None
        if i != self.lit: self.armed = None
        self.lit, self.keyed = i, keyed; self.draw()

    def press(self, i):
        if self.entry: return time.time() - self.since > .4 and self.leave()
        if i is None or self.items[i].off: return
        x = self.items[i]
        if x.name is not None: return self.edit(i)
        if x.ask and self.armed != i: self.hover(i, self.keyed); self.armed, self.since = i, time.time(); return self.draw()
        if x.ask and time.time() - self.since < .4: return          # a double click is one press
        self.close((x.what, ''))

    def edit(self, i):
        self.stop.set(); self.hover(i); self.editing = x = self.items[i]; e = self.entry = tk.Entry(self.c, font=self.big, bg=DARK, fg=WHITE, insertbackground=WHITE, relief='flat')
        self.c.create_window(self.px(self.left), self.tops[i] + self.tall[i] // 2, window=e, anchor='w', width=self.w - self.px(self.left + 14), height=self.px(32))
        e.insert(0, x.name); e.select_range(0, 'end'); e.icursor('end')
        e.bind('<Control-KeyPress>', lambda v: v.keycode == 86 and v.keysym not in 'vV' and e.event_generate('<<Paste>>'))       # a Russian layout
        e.bind('<Escape>', lambda _: self.close()); e.bind('<Return>', lambda _: self.leave())
        self.root.after_cancel(self.timer); self.since = time.time(); self.root.update(); self.root.focus_force(); e.focus_force(); self.root.update()
        if U.GetForegroundWindow() != self.hwnd: self.close()       # the name would be typed into the session
        else: self.back, self.front = self.front, self.hwnd; self.timer = self.root.after(30, self.watch)

    def leave(self):
        """Left without Esc: a name that was typed is kept."""
        name = self.entry.get().strip() if self.entry else ''; self.close((self.editing.what, name) if name and name != self.editing.name else None)

    def key(self, k):
        can = [i for i, x in enumerate(self.items) if not x.off]; n = self.lit
        if k == ESC: self.close()
        elif k == ENTER: self.keyed and self.press(n)               # Enter is for the arrows: the mouse may just lie here
        elif k == DOWN: self.hover(next((i for i in can if n is None or i > n), can[0]), True)
        elif k == UP: self.hover(next((i for i in can[::-1] if n is None or i < n), can[-1]), True)
        elif k - 0x31 < len(self.items): self.press(k - 0x31)

    def watch(self):
        before, self.held = self.held, pressed(); x, y = pointer(); l, t = self.root.winfo_rootx(), self.root.winfo_rooty()
        if self.held and not before and not (l <= x < l + self.w and t <= y < t + self.h) or U.GetForegroundWindow() != self.front: return self.leave()
        was, self.down = self.down, typed()
        if not self.entry and self.down - was - self.keys: return self.close()
        while not self.got.empty() and not self.stop.is_set(): self.key(self.got.get())
        if self.result is None: self.timer = self.root.after(30, self.watch)

    def close(self, result=None): self.result = result or (); self.stop.set(); self.root.after_cancel(self.timer); self.root.destroy(); self.back and U.SetForegroundWindow(self.back)

def choose(*a, **k):
    """(what, typed name) of the chosen item, or nothing."""
    p = Popup(*a, **k); p.root.mainloop(); p.stop.set(); return p.result
