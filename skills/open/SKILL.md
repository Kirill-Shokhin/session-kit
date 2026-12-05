---
name: open
description: "Session opening — handoff intake: the shift into the project's language (the project's main document with your own eyes), identifying your own stream, restoring state from the handoff and the DAG, verifying what is written against reality, counting from the version the author pinned, a plan for the next steps, a gate for the author. Call it first in a new session that continues work."
argument-hint: [stream whose handoff to take + opt. focus]
---

Taking the handoff and opening the session. Stream and focus: $ARGUMENTS.

The goal — by the end of the ritual, to be equivalent to the agent who closed the previous session of THIS
stream: same language, same causality, same protected positions, a plan for the next step. I write NOTHING
final before the gate.

FIRST, WHOSE WORK THIS IS — before reading a single project file. If $ARGUMENTS carries a path to a
handoff, THAT PATH NAMES THE WORK, and the repository it lies in is the one everything else comes from:
the frame, the baseline, the journal, the archive, the push policy — and every git command you run. If the
INVITATION that brought you here lists several closed works instead (the argument is empty in that case),
ask the author which one, in one line, and do nothing else until he answers.

WITH NEITHER — no path and no list — the current directory is a HYPOTHESIS, not an answer. Look for
what names this session's stream without the author: the name the host gives this session, where it
shows one; else the streams of the frame's list (of the archive, with no list) minus those whose journal
another session is still keeping. Exactly one left — take it and SAY IN THE GATE which work you opened
and on what evidence. More than one, or none — ask, one line, before reading anything else. What is forbidden
is the silent version: opening whatever the directory suggests and reporting as if the work had been
named to you. The subject of a work is not the directory the console stands in — the two come
apart exactly when it is expensive, and taking the directory's word for it once had an agent restore a
stream that was not its own, verify it honestly and present a confident gate on it.

Take the frame from the `.claude/ritual.md` OF THAT WORK (what the main document is, where the session
docs, the journal and the archive are, which streams exist, what the baseline is checked by, how to commit
and whether pushing is allowed). Reading it from the wrong repository hands you someone else's push policy.

NO FRAME — CREATE IT YOURSELF, do not defer it to the author. Take `~/.claude/kit/templates/ritual.md`, walk
the repository and fill in with facts everything that can be established by reading: the layout across the
three levels, the project's main document, the journal and archive paths, the baseline commands from the
README or the build configs. A few things will remain that cannot be derived from the repository — ASK the
author about those right here, as a short list, in one message:
- which document is the main one here, if that is not obvious;
- whether pushing is allowed in this repository, and whether pin tags travel with the branch;
- which streams exist, if there is more than one;
- what counts as the last version he verified — write the answer into the work's `.claude/BASELINE.md`
  yourself, from `~/.claude/kit/templates/BASELINE.md`, marked [stated]: it is his word, not a check of
  yours, and `pin` will not ask again.
Write the answers into the files yourself. The author must not fill anything in by hand: he answers the
questions, you write the files. Until the answers arrive, work by defaults — pushing forbidden, one stream,
counting from the current HEAD as a draft.

PHASE 0 — THE SHIFT (do NOT skip it). Read the project's main document YOURSELF — every part
the frame names as the canon, not the first of them (a canon of state and of subject is two
documents, and reading one produced a gate that was half an intake) — in full, or the parts the frame names for your stream (else its load-bearing parts by the table of contents), but with your own eyes, not through retellings
from memory: without this the agent does not understand the domain and invents incorrectly. This is the
shift from the base model to the project's mode of thinking, the precondition for speaking one language at
one level. Plus the main document's key companions, by the sense of the task.

PHASE 1 — STREAM, HANDOFF, MEMORY. First determine WHOSE handoff you are taking. The stream is named in
$ARGUMENTS or follows from the task; streams are logically independent and may run in different worktrees,
so the freshest file or commit ≠ your handoff — a lesson proven the expensive way. The author holds the
separation of the streams; your job is not to mistake someone else's for your own.

