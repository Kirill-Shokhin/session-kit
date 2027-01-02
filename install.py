"""Puts the add-on into ~/.herdr with the paths of this machine and links it to Herdr.
install.py          - files and the plugin; config.toml is left alone, its keys are to be merged by hand
install.py --config - config.toml too, the present one kept beside it as config.toml.bak"""
import os, pathlib, shutil, subprocess, sys
HERE = pathlib.Path(__file__).parent; FILES = ('sleep.py', 'nap.py', 'nap.cmd', 'shell.cmd', 'env.ps1')
def fill(name, home, python):
    """The file with this machine's paths in it; toml keeps its backslashes doubled, but for its literal strings."""
    text = (HERE / name).read_text('utf-8'); double = lambda p: str(p).replace('\\', '\\\\')
    if name.endswith('.toml') and 'plugin' in name: return text.replace('@PYTHONW@', double(python / 'pythonw.exe'))
    return text.replace('@HOME@', double(home)).replace('@PYTHONW@', str(python / 'pythonw.exe')).replace('@PYTHON@', str(python / 'python.exe'))
def put(home, python):
    to = home / '.herdr'; (to / 'tree').mkdir(parents=True, exist_ok=True)
    for name in (*FILES, *(f'tree/{x.name}' for x in (HERE / 'tree').iterdir() if x.is_file())): (to / name).write_text(fill(name, home, python), 'utf-8', newline='\r\n' if name.endswith('.cmd') else '\n')
    return to
if __name__ == '__main__':
    import psutil, tkinter                         # what the add-on needs, missed here rather than by a dead mouse button
    home, python = pathlib.Path.home(), pathlib.Path(sys.executable).parent; to = put(home, python)
    if '--config' in sys.argv:
        conf = pathlib.Path(os.environ['APPDATA'], 'herdr', 'config.toml'); conf.parent.mkdir(exist_ok=True)
        if conf.exists(): shutil.copy(conf, f'{conf}.bak')
        conf.write_text(fill('config.toml', home, python), 'utf-8', newline='\n')
    herdr = shutil.which('herdr') or os.path.expandvars(r'%LOCALAPPDATA%\Programs\Herdr\bin\herdr.exe')
    for a in (['plugin', 'link', str(to / 'tree')], ['server', 'reload-config'], ['plugin', 'action', 'invoke', 'local.tree.watch'], ['plugin', 'action', 'invoke', 'local.tree.mouse']):
        r = subprocess.run([herdr, *a], capture_output=True, text=True, encoding='utf-8')
        if r.returncode: sys.exit(f"herdr {' '.join(a)}: {r.stderr or r.stdout}")
    print('Installed. After an update restart Herdr: the running list and mouse watchers keep the old code.')
