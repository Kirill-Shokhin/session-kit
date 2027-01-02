"""Put Claude sessions in Herdr to sleep: Claude exits and frees its memory, the tab stays in the list (nap.cmd).
sleep.py one [force]     - the pane in focus; force: also when it stops what the session runs or waits for
sleep.py restart [force] - the pane in focus, and back at once: a fresh Claude with the same conversation
sleep.py idle [project]  - every free one except the pane in focus"""
import glob, json, os, re, subprocess, sys, time
import psutil
H = os.environ.get('HERDR_BIN_PATH') or os.path.expandvars(r'%LOCALAPPDATA%\Programs\Herdr\bin\herdr.exe')
NAP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nap.cmd')
def herdr(*a):
    r = subprocess.run([H, *a], capture_output=True, text=True, encoding='utf-8', stdin=subprocess.DEVNULL, creationflags=0x08000000)
    return json.loads(r.stdout)['result'] if r.stdout.strip() else {}
def screen(pane, *a):
    return subprocess.run([H, 'pane', 'read', pane, '--source', 'visible', *a], capture_output=True, text=True, encoding='utf-8',
                          errors='replace', stdin=subprocess.DEVNULL, creationflags=0x08000000).stdout
def untyped(pane):
    """Why a command may not be typed into this pane now: it would go out together with the author's own unsent text,
    or answer a question Claude has open. Claude's hint in an empty prompt is dim, the author's text is not."""
    text = screen(pane, '--format', 'ansi')
    box = text[text.rfind('❯') + 1:].split('───')[0] if '❯' in text else None
    if box is None: return 'не вижу строки ввода'
    if re.sub(r'\x1b\[[\d;]*m', '', re.sub(r'\x1b\[2m.*?(?=\x1b\[0m|$)', '', box, flags=re.S)).strip(): return DRAFT
def claude(pane):
    ps = herdr('pane', 'process-info', '--pane', pane)['process_info']['foreground_processes']
    return next((p['pid'] for p in ps if p['name'].lower() == 'claude.exe'), None)
SHELLS = ('bash.exe', 'powershell.exe', 'pwsh.exe', 'cmd.exe', 'conhost.exe')
def brief(words): words = ' '.join(words.split()); return words if len(words) < 40 else words[:39] + '…'
def named(p): return brief(' '.join(re.split(r'[\\/]', w)[-1] for w in p.cmdline()).replace('.exe', '', 1))
def console(pane):
    """[(words, since when)] of what runs in a console without Claude."""
    try: return [('команда ' + named(p), p.create_time()) for p in psutil.Process(herdr('pane', 'process-info', '--pane', pane)['process_info']['shell_pid']).children(recursive=True) if p.name().lower() not in SHELLS][:1]
    except psutil.Error: return []
def commands(pid):
    """[(words, since when)] of the commands Claude runs, the oldest first, as far as the processes show it. It also keeps spare
    shells waiting for the next command: nothing runs in those, and they must not hold the session awake."""
    found = []
    for c in psutil.Process(pid).children():
        try:
            line = ' '.join(c.cmdline()); inner = [x for x in c.children(recursive=True) if x.name().lower() not in SHELLS]
            if c.name().lower() not in SHELLS or c.name().lower() == 'cmd.exe' and 'claudeCode' not in line: continue     # an MCP server
            if c.name().lower() == 'bash.exe' and not re.search(r'claude-\w+-cwd|__claude_bytes|< /dev/null', line): continue     # the status line and hooks
            if not inner and ('__claude_bytes' in line or '-EncodedCommand' in line): continue
            x = min(inner or [c], key=lambda x: x.create_time()); asked = re.search("eval '(.*)' < /dev/null", line, re.S)
            found.append(('команда ' + (named(x) if inner else brief(asked[1]) if asked else 'PowerShell' if 'claudeCode' in line else 'в консоли'), x.create_time()))
        except psutil.Error: pass                  # ended while we looked
    return sorted(found, key=lambda x: x[1])
def kit(a):
    """What the kit's watchdog wrote at the session's last stop."""
    try: return json.load(open(os.path.expanduser(f"~/.claude/ctx/{(a.get('agent_session') or {}).get('value')}.state.json"), encoding='utf-8'))
    except (OSError, ValueError): return {}
