"""Probe Herdr: own config, state, plugin registry and pipe (XDG_*), nothing of the live one inherited."""
import json, os, subprocess, sys, threading, time
import pyte, winpty
from PIL import Image, ImageDraw, ImageFont
S = os.path.dirname(os.path.abspath(__file__))
H = os.path.expandvars(r'%LOCALAPPDATA%\Programs\Herdr\bin\herdr.exe')
XDG = os.path.join(S, 'xdg')
ENV = {k: v for k, v in os.environ.items() if not k.startswith(('HERDR_', 'CLAUDE', 'XDG_')) and k not in ('TERM_PROGRAM', 'TERM', 'WT_SESSION')}
ENV |= {'HERDR_SESSION': 'menutest', 'XDG_CONFIG_HOME': XDG, 'XDG_STATE_HOME': XDG + '-state', 'COLORTERM': 'truecolor'}

def herdr(*a, ok=True):
    r = subprocess.run([H, *a], capture_output=True, text=True, encoding='utf-8', env=ENV, stdin=subprocess.DEVNULL)
    if ok and r.returncode: raise RuntimeError(f'{a}: {r.stdout}{r.stderr}')
    try: return json.loads(r.stdout).get('result')
    except ValueError: return r.stdout + r.stderr

class Tui:
    def __init__(self, cols=201, rows=55):
        self.screen = pyte.Screen(cols, rows); self.stream = pyte.Stream(self.screen)
        self.p = winpty.PtyProcess.spawn(H, dimensions=(rows, cols), env=ENV); self.raw = ''
        threading.Thread(target=self.read, daemon=True).start()
    def read(self):
        while True:
            try: x = self.p.read(65536)
            except EOFError: return
            self.raw += x
            try: self.stream.feed(x)
            except Exception as e: self.raw += f'<<{e!r}>>'
    def send(self, x, wait=1.0): self.p.write(x); time.sleep(wait)
    def key(self, vk, char=0, ctrl=0, wait=1.0):
        """A real Windows key record, the way Windows Terminal sends it (win32-input-mode)."""
        import ctypes; sc = ctypes.windll.user32.MapVirtualKeyW(vk, 0)
        for down in (1, 0): self.p.write(f'\x1b[{vk};{sc};{char};{down};{ctrl};1_')
        time.sleep(wait)
    def click(self, x, y, wait=1.0): self.p.write(f'\x1b[<0;{x+1};{y+1}M\x1b[<0;{x+1};{y+1}m'); time.sleep(wait)
    def drag(self, x, y, y2, wait=1.0):
        self.p.write(f'\x1b[<0;{x+1};{y+1}M'); time.sleep(.2); self.p.write(f'\x1b[<32;{x+1};{y2+1}M'); time.sleep(.2)
        self.p.write(f'\x1b[<0;{x+1};{y2+1}m'); time.sleep(wait)
    def side(self, w=30): return '\n'.join(l[:w].rstrip() for l in self.screen.display).rstrip()
    def find(self, text, w=30, after=0): return next((i for i, l in enumerate(self.screen.display) if i >= after and text in l[:w]), None)
    def png(self, path, cols=None, cw=14, ch=28):
        f = [ImageFont.truetype(r'C:\Windows\Fonts\CascadiaMono.ttf', 24) for _ in range(2)]
        for x, n in zip(f, ('Regular', 'Bold')): x.set_variation_by_name(n)
        cols = cols or self.screen.columns; im = Image.new('RGB', (cols * cw, self.screen.lines * ch), '#0c0c0c'); d = ImageDraw.Draw(im)
        named = {'default': None, 'black': '#0c0c0c', 'white': '#cccccc', 'red': '#c50f1f', 'green': '#13a10e', 'brown': '#c19c00', 'blue': '#0037da', 'magenta': '#881798', 'cyan': '#3a96dd'}
        col = lambda c, d_: d_ if c == 'default' else named.get(c) or ('#' + c if len(c) == 6 else '#cccccc')
        for y in range(self.screen.lines):
            for x in range(cols):
                c = self.screen.buffer[y][x]; fg, bg = col(c.fg, '#cccccc'), col(c.bg, '#0c0c0c')
                if c.reverse: fg, bg = bg, fg
                d.rectangle([x * cw, y * ch, x * cw + cw - 1, y * ch + ch - 1], fill=bg)
                if c.data.strip(): d.text((x * cw, y * ch), c.data, fill=fg, font=f[c.bold])
        im.save(path)

