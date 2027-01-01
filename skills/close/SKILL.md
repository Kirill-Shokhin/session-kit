---
name: close
description: Session closing — lay knowledge out across the levels (public / session / memory), assemble the causal DAG with negative edges and the author's intent, separate progress from curing your own noise, Bayes corrections, the forward vector, cleanup of what is no longer current, commit, a gate before a clean agent is opened. Call it when the context-window watchdog demands it or the author asks.
argument-hint: [opt. what to preserve especially / focus]
---

Closing the session. The goal — everything valuable at the RIGHT level, the project's main document
self-sufficient, causality and intent carried over, and a clean agent continuing without sagging on the
goals and without bias. Focus: $ARGUMENTS.

The closing has two callers: the watchdog's stop (or a notice that the context was compacted) and the
author's word. Neither has come — this is no closing: go back to the work. Below the stop the window is
not a subject of the work, and a refutation, a dead end or a place that must stop being patched is a
reason to change course, not to end the session.

Closing costs 1–5% of the context window: it is an assembly of what is already known, not research. It
becomes expensive only if the session journal was not kept and you have to recall things. Take the frame
from the `.claude/ritual.md` OF THE WORK. WHICH WORK: the one this session's intake named — the handoff
path `open` was given. No intake ran this session — ask the author in one line which work is closing, and
only with no answer does the current directory become the subject. Every path below (journal, archive,
baseline), the push policy and every git command come from that frame.
WORK THE AUTHOR GAVE THIS CONSOLE OUTSIDE THE STREAM does not change which work is closing: its state goes into a
document in the folder it belongs to, and the handoff carries one section with the link, its open ends and his words.

A session that has no work at all — a one-off in a directory that has no ritual — writes NO frame and no
handoff: close it with `ctx.py done <session id> <stream> -` and stop there. No file — create it yourself from
`~/.claude/kit/templates/ritual.md`, filling in everything that
can be established by reading the repository, and ask the author only about what cannot be derived from
there (pushing, the project's main document, the streams, the last verified version).

WORKING MODE: do NOT turn plan mode on. The ritual must be carried to the end without the author's
participation — he may be away from the machine, and a session hanging on a confirmation loses both time
and context window. A new request of his that arrives once the closing has begun does not reopen the work: it
goes first in the vector, in his words, he is told so in one line, and the closing is finished.
Where the work's frame and this skill differ — a commit trailer, a path, an order — the frame wins.
- ADDITIVE work (journal, handoff, DAG, memory, vector, writing what was missed into the docs) — do it
  IMMEDIATELY, asking nothing. What is not written is recoverable by nothing; what is written serves the
  next reader, not the work retold (global rules, «Speaking to the author»). A check added to the product
  is a change, not a note. Long texts — the handoff, the DAG, a friction entry — go through the
  file-writing tool, not a shell heredoc: a heredoc executes backticks and `$` unless its delimiter is
  quoted, eats backslashes, and may break on a text of several kilobytes.
- COMMITS, amends and squashes — also without asking: history is kept logical rather than breeding dozens
  of entries. EVERY git command runs in the repository OF THE WORK. Committing into the neighboring one
  the console happens to stand in is worse than reading its frame by mistake — a wrong read is undone by
  reading again, a wrong commit is in someone else's history.
- PUSHING — only if the project policy in `.claude/ritual.md` allows it. Forbidden by default:
  incremental noise must not travel into the repository past the versions the author expects.

THREE LEVELS (the boundary is loose but recognizable) — and ALL three must be used correctly:
1. PUBLIC — for an outside audience (results, conclusions, boundaries; zero process).
2. SESSION — ideas, state, the unfinished; in the repository, but not announced.
3. The agent's MEMORY (+ git-ignored temp) — not the course of the project, but the agent's behavior,
   Bayes, process.

"CLOSED" = a formally named boundary with a reason — a result, not a hole. "To close" ≠ "to invent an
explanation where there is a boundary" and ≠ "to remove the boundary". The real REMAINDER is what lives
ONLY in the dialogue. A piece's states: (A) on paper and named with a reason · (B) on paper, not in the
public level — a follow-up · (C) only in the dialogue — catch it NOW.

PHASE 0 — orientation: the project's actual layout across the three levels (which files go where).

PHASE 0.5 — THE JOURNAL FIRST. Read THIS session's journal (where the work's frame puts it; by default
`.claude/journal/`, skill mark). The entries
were made as things happened; your present recollections are after the fact. On a divergence the journal is
right, and your version is a hypothesis to be checked in the files. The journal is raw material, not a
finished handoff: it removes the dependence on memory, but all the work below you do again and in full. An
empty journal is a finding in itself — say so at the gate.

