# Herdr add-on

A branch of its own beside [session-kit](https://github.com/Kirill-Shokhin/session-kit): menus, a session
list and sleep for running many Claude Code sessions in [Herdr](https://herdr.dev) on Windows. It reads what the
kit's watchdog records about each session and shares no code or history with `main`. The interface is in Russian.

![The menu of a session in the list: putting it to sleep would stop a command, so it asks for a second press](menu.png)

- **One list of sessions** across projects: what each one waits for, since when, how full its window is. A session
  that has stopped never looks busy unless something of its own is still running.
- **Right click by place.** One thing, one menu, wherever it is clicked: a session, a project, all sessions. On the
  prompt the click still pastes. An action that would lose something names it first and wants a second press.
- **Sleep.** Claude exits and frees its memory, the tab stays in the list, any key brings the conversation back.
  A session with a draft, an open question or no conversation yet is left alone.

What each menu holds, and what was rejected and why: [DESIGN.md](DESIGN.md) (in Russian).

## Installation

Needs Windows, Windows Terminal, Herdr 0.9.5, Claude Code, session-kit, and a Python 3.11+ with `tkinter` and
`psutil`: run the installer with that same Python, its path goes into the plugin.

```bash
git clone -b herdr https://github.com/Kirill-Shokhin/session-kit herdr-addon
python herdr-addon/install.py            # files into ~/.herdr, the plugin linked
python herdr-addon/install.py --config   # and Herdr's config.toml, the present one kept as config.toml.bak
```

`config.toml` carries the look of the list and the keys (`F2` next session that waits, `F3` menu, `F4` hide the
sleeping ones); without it the list has nothing to draw with. `shell.cmd` turns on the conda environment a project
names in `.claude/settings.local.json` and expects conda in `~/anaconda3`; take `default_shell` out if you have none.

Restart Herdr after an update. The right click is worked out from the size of Windows Terminal's cell and is exact
for Cascadia Mono; the left panel has to be 46 columns wide, as in `config.toml`.

## Tests

```bash
pip install -r tests/requirements.txt
cd tests && python test_popup.py && python test_do.py && python test_ready.py
```

They run an isolated Herdr with stand-in sessions and never touch the live one. Run them from a virtual
environment or a plain Python whose base has `psutil`.

MIT, as the kit itself.