Take:
(a) the LATEST handoff of your own stream with all its attachments — DAG, vector, holes: the path from
    $ARGUMENTS, else wherever the work's ritual says its archive is (by default `.claude/sessions/` and the
    top index entry for this stream; some repositories keep it elsewhere and say so). What is load-bearing
    in the DAG are the
    edges, the author's intents and the NEGATIVE edges, that is, where the work already went and why that
    was the wrong way. Do not go deeper into the archive without being told: old journals and DAGs lie there
    as provenance, and the author will send you there himself ("read the last five DAGs") when he sees you
    repeating the same mistakes;
(b) the Bayes memory — ALWAYS (it is behavior, not project). Memory is read like skills, in two steps:
    the index line (name + when to open + what is inside) is always in view; the file is opened when its
    line fits. Where an index is split into «on opening» and «by situation», read every on-opening file of
    the base index and of YOUR stream's index in full now; a by-situation file is opened at the moment its
    trigger arises — before that move, not after it. Only the base index stays in view by itself; after a
    context reset or compaction re-read YOUR stream's index, or its by-situation lines are gone. An index with no such split is read as if every file in it were by situation: every line of it in
    full, now; each file at the moment its line fits, the task at hand included; a line that does not
    say when to open its file — that file now, to its first paragraph and its Why. The gate names the
    index as unsplit, and the closing splits it (close PHASE 8). Other streams' layers and the archive are
    read by need, never wholesale at the opening (everything read here is re-read by every later call).
    Coverage of the lines is the rule, not the word count; a line left unread is said at the gate;
(c) the architectural landmarks and the code map of your own track.
A stream with no handoff yet — a new one, or one kept by an agent without the kit — opens from its
ENTRY POINT in the frame's list of streams (a charter, a state file): that path stands in for the
handoff, and the gate says so. Other streams — by headings, do not go deeper, but know who is alive and where their files are, so as not
to disturb them.

