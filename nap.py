"""A sleeping Claude session: shows how the conversation ended, holds its place in Herdr's list for a few MB,
any key brings it back (nap.cmd). The mark is set from the process that waits: Herdr drops marks from a pane
that shows an empty prompt."""
import glob, json, msvcrt, os, subprocess, sys, textwrap, time
sid = sys.argv[1]
DIM, BOLD, CYAN, R = '\x1b[2m', '\x1b[1m', '\x1b[36m', '\x1b[0m'

def ending():
    """The last message of the author and what Claude said after it, from the end of the transcript."""
    f = glob.glob(os.path.expanduser(rf'~\.claude\projects\*\{sid}.jsonl'))
    if not f: return None, None, []
    with open(f[0], 'rb') as h:
        h.seek(max(0, os.path.getsize(f[0]) - 3_000_000)); lines = h.read().decode('utf-8', 'replace').splitlines()
    said, when = [], None
    for l in reversed(lines):
        try: o = json.loads(l)
        except ValueError: continue
        if o.get('type') not in ('user', 'assistant') or o.get('isSidechain') or o.get('isMeta'): continue
        c = o['message']['content']
        text = c if isinstance(c, str) else '\n'.join(x['text'] for x in c if x.get('type') == 'text')
        if not text.strip() or text.lstrip().startswith('<'): continue
        when = when or o.get('timestamp')
        if o['type'] == 'user': return when, text.strip(), said[::-1]
        said.append(text.strip())
    return when, None, said[::-1]

def draw():
    w, h = os.get_terminal_size(); w = min(w - 6, 110)
    wrap = lambda t: [y for x in t.splitlines() for y in (textwrap.wrap(x, w) or [''])]
    when, asked, said = ending()
    q = wrap(asked)[:4] if asked else []
    a = wrap(said[-1]) if said else []; room = max(3, h - len(q) - 9)
    if len(a) > room: a = ['…'] + a[-room + 1:]
    day = time.strftime('%d.%m %H:%M', time.localtime(__import__('calendar').timegm(time.strptime(when[:19], '%Y-%m-%dT%H:%M:%S')))) if when else ''
    os.system('cls')
    print(f'\n   {BOLD}Сессия спит{R}{DIM}  последняя реплика {day}{R}\n')
    for x in q: print(f'   {CYAN}> {x}{R}')
    print()
    for x in a: print('   ' + x)
    print(f'\n   {BOLD}Любая клавиша - разбудить{R}', end='', flush=True)

def mark(*a): return subprocess.run([os.environ['HERDR_BIN_PATH'], 'pane', *a], capture_output=True, stdin=subprocess.DEVNULL)
if __name__ == '__main__':
    pane, who = os.environ['HERDR_PANE_ID'], ('--source', 'user:nap', '--agent', 'спит')
    try: draw()
    except Exception as e: print(f'\n   Сессия спит. Любая клавиша - разбудить.  ({e})')
    time.sleep(2)
    while msvcrt.kbhit(): msvcrt.getwch()
    # what follows -- is what Herdr runs here after a restart, so the session wakes up still asleep
    mark('report-agent', pane, *who, '--state', 'unknown', '--', 'nap', sid)
    msvcrt.getwch()
    mark('release-agent', pane, *who); print('\n   Просыпаюсь…')
