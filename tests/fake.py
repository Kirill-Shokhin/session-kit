"""Stands in for Claude in the stand: its prompt, /exit, the question about background work, a spare shell, a command."""
import os, subprocess, sys
name, how = sys.argv[1], sys.argv[2]; sys.stdout.reconfigure(encoding='utf-8'); rule = '─' * 100; BASH = r'C:\Program Files\Git\bin\bash.exe'
draft = 'недописанная мысль' if how == 'draft' else ''
def screen(box): print('\x1b[2J\x1b[H' + f'\x1b]0;✳ {name}\x07' + f'\n  {name}: ход разговора\n' * 6 + f'\n{rule}\n{box}\n{rule}\n  статус\x1b[3A\x1b[3G', end='', flush=True)
subprocess.Popen([BASH, '-c', 'read __claude_bytes; true'], stdin=subprocess.PIPE)       # the spare shell, as Claude keeps one
if how in ('bg', 'fg'): subprocess.Popen([BASH, '-c', 'source /dev/null; python.exe train.py --epochs 40; pwd -P >| /dev/null/claude-eba9-cwd; true'], stdin=subprocess.DEVNULL, cwd=os.path.expanduser('~'), env={**os.environ, 'PATH': os.environ['PYTHONHOME'] + ';' + os.environ['PATH']})
screen(f'❯ {draft}')
for line in sys.stdin:
    if line.strip() == '?': print('\x1b[2J\x1b[H Bash command\n\n   rm x\n\n Do you want to proceed?\n ❯ 1. Yes\n   2. No\n\n Esc to cancel', flush=True); continue
    open('typed.log', 'a', encoding='utf-8').write(f'{name}: {line.strip()}\n')
    if line.strip() == '/exit':
        if how != 'bg': break
        print('\x1b[2J\x1b[HThe following will stop when you exit:\n❯ 1. Exit and stop tasks\n  2. Move to background and exit', flush=True); sys.stdin.readline(); open('typed.log', 'a').write(f'{name}: <enter>\n'); break
    screen('❯ ')
