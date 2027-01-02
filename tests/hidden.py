"""Menu windows on a desktop of their own, unseen by the author: no hotkeys, no real mouse, pictures by PrintWindow."""
import ctypes as C, os
from ctypes import wintypes as W
from PIL import Image
U, G = C.WinDLL('user32', use_last_error=True), C.WinDLL('gdi32'); U.CreateDesktopW.restype = C.c_void_p; U.SetThreadDesktop.argtypes = [C.c_void_p]
for f in (U.GetWindowDC, G.CreateCompatibleDC, G.CreateCompatibleBitmap, G.SelectObject): f.restype = C.c_void_p
U.GetWindowDC.argtypes = G.CreateCompatibleDC.argtypes = G.DeleteDC.argtypes = G.DeleteObject.argtypes = [C.c_void_p]; G.SelectObject.argtypes = [C.c_void_p] * 2; U.ReleaseDC.argtypes = [C.c_void_p] * 2
G.CreateCompatibleBitmap.argtypes = [C.c_void_p, C.c_int, C.c_int]; U.PrintWindow.argtypes = [C.c_void_p, C.c_void_p, C.c_uint]; U.GetWindowRect.argtypes = [C.c_void_p, C.c_void_p]
G.GetDIBits.argtypes = [C.c_void_p, C.c_void_p, C.c_uint, C.c_uint, C.c_void_p, C.c_void_p, C.c_uint]
U.GetParent.restype = C.c_void_p; U.GetParent.argtypes = [C.c_void_p]
def go():
    """Before the first window of this process."""
    assert U.SetThreadDesktop(U.CreateDesktopW('design', None, None, 0, 0x10000000, None)); U.SetProcessDpiAwarenessContext(C.c_void_p(-4))
    import popup; popup.hotkeys = lambda keys, got, stop: None; popup.pressed = lambda: mouse['down']; popup.typed = lambda: set(mouse['keys']); popup.pointer = lambda: mouse['at']; popup.U.GetDpiForWindow = lambda h: 144
    popup.U.GetForegroundWindow = lambda: front[0]
    return popup
front = [0]; mouse = {'down': False, 'at': (5000, 5000), 'keys': ()}
def shot(h):
    r = W.RECT(); U.GetWindowRect(h, C.byref(r)); w, t = r.right - r.left, r.bottom - r.top; dc = U.GetWindowDC(h); m = G.CreateCompatibleDC(dc); b = G.CreateCompatibleBitmap(dc, w, t); G.SelectObject(m, b); U.PrintWindow(h, m, 2)
    head = (C.c_int32 * 10)(40, w, -t, 1 | 32 << 16); data = C.create_string_buffer(w * t * 4); G.GetDIBits(m, b, 0, t, data, head, 0); G.DeleteObject(b); G.DeleteDC(m); U.ReleaseDC(h, dc)
    return Image.frombuffer('RGB', (w, t), data.raw, 'raw', 'BGRX', 0, 1)