PHASE 2 — THE ADJACENT. The levels below: the internal plan or roadmap — where the stream's goal and its
top-level steps are named, and which of them your block and its gates sit under — wherever the author's
own decisions on the current block are frozen (a pre-registration, a specification, a decisions file
the frame or the handoff names; his order there outranks the handoff's retelling of it), the session
docs, and the CODE the handoff points at with landmarks. An engineering handoff transfers
together with its files. Not everything indiscriminately, but the load-bearing parts are better read than
not.

PHASE 3 — VERIFICATION AGAINST REALITY (the load-bearing phase of the ritual). Do not take the handoff's
claims on faith — open the persisted state: `git log` and `git status` (a neighbor in the repository may
have committed, or may be working right now — note the delta since the handoff), run the baseline checks,
look at the live services and artifacts the handoff refers to — only look: stopping, restarting or
cleaning anything live is a move of the plan, named in the gate with its reason. Whoever wrote the previous session was
writing on a filled context window and could be wrong in a particular while right in general. A divergence
between handoff and reality is a flag for the plan, not a silent memory edit. Mark for yourself what each
load-bearing claim rests on: [measurement] is recomputed by a command, [inference] is someone else's
interpretation, [stated] is the author's position in his own words, found where he said them — a
handoff's or a document's retelling of him is [unverified] until they are found — [unverified] has not
been checked for at least a session.
Building something new on the unverified without checking it is not allowed.

PHASE 4 — WHAT PROGRESS IS MEASURED FROM. Read the work's `.claude/BASELINE.md` — the last version PINNED
by the author: he checked it by hand and treats it as working. Everything laid down after the mark is draft,
including the work of past sessions and their upbeat reports. Any "progress" is counted from the mark, not
from the start of your session and not from what you found in the repository. Cleaning up the noise agents
introduced after the mark is not an achievement: it returns to zero. The goals remain the planned top-level
ones, not the tasks that surfaced along the way. No BASELINE file, and you have not already asked about it
while creating the frame — ask the author what to treat as the last
verified version, and create it (skill pin).

PHASE 5 — PLAN. First the idea, then the vector. Say what the work is for — the author's idea and why it
must hold, in your own derivation from Phase 0, not a quote — and how the forward vector serves it. A
vector is the previous agent's reading from inside its own frame; the handoff can be accurate in every
fact and still point somewhere that no longer serves the idea. If it does not serve it, say so at the gate
with the reason, and put the step that does. The why you derive; the what you quote. Before taking any task of the vector on, read its
STATEMENT — the author's words the handoff quotes, and where the work lives in a task system, the taken
task's own description and criteria texts, read in full, not their names — and check that the current work leads
to that criterion. Work no criterion asks for is drift: say so at the gate and go back to the statement.
A task whose statement is not the author's — no words of his, or a «solved» the agent set itself — is
not this session's main move: the gate names it «no statement of his — going on by my own criterion X»
and puts first the tasks that carry his words. A criterion the agent wrote for itself confirms drift
instead of catching it.
Continuing a process because the handoff names it is the failure this step exists for: a process outlives
the problem it was started for, and its crutches become the work. Then propose this session's
moves with justifications. Do not attack
what is marked as parked with a reason, or the named boundaries.

PHASE 6 — GATE. One line naming the work you opened (with the evidence, when it was inferred), and one
naming each part of the main document you read (Phase 0). Then the top of the goal tree, in a few lines —
this IS the restored state:
(1) the stream's goal — as the author names it (directly, or recorded as his in the frame), it stands as
    named. A requirement he set on one part of the work, however strongly worded ("above everything else"),
    is not that goal: it names a step or the block. Otherwise take the plan's or the frame's wording, or
    derive it and mark it [derived], and test it: could it be one of the steps of something this stream
    exists for? (The current block always can.) If so, name that larger thing instead — but not the
    project's idea, which Phase 5 carries;
(2) every step that goal needs, top level only — as the plan or the author names them (his decision,
    carried by the frame or quoted in the handoff); derived from the goal where neither does (mark such a
    step [derived]). Never a task queue, the plan's or the handoff's. Each carries a status: done (pinned
    at or before the BASELINE mark — name the mark) / draft (done since the mark — printed "done, draft") / open
    / parked (by the author, his reason in one line; never the next step). A status rests on what Phase 3
    verified; one resting only on the handoff carries [unverified]. The current block sits under one of
    these steps — name which.
Divergences from reality, a neighbor's delta, numbers, files and cell counts go under the step they change,
and only there; detail that changes neither a step's status nor this session's moves is left out (a
divergence that changes the moves goes under the next open step) — a gate made of detail hides whether the
agent sees the goal at all. Except: a neighbor working in the repository right now, in one line.
Last: the next open step — why it serves the goal and, in one line, the idea (Phase 5); its STATEMENT
verbatim (the author's words, or the criterion text) and one line on how the current work leads to it, or
«nothing leads — dropped» — this line is what shows the author the check was made; and the few
concrete moves this session makes on it — what each does for the goal and why, never how; if the handoff's vector points
elsewhere, that you dropped it and why. THEN KEEP WORKING, in the same turn, along these moves: the gate
is a report, not a stop, unless the working mode itself asks every step to be shown before it is taken.
The author reads it when he reads it and checks that the state was reproduced correctly and that there is
no bias; his correction is taken the moment it arrives, and what was done before it is re-weighed against
it. A gate that stopped collided with every mechanism that holds a session on its owed work, and left the
author's console idle while he was away. Only an explicit "just execute" in $ARGUMENTS shortens the gate to a short
status. A short first message from the author — a one-word go-ahead in any language — shortens nothing: he
is being told by his console that writing anything at all starts the intake, and what he wants is exactly
this gate, then the work. The gate asks nothing the working mode would strike out.

START THIS SESSION'S JOURNAL (skill mark) with the first fork after the intake — a move of the plan
changed or dropped, or the author turning the session elsewhere — and write the forks into it at the moment they
happen, especially the discarded options. The closing ritual assembles the journal, not recollections.

RULES ON TOP (from the Bayes memory, apply from the first step): do not re-litigate the author's protected
positions · do not attack named boundaries and things parked with a reason as unfinished work (when in
doubt — finish it, do not attack) · read past sessions' "done / not-done" as a result with a boundary ·
committing and bringing history into a logical form is free, pushing — only if the project policy allows ·
with a live neighbor: only explicit paths in git, `commit --only`, `log` and `status` immediately before
committing, no history rewriting while the neighbor has not been stopped.
