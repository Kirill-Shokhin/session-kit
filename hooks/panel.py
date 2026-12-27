# -*- coding: utf-8 -*-
"""Unfolds the swarm panel in the status line after every message from the author
(UserPromptSubmit, without blocking).

Intercepting the /pulse command and answering it here was tried twice. Both times it ran into the
same thing: a prompt can be stopped only with exit code 2, and that makes Claude Code print a
system frame with the paths to the interpreter and the hook. Blocking by a decision in JSON
(permissionDecision: deny) does not stop the prompt — the command reaches the model and costs
tokens. Zero tokens and clean output are unreachable at the same time, so there is no command at
all: the panel shows itself.
"""
import json, os, re, sys

sys.path.insert(0, os.path.join(os.path.expanduser("~"), ".claude", "kit"))
import ctxlib  # noqa: E402

# The speech rule lives in global.md, read once at the top of a long context; by the middle of a session the
# agent answers from its working layer instead. A line beside each message keeps it where the answer is
# written.
SPEECH = ("Answering the author with a report or an answer: a few sentences he could repeat, up to ~600 "
          "characters — his question answered and what it means for the goal, the next move and why, the doubt "
          "with its boundary, what you need from him. A chain, not a list; no labels of your own; details stay "
          "in the files, while what was settled, refused or left to him stays as it was. A plan, an "
          "explanation or a text he asks for, or a form a skill fixes, sets its own length.")
WHY = re.compile(r"зачем|почему|не понял|непонятно|не понятно|опять|я же (сказал|говорил|просил)", re.I)
WHY_HINT = (" If he questions the direction (not a technical why, not a plain «explain again»): do not "
            "agree and do not explain the slip — quote the task's statement, lay the chain from it to what "
            "you are doing, say where it breaks, go back to it.")

def main(d):
    ctxlib.utf8_io()
    if ctxlib.cfg().get("panel_on_prompt", True) and not ctxlib.panel_on():
        ctxlib.panel_toggle()

    ctx = []
    # The intake after a closing: SessionStart only puts the instruction into the context, while the
    # agent can start work only from a message. We duplicate the instruction into the very first
    # prompt — that way the intake starts regardless of what the author wrote.
    sid = d.get("session_id")
    st = ctxlib.state_load(sid) if sid else {}
    if st.get("pending_open"):
        ctxlib.state_save(sid, {"pending_open": False})
        pend = st.get("pending_open")
        ctx.append("BEFORE answering this message: " + ctxlib.intake_lead(pend)
                   + ctxlib.intake_body(pend)
                   + ("" if isinstance(pend, dict) and pend.get("choices") else
                      " Verify what is written against reality, give the gate, answer, then work on.")
                   + " If the message cancels the intake — obey it.")
    p = d.get("prompt") or ""
    # Messages of other sessions and task notices arrive through the same event; they are not the author.
    if ctxlib.cfg()["speech_hint"] and not re.search(r"<(agent-message|cross-session-message|task-notification)", p):
        ctx.append(SPEECH + (WHY_HINT if WHY.search(p) else ""))
    if ctx:
        sys.stdout.write(json.dumps({"hookSpecificOutput": {
            "hookEventName": "UserPromptSubmit", "additionalContext": " ".join(ctx)}},
            ensure_ascii=False))


# stdin is a stream and it is read ONCE. Computing the argument of `shield` by reading
# it here drained the buffer before the body ran, and the body then saw an empty
# payload — the hook stayed alive, did nothing, and said nothing.
_D = ctxlib.stdin_json()
ctxlib.shield(lambda: main(_D), "panel", _D.get("session_id", ""), _D.get("cwd", ""))