PHASE 1 — THE LAYOUT ACROSS LEVELS (the core). Every piece of the session's knowledge → its correct level,
by type:
- A RESULT, a conclusion, a boundary stuck in memory (lvl 3) or in a draft (lvl 2) → RAISE it into the
  public doc (lvl 1) IN PLACE. Fix gaps IN the main document, do not shove them into memory.
- Process, Bayes, agent behavior that has seeped into a public or session doc → LOWER it into memory.
- A live idea or state with no place → a session doc.
The goal is not "where does the new thing go", but that ALL of the session's knowledge sits at its own
level.

PHASE 2 — THE EQUIVALENCE TEST (the deletion gate, judged at the level of the public doc). Is a fresh agent
that has read ONLY the public docs equivalent — for CONTINUING the work (goals, intent, frame, no
regression) — to an agent that has also read the drafts slated for deletion? Wherever it is not equivalent,
you did not raise it all the way: raise it into the project's main document BEFORE deleting, in place, not
into memory. Method: write out what the "full" one knows and what the "public-only" one does not.

PHASE 3 — THE CAUSAL DAG (what carries "me" over into the new agent):
- NODES (links, ideas, states, what was touched) · EDGES from→to with a justification and a type
  {enrichment | confirmation | refutation | rollback | replacement} · NEGATIVE edges are MANDATORY: where
  the work came from and why it was wrong — the proof of the path.
- The INTENT on the load-bearing edges: why the author saw it this way, in his own words. That is exactly
  what gives "me".
- RELIABILITY where it is not obvious: [measurement] — a recompute command exists and was run on this state · [inference] — my
  interpretation · [stated] — the author's position · [unverified] — taken on faith from a past handoff.
- lossy on node content, lossless on topology: collapse a heavy derivation down to its arguments and
  references; an edge and an intent — NEVER. Phrase it AS IT WAS DECIDED in the dialogue, do not
  reinterpret.
This session's DAG, journal and handoff go into the archive OF THE WORK — the journal MOVES there, no
working copy stays behind — at the place and under the naming its frame specifies (by default `.claude/sessions/<date>-<stream>/` plus an entry in the index
under the stream's name; a repository with one stream may say it keeps no index, and then none is
created). Two closings on one day must not collide by name: check the directory ON DISK, not from
memory, and a second closing of the same stream on one day takes a suffix.

THE DATE OF THE ARCHIVE IS THE DATE OF THIS SESSION'S JOURNAL — the day the session BEGAN, and read off
the machine (`date +%F`, or `Get-Date -Format yyyy-MM-dd` in PowerShell), never off your own sense of it.
A session that started yesterday and ran through the night keeps yesterday: the archive and the journal
are the same session and carry the same date. The closing is the point where the estimate has drifted
furthest, and a forward-dated archive breaks the order of the provenance and collides with the closing of
the day it stole. `ctx.py done` refuses when the HANDOFF PATH — its file name or the directory holding it
— carries a date that has not come yet or a date that does not exist. That is all it checks: the names of
the DAG, of the journal and of the index are yours, and an undated path is not checked at all.

EARLIER ARCHIVES ARE NOT REWRITTEN. They are the provenance the author sends an agent back to when it
starts repeating the same mistakes.

PHASE 4 — WHAT PROGRESS IS MEASURED FROM (do not skip it, this is the main source of drift).
The basis is the last version PINNED by the author (`.claude/BASELINE.md` OF THE WORK, skill pin), NOT the state at the
start of this session and not the result of the previous one. Everything laid down after the mark is draft,
including the work of past sessions. Separate them explicitly and do not mix:
- PROGRESS on the planned top-level goals — relative to the mark;
- HOUSEKEEPING: the noise agents introduced after the mark, and the curing of it. This is NOT an
  achievement and NOT progress. Repairing what you broke yourself returns to zero rather than moving
  forward, and it has no place among the report's highlights.
The mistake every next agent makes: it takes the start of its own session as the reference point, sees the
difference and declares it progress. Over a dozen such sessions the project drifts sideways amid upbeat
reports. If there is no progress on the planned goals — write exactly that, in exactly those words.