AWAITED = {'subagent': 'работа своих агентов', 'workflow': 'работа своих агентов', 'monitor': 'монитор', 'shell': 'фоновая команда'}
def awaited(a): k = kit(a); return list(k.get('waits', {}).values()) if k.get('stopped_at') else []
WORKS, DRAFT = 'сейчас работает', 'в строке ввода недописанный текст'
def working(a):
    """Herdr calls waiting for subagents work too; only the kit saw the turn stop."""
    return a['agent_status'] == 'working' and not any(w['type'] in ('subagent', 'workflow') for w in awaited(a))
def begun(a): return bool(glob.glob(os.path.expanduser(f"~/.claude/projects/*/{(a.get('agent_session') or {}).get('value')}.jsonl")))       # else there is nothing to come back to
def why_not(a):
    """Why it cannot be put to sleep at all."""
    if a.get('agent') != 'claude' or not begun(a): return 'разговор ещё не начат'
    if a['agent_status'] == 'blocked': return 'ждёт твоего ответа'
    if working(a): return WORKS
    return untyped(a['pane_id'])
def stops(a):
    """[(what, since when)] that lives inside the session and would die with it: for the author to decide."""
    own = {AWAITED.get(w['type'], 'таймер'): w['since'] for w in awaited(a) if w['type'] != 'shell'}; pid = claude(a['pane_id']); seen = pid and commands(pid) or []
    kept = sorted(w['since'] for w in awaited(a) if w['type'] == 'shell')        # the kit knows how many and since when, the processes name them
    shells = [(seen[i][0] if i < len(seen) else 'фоновая команда', min([x[1] for x in seen[i:i + 1]] + kept[i:i + 1])) for i in range(max(len(seen), len(kept)))]
    return shells + list(own.items())
def spared(a):
    """Why sleeping all of them leaves this one awake, nothing when it does not."""
    k = kit(a)
    if a['agent_status'] == 'blocked' or k.get('asks'): return 'ждёт ответа'
    if a['agent_status'] == 'done': return 'готово'
    if k.get('state') == 'closed' and not k.get('went_on'): return 'нажми /clear'
    if why := why_not(a): return {WORKS: 'работает', DRAFT: 'черновик'}.get(why, why)
    if own := stops(a): return 'команда' if 'команда' in own[0][0] else 'ждёт своих'
def sleep(a, back=False, force=False):
    pane, sid = a['pane_id'], a['agent_session']['value']
    herdr('pane', 'run', pane, '/exit')
    for _ in range(100):
        time.sleep(.5)
        if not claude(pane):
            herdr('pane', 'run', pane, f'claude --resume {sid}' if back else f'"{NAP}" {sid}')
            # nap.py says the same once it is up; until then the list would lose the session
            if not back: herdr('pane', 'report-agent', pane, '--source', 'user:nap', '--agent', 'спит', '--state', 'unknown', '--', 'nap', sid)
            return True
        # with something in the background Claude asks what to do with it; the author has answered in the menu
        if force and re.search('❯[^\n]*Exit and stop tasks', screen(pane)): herdr('pane', 'send-keys', pane, 'enter')
def main(focus, mode, more=''):
    if mode not in ('one', 'restart', 'idle'): sys.exit(__doc__)
    look = lambda: [a for a in herdr('agent', 'list')['agents'] if a.get('agent') == 'claude' and (a['pane_id'] == focus) == (mode != 'idle')]
    agents = look()
    if mode == 'idle':
        # each takes seconds to close: meanwhile the author may have opened the next one or given it work
        now = lambda pane: next((a for a in look() if a['pane_id'] == pane and not a.get('focused')), None)
        done = sum(bool(sleep(a)) for x in agents if more in ('', x['workspace_id']) and (a := now(x['pane_id'])) and not spared(a))
        return herdr('notification', 'show', f'Усыплено сессий: {done}')
    note = 'здесь нет сессии Claude'
    for a in agents:
        note = why_not(a) or more != 'force' and (s := stops(a)) and f'остановится {s[0][0]}. Всё равно - из меню F3'
        if not note: note = not sleep(a, mode == 'restart', more == 'force') and 'Claude не закрылся'
    if note: herdr('notification', 'show', ('Не перезапустил: ' if mode == 'restart' else 'Не усыпил: ') + note); sys.exit(1)
if __name__ == '__main__': main(os.environ.get('HERDR_ACTIVE_PANE_ID'), *sys.argv[1:])
