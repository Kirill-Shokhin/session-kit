"""Right click by place: on the prompt it goes on to Claude, which pastes; anywhere else it opens the menu of what is
there (menu.py): a session, a project or all of them. Herdr's own menu takes no entries of others and is left only on
a tab bar that does not fit. The mouse is watched only while it is over Herdr's window, so games never meet it.
mouse.py - the one watcher, started and ended with Herdr; mouse.py check - print what it sees."""
import ctypes as C, glob, json, msvcrt, os, queue, subprocess, sys, threading, time
from ctypes import wintypes as W
from tree import call, read, sessions, asleep, STATE, HIDDEN, TURN
U, K = C.WinDLL('user32', use_last_error=True), C.WinDLL('kernel32')
LRESULT = C.c_ssize_t; PROC = C.WINFUNCTYPE(LRESULT, C.c_int, W.WPARAM, W.LPARAM)
U.CallNextHookEx.restype = LRESULT; U.CallNextHookEx.argtypes = [W.HHOOK, C.c_int, W.WPARAM, W.LPARAM]
U.SetWindowsHookExW.restype = W.HHOOK; U.SetWindowsHookExW.argtypes = [C.c_int, PROC, W.HINSTANCE, W.DWORD]
U.UnhookWindowsHookEx.argtypes = [W.HHOOK]; K.GetModuleHandleW.restype = W.HMODULE; K.CreateEventW.restype = W.HANDLE; K.WaitForSingleObject.argtypes = [W.HANDLE, W.DWORD]
U.FindWindowExW.restype = W.HWND; U.FindWindowExW.argtypes = [W.HWND, W.HWND, W.LPCWSTR, W.LPCWSTR]
U.SetProcessDpiAwarenessContext.argtypes = [C.c_void_p]; U.WindowFromPoint.restype = W.HWND; U.WindowFromPoint.argtypes = [W.POINT]
U.GetAncestor.restype = W.HWND; U.GetAncestor.argtypes = [W.HWND, W.UINT]
PANEL = 46                                         # columns: sidebar_width of config.toml
DOWN, UP = 0x204, 0x205; HERE = os.path.dirname(os.path.abspath(__file__))
class Mouse(C.Structure): _fields_ = [('pt', W.POINT), ('data', W.DWORD), ('flags', W.DWORD), ('time', W.DWORD), ('extra', C.c_void_p)]

def text(h, get):
    b = C.create_unicode_buffer(300); get(h, b, 300); return b.value

def under(at=None):
    """The window under the point, under the mouse by default."""
    if at is None: at = W.POINT(); U.GetCursorPos(C.byref(at))
    return U.GetAncestor(U.WindowFromPoint(at), 2)

def herdr_window(space):
    """Herdr's terminal when the mouse is over it: config.toml ends its title with the project in focus."""
    h = under()
    if h and text(h, U.GetClassNameW) == 'CASCADIA_HOSTING_WINDOW_CLASS' and text(h, U.GetWindowTextW).endswith(f'· {space}'): return h