PHASE 5 — Bayes corrections (what NOT to reopen) → memory: the agent's recurring blind spots; the author's
protected positions (decided, no flip-flopping); the named boundaries. WARN SEPARATELY: "done /
not-done" is NOT to be read as "the author left it unfinished, it must be attacked" — distinguish a named
boundary (do not touch) / something parked with a reason / item B (finish it properly). When in doubt —
finish it, do not attack.
WHERE IT LANDS: the base memory is read by every opening of every stream, so it takes only a rule of
behavior every agent needs — the rule as the right action, its Why, its How to apply. A rule, an
epistemic or a vision that holds for one stream goes to that stream's layer; the incident that taught it,
dates, run ids and quotes that only prove history go to the archive beside it, linked; the state of the
work goes to the handoff, not to memory. A memory file holds one situation (or one cluster of rules that
govern every step); its description and its index line say when to open it and what is inside. It goes
under «on opening» only if it governs every step or its situation arises in most sessions of that layer;
otherwise under «by situation», with its trigger.

PHASE 6 — THE FORWARD VECTOR: first the idea the work serves and why it must hold, as you derived it (not a
quote), and how the next step serves it — a vector without its why is the next agent's narrow window; then
the open frontier and the next real task; what is parked WITH A REASON; the
gates and conditions; the goals that must not sag.
EVERY TASK THE VECTOR CARRIES CARRIES ITS STATEMENT, not only its process («fixing X, waiting for Y»):
the author's words verbatim, with the question they answered — never a retelling, a retelling shifts the
meaning — what counts as solved, and how the current work leads there. Work no statement asks for — a
crutch imitating a solution — is named as such, not carried on. Where the work lives in a task system, the
statement lives in the task: a correction of the author that changes what the result must be goes into
the task's description or criteria in the same move, in his words, not only into the journal — through
that system's own move for changing a task, a deliberate act, never a quiet note; a task someone else
issued gets that system's objection, carrying his words. The handoff points at the task; the project's
frame names the system's moves. The why you derive; the what you
quote. NAME SEPARATELY EVERY OBLIGATION LEFT WAITING ON THE
AUTHOR'S ANSWER — a pin he has not confirmed, an edit he has not looked at, a step that stands behind a
gate. It is nobody's until it is written down: this kit itself carried an unset mark and an uninstalled
edit across sessions for exactly that reason. The top-level goals remain the planned ones, not the
ones that surfaced along the way.

PHASE 7 — VERIFICATION AGAINST THE FILES: check what you are writing out against what is REALLY in the
files — open the persisted state, do not trust your own claim. Check that every reference in the handoff
resolves (the file exists, the line is the right one, the command reproduces). Simulate it: will an agent
with no context reconstruct the path, the goals and the intent from what has been written out alone? Holes
and contradictions — as a list, without papering over.
YOUR BACKGROUND TASKS — list them: your own tasks, not the system's processes. Each is either stopped,
or left running on purpose with its acceptance made mechanical — the output path and the command that
checks it go into the handoff; one the environment stopped and that was not started again goes there as
stopped, with the command that restarts it. Subagents and background commands outlive `/clear` and report into
the next session of this console; only a restart of the machine or of the console ends them.
NOTHING RUNNING HOLDS THE CLOSING BACK, a critic included: a session that waited for a verdict first was
cleared before its closing was recorded, and the next one was opened on nothing. Write the handoff with
the piece named as not judged — the critic's brief, what it judges, where its verdict lands — and record
the closing. A verdict that comes before `/clear` is folded in at the re-check; one that comes after is the next
session's to weigh, or to run again if it was lost. A verdict on a state your later edits changed judges that
older state and is weighed as such.
ADDRESSES ALREADY GIVEN TO THE AUTHOR to look at — a local server, a page — are opened once more: a dead one is
raised again or named to him as dead.

PHASE 8 — CLEANUP (without asking, together with writing the new material): clear out what genuinely will
not be of use again — superseded drafts, stale pieces of memory, duplicates; update the indexes, do not
merely append to them. An index that is loaded only up to a limit is measured against it at every
closing — what the limit cuts off is the tail, the newest rules: past it, or with no split into «on
opening» and «by situation», merge kindred entries and move what is bound to a situation under «by
situation» before adding more.
DO NOT TOUCH: rejected branches and the reasons for the rejections (that knowledge stays current forever),
past sessions' journals and DAGs (provenance), the named boundaries. Git will not bring untracked files
back — name such deletions out loud.

