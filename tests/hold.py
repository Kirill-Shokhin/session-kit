import time,sys
n=' '.join(sys.argv[1:]); sys.stdout.reconfigure(encoding='utf-8'); print(f'\x1b]0;✳ {n}\x07\n  {n}',flush=True)
while 1: time.sleep(60)