def grid(h, s):
    """(left, top, column, row) in pixels of Herdr's screen, its tab bar being row 0, and the width of the left panel in columns."""
    bar = W.RECT(); d = U.FindWindowExW(h, None, 'DRAG_BAR_WINDOW_CLASS', None); U.GetWindowRect(d, C.byref(bar))
    box, at = W.RECT(), W.POINT(0, 0); U.GetClientRect(h, C.byref(box)); U.ClientToScreen(h, C.byref(at))
    pad = 8 * U.GetDpiForWindow(h) // 96; top, bottom = bar.bottom + pad, at.y + box.bottom - pad
    area = layout(s)['area']; n = area['height'] + 1; high = bottom - top; wide = box.right - 4 * pad      # two paddings and the terminal's scrollbar
    cells = [(row, round(row * .504)) for row in range(high // n, high // (n + 1), -1)] or [(high // n, round(high / n * .504))]        # Cascadia Mono: 1200 x 2380 units
    # a window is seldom a whole number of rows: of the cells that fit, the one that leaves the left panel its width
    row, col = next((c for c in cells if c[1] and wide // c[1] - area['width'] == PANEL), cells[0])
    return at.x + pad, top, col, row, wide // col - area['width']

def layout(s): return next(l for l in s['layouts'] if l['tab_id'] == s['focused_tab_id'])

def panel(s):
    """What each row of the left panel is about, the way Herdr lays it out; the rest of it is about all sessions."""
    height = layout(s)['area']['height'] + 1; rows = [('all', '')] * height
    saved = max(glob.glob(os.path.join(STATE, r'..\..\client-shell\local-*.json')), key=os.path.getmtime, default='')
    spaces = min(max(int(height * (read(saved).get('sidebar_section_split') or .5) + .5), 3), height - 3)       # the divider the author may drag
    if len(s['workspaces']) <= spaces - 3: rows[2:2 + len(s['workspaces'])] = [('space', w['workspace_id']) for w in s['workspaces']]
    listed = []
    for a in s['listed']:
        if {'project', 'rest'} & (a.get('tokens') or {}).keys(): listed.append(('space', a['workspace_id']))
        listed.append(('pane', a['pane_id']))
    awake = sum(1 + ('project' in (a.get('tokens') or {})) for a in s['listed'] if not asleep(a))        # it may be scrolled, and Herdr does not say where to
    if spaces + 3 + len(listed) > height: return [('all', 'long' if spaces + 3 + awake > height else 'naps') if x[0] == 'all' else x for x in rows]
    rows[spaces + 3:spaces + 3 + len(listed)] = listed
    return rows

def tab_bar(s):
    """[(first column, past the last one, what it is about)] from the left edge of the session, None when it is scrolled."""
    wide = layout(s)['area']['width']; turn = len(open(TURN, encoding='utf-8').read()) if os.path.exists(TURN) else 0
    x, tabs = 0, []
    for t in s['tabs']:
        if t['workspace_id'] != s['focused_workspace_id']: continue
        w = max(8, len(t['label']) + 4 + 2 * any(l['zoomed'] for l in s['layouts'] if l['tab_id'] == t['tab_id']))
        tabs.append((x, x + w, ('pane', next(l['focused_pane_id'] for l in s['layouts'] if l['tab_id'] == t['tab_id'])))); x += w + 1
    return None if x + 2 > wide - turn - 1 else [*tabs, (0, wide, ('space', s['focused_workspace_id']))]

def zones(s, left):
    """[(left, top, right, bottom, what it is about)] in cells: the left panel, the tab bar, the panes above their prompts."""
    for y, what in enumerate(panel(s)): yield 0, y, left, y + 1, what
    for x0, x1, what in tab_bar(s) or []: yield left + x0, 0, left + x1, 1, what
    l = layout(s); area = l['area']
    for p in l['panes']:
        if l['zoomed'] and p['pane_id'] != l['focused_pane_id']: continue
        r = area if l['zoomed'] else p['rect']; lines = call('pane.read', pane_id=p['pane_id'], source='visible')['read']['text'].splitlines()
        box = [i for i, x in enumerate(lines) if x.startswith('───')][-2:]         # the prompt is between the last two rules
        y = box[0] if len(box) == 2 and lines[box[0] + 1][:1] in ('❯', '!') else 0
        yield left + r['x'], 1 + r['y'], left + r['x'] + r['width'], 1 + r['y'] + (y or r['height']), ('pane', p['pane_id'])

def about(seen, x, y):
    """What a right click at this point opens the menu of, None where the click is not ours."""
    return next((what for l, t, r, b, what in seen if l <= x < r and t <= y < b), None)

def snapshot():
    s, agents = sessions(); s['listed'] = [a for a in agents if not (asleep(a) and os.path.exists(HIDDEN))]
    return s

def ready():
    """A menu loaded ahead. Windows is told not to turn the pointer into a busy circle for it."""
    return subprocess.Popen([sys.executable, '-X', 'utf8', os.path.join(HERE, 'menu.py'), 'wait'], stdin=subprocess.PIPE, creationflags=0x08000000,
                            startupinfo=subprocess.STARTUPINFO(dwFlags=0x80))
def open_menu(*what):
    global menu
    if menu.poll() is not None: menu = ready()
    menu.stdin.write(json.dumps(what).encode() + b'\n'); menu.stdin.close(); menu = ready()

seen, front, asked, held, menu = [], None, queue.Queue(), False, None
def look():
    """Geometry and the menus asked for: everything slow, away from the thread that answers Windows."""
    global seen, front
    last, known = 0, None; key = K.CreateEventW(None, False, False, 'herdr-menu ' + os.environ['HERDR_SOCKET_PATH'].replace('\\', '/'))       # F3: menu.py tells it here
    def see():
        nonlocal known
        s = snapshot(); space = next((w['label'] for w in s['workspaces'] if w['workspace_id'] == s['focused_workspace_id']), '')
        h = herdr_window(space); known = h or known
        if not h: return h, []
        x, y, col, row, left = grid(h, s); return h, [(x + l * col, y + t * row, x + r * col, y + b * row, what) for l, t, r, b, what in zones(s, left)]
    while True:
        try: at = asked.get(timeout=.05)
        except queue.Empty: at = None
        try:
            if K.WaitForSingleObject(key, 0) == 0: open_menu()
            if at:                                    # the tab may have changed since the last look
                front, seen = see()
                if what := about(seen, *at): open_menu(*what, *at)
                while not asked.empty(): asked.get()  # impatient clicks made before the menu showed
            elif time.time() - last > .5: last = time.time(); front, seen = see()
            else: front = known if known and under() == known else None
        except SystemExit: os._exit(0)                # Herdr is gone
        except Exception: seen = []                   # a pane closed under our hands

def on_mouse(code, kind, info):
    global held
    if code == 0 and kind in (DOWN, UP):
        m = C.cast(info, C.POINTER(Mouse)).contents.pt
        if kind == UP and held: held = False; return 1
        if kind == DOWN and front and under(m) == front and about(seen, m.x, m.y): held = True; asked.put((m.x, m.y)); return 1
    return U.CallNextHookEx(None, code, kind, info)

def main():
    lock = open(os.path.join(STATE, 'mouse.lock'), 'w')
    for _ in range(10):
        try: msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1); break
        except OSError: time.sleep(1)
    else: return
    global menu
    menu = ready(); threading.Thread(target=look, daemon=True).start()
    proc, hook, msg = PROC(on_mouse), None, W.MSG()
    while True:
        if front and not hook: hook = U.SetWindowsHookExW(14, proc, K.GetModuleHandleW(None), 0)
        elif hook and not front and not held: U.UnhookWindowsHookEx(hook); hook = None
        U.MsgWaitForMultipleObjects(0, None, False, 100, 0x4FF)
        while U.PeekMessageW(C.byref(msg), None, 0, 0, 1): pass

if __name__ == '__main__':
    U.SetProcessDpiAwarenessContext(C.c_void_p(-4))
    if sys.argv[1:] == ['check']:
        s = snapshot(); h = herdr_window(next(w['label'] for w in s['workspaces'] if w['workspace_id'] == s['focused_workspace_id'])); print('мышь над окном:', bool(h))
        g = grid(h or U.FindWindowExW(None, None, 'CASCADIA_HOSTING_WINDOW_CLASS', None), s); print('сетка:', g); print(*zones(s, g[-1]), sep='\n')
    else: main()