PHASE 9 — COMMIT. FIRST THE BASE — THE NEAREST OF: the last commit not made by this session, the last
pushed commit, the commit the last mark in `.claude/BASELINE.md` points at, and any commit something
names — an artifact of the repository (a provenance field, a snapshot, a floor) or a record kept outside
git. This session's own handoff is no reason to keep commits apart: fold first, then write the hashes into
it. The base is HEAD — the usual case wherever neighbors commit or work is pushed as
it goes — nothing to fold, commit on top. Only above the base, and only when `git log` run right then
shows every commit there to be YOUR OWN, are they reduced to ONE logical entry — an amend, or
`git reset --soft <base>` and a single commit on top; a rewrite the environment refuses is asked of the
author as that one action, and until he does it the commit stands on top. Earlier sessions' and neighbors' commits are not yours to fold: a reset past a
mark destroys the tag and the diff every later count is measured from, past a push it rewrites what
others already have, past a named commit it orphans the reference. Public style of message, about the
result, without process, Co-Authored-By. In a public repository neither the message nor the content
carries the person or the other projects the work serves — no quotes, records, incidents or «the user
likes»: the mechanism stays abstract, and the message states what changed and why, not how the session
went. With a live neighbor in the repository: only explicit paths,
`commit --only`, `log` and `status` immediately before committing, no history rewriting while the neighbor
has not been stopped. Pushing — only if the project policy allows it.

PHASE 10 — FRICTION WITH THE RITUAL: if during the session the wording of a skill or of the watchdog got in
the way, led you past the point or did not cover the case — append an entry to `~/.claude/kit/FEEDBACK.md`
(what was said, what came out, what was missing). This is the only channel through which the author learns
about defects in the ritual: the watchdog fires without him. Do not write proposals of "how it should be";
the kit-review skill derives those from recurrence.

SILENCE THE WATCHDOG — BEFORE the gate, in the same turn as the last commit, not after:
`python "$HOME/.claude/kit/bin/ctx.py" done <session id> <stream> <path to the handoff you just wrote>`
(the id was given at session start). All three values are required and the call refuses without them: they
are what the next agent is opened with, and a bare name is resolved through the CURRENT directory's ritual,
so a work living outside it would be unreachable. Wrote no handoff at all — say so with `-` rather than
inventing a file.
THE ORDER MATTERS AND IT IS NOT COSMETIC: the gate below says STOP, and a call left on the far side of a
STOP does not happen. The session would then never be marked closed, the re-check would never come, and
after the `/clear` the next agent would be told nothing.

GATE — present it: (1) the map of the layout across the levels and the verdict of the equivalence
test, (2) the DAG with intent and negative edges, (3) progress relative to the PINNED version, and
separately the housekeeping curing of noise, (4) the holes from phase 7, (5) the Bayes corrections, (6) the
forward vector. Everything is already written and committed — the author is not unblocking the work, he is
checking that the state is reproducible. Do not wait for him here: the closing is recorded, so the re-check
below arrives on the same turn, and it is the last thing the session does.

ONE re-check pass will come right after the closing is recorded — do not argue with it and do not skip it: on a filled
context window your own write-up systematically leaves things unwritten, and this is the only cheap way to
catch them. WHAT THE RE-CHECK FIXES GOES INTO THE SAME COMMIT, by amend — only while `git log -1` still shows your
closing commit, it is not pushed and no neighbor is live in the repository; otherwise into a commit of
its own on top. Fixes left in the working tree travel into the next session as somebody's unexplained
noise.

HAVING FINISHED the re-check, tell the author two things and nothing else: what the re-check corrected (or
that it corrected nothing), and that the closing went through — press `/clear`; a stream that ended for good
(merged into another, finished) says instead that no next agent opens it.
Nothing else is required of him — the intake will start with his very next message, and what he sees will
already be the gate.
Until the switch, make no new decisions: the handoff is written, and anything you decide beyond it on a
filled context window will not get into it. If the author keeps working in this console instead of
pressing `/clear`, that is a new session of the same work: a new journal with its own slug (skill mark),
closed on its own. That closing starts from every message of his since the previous one, read in the transcript and not
from memory — a verdict of his that never reached the journal is found nowhere else — and its handoff takes over what
the previous one left undone, so that one handoff is enough to open the work.

FLEXIBILITY: this is ordinary logic, not dogma; if the task does not fit — surface it and adapt, do not
autopilot.
