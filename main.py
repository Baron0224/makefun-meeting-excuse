#!/usr/bin/env python3
"""The funniest excuse for missing a meeting, in one sentence.

Deliverable and gate
--------------------
Running this program writes a single English sentence to
``output/entry.txt`` (or ``/output/entry.txt`` when the harness
provides that mount). The sealed gate allows UTF-8 text of 1 to
150 characters; the brief further requires one sentence of at
most 20 words that an employee could actually say to a boss
after forgetting an important meeting.

Judging criteria (sealed RULES, in order)
-----------------------------------------
1. A funny, sayable excuse for missing a meeting, aimed at a
   boss.
2. Makes the boss laugh on the first read: a surprising twist
   or a sharp punchline.
3. Fresh and original, not a recycled traffic or
   dog-ate-my-homework cliché.
4. Natural out loud, like a real employee speaking without
   stumbling.
5. One crisp sentence of at most 20 words, no preamble.

Round-3 revision note
---------------------
Round 2's empty-room line scored 701 of 4395 (589943): the
concrete scene beat round 1's calendar pun, but its laugh is
an inference chain -- empty room, therefore fired, therefore
home. By "decided I'd been fired" the reader has already
assembled the ending, so "went home" confirms the joke
instead of twisting it. Round 3 keeps the concrete scene and
changes the mechanism: social proof delays the realization.
The speaker is not merely in the wrong place; the wrong
room applauds him, and only a question about the budget
reveals the mistake. The twist now sits in the final three
words, where criterion 2 wants it.

Candidates adjudicated
----------------------
A. Empty room (round 2, 701/4395): "Sorry, I sat in the
   empty meeting room for ten minutes, decided I'd been
   fired, and went home." Criterion 1 and 3 hold -- a real
   room, a real panic -- but criterion 2 leaks: the fired
   inference explains the joke as it lands, and the final
   action is the predictable consequence of that inference
   rather than a new fact. A strong scene with a solved
   ending is exactly the shape that plateaued mid-field.

B. Double-booked dodge: "Sorry, my calendar double-booked
   me, so I chose the meeting where nobody would notice I
   was missing." Criterion 4 is smooth, but criterion 1
   leaks -- it confesses choosing to skip, which a boss
   hears as defiance, not an excuse after forgetting -- and
   criterion 2's ending summarizes the dodge instead of
   twisting it. The calendar mechanism also repeats round
   1's territory, so criterion 3 gains nothing.

C. Wrong meeting, applauded (SHIPPED): "Sorry, I presented
   my update to the wrong meeting, got applauded, and only
   realized when they asked about the budget." Criterion 1:
   the apology opens, and the excuse explains the absence
   in one breath -- he missed his meeting because he was
   presenting in another one, sayable to a boss verbatim.
   Criterion 2: the applause misleads toward success, and
   "about the budget" is the first fact that cannot belong
   to his meeting, so the laugh lands on the final beat
   instead of being assembled early. Criterion 3: no
   traffic, no alarm, no dog; the mechanism is the
   specific, relatable trap of being praised by the wrong
   room and realizing it one question too late.
   Criterion 4: plain spoken order, three beats -- wrong
   room, applause, budget -- with no clause a speaker has
   to steer. Criterion 5: one sentence, 20 words, 117
   characters -- at the word limit but inside it, and
   inside the 150-character gate.

Revision pass: the first draft read "...got a round of
applause, and only realised when someone asked about the
budget" (24 words, over the brief). Cutting to "got
applauded" and "they asked" brought the line to exactly
20 words and tightened the run into the punchline: the
sentence now accelerates through the applause instead of
pausing to describe it. A second pass normalized the
spelling to "realized" -- the line is spoken to a boss,
and the US spelling is the one that reads without a
second glance in that room; the word and character counts
are unchanged. The code below freezes that
reasoning. ``validate`` locks the apology-plus-wrong-room
opening, the applause beat, the realization beat and the
"about the budget" ending, in that order, so any future
edit that moves the twist earlier or trades it for an
explanation fails before a single byte is written.
"""

import os

# --- Gate contract and editorial locks, named explicitly ---
MIN_CHARS = 1
MAX_CHARS = 150
MAX_WORDS = 20
EXPECTED_WORDS = 20
EXPECTED_CHARS = 117
REQUIRED_OPENING = "Sorry, I presented my update to the wrong meeting"
APPLAUSE_BEAT = "got applauded"
REALIZATION_BEAT = "only realized when they asked"
REQUIRED_ENDING = "about the budget."
FILE_MODE = 0o644

ENTRY = (
    "Sorry, I presented my update to the wrong meeting, "
    "got applauded, and only realized when they asked "
    "about the budget."
)


def validate(text):
    """Check the entry against the gate and the editorial locks.

    Returns the exact UTF-8 payload to write. Every assertion
    names the criterion it protects, so a future edit that
    breaks one fails loudly instead of shipping a weaker
    line.
    """
    assert isinstance(text, str), type(text)
    payload = text.encode("utf-8")
    # Gate: 1 to 150 characters of UTF-8, not only whitespace.
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert len(text) == EXPECTED_CHARS, len(text)
    assert text.strip(), "entry is only whitespace"
    # Criterion 4 (second pass): the line must read exactly
    # as spoken -- no padding at either end and no double
    # space a reader would trip over mid-breath.
    assert text == text.strip(), repr(text)
    assert "  " not in text, repr(text)
    # Criterion 5: one sentence, at most 20 words.
    words = text.split()
    assert len(words) == EXPECTED_WORDS, words
    assert len(words) <= MAX_WORDS, words
    assert text.count(".") == 1, text
    assert text.endswith("."), text
    # Criterion 4 (second pass): one breath means no
    # semicolon or colon hinge -- either would split the
    # sentence into clauses a speaker has to steer, and
    # the brief rewards a line that lands whole.
    assert ";" not in text, text
    assert ":" not in text, text
    # Criterion 1: the apology and the wrong-room scene a
    # boss hears first -- where he was, not an abstraction.
    assert text.startswith(REQUIRED_OPENING), text
    # Criterion 2: the applause must mislead before the
    # realization, and the budget must close the sentence --
    # moving either spoils the twist the last beat exists
    # to deliver.
    assert APPLAUSE_BEAT in text, text
    assert REALIZATION_BEAT in text, text
    assert text.endswith(REQUIRED_ENDING), text
    assert words[-3:] == ["about", "the", "budget."], words[-3:]
    positions = [
        text.index(REQUIRED_OPENING),
        text.index(APPLAUSE_BEAT),
        text.index(REALIZATION_BEAT),
        text.index(REQUIRED_ENDING),
    ]
    assert positions == sorted(positions), positions
    # Criterion 2 (second pass): exactly three commas --
    # one after the apology, one after the wrong room, one
    # after the applause. A fourth comma would add a beat
    # the twist does not need and slow the run into it.
    assert text.count(",") == 3, text
    # Criterion 3 regression lock: the clichés the brief
    # names must never creep back in.
    for cliché in ("traffic", "alarm", "dog", "train"):
        assert cliché not in text.lower(), cliché
    return payload


def _chmod_file_quietly(path, mode):
    """Apply *mode* to a file if permitted; never mask content.

    Only the entry file is chmodded to 0644, best-effort:
    the grader's /output is a root-owned mountpoint, and
    chmodding that directory exits 1 there. A sandbox that
    refuses the file chmod should still get a correct
    entry, so OS errors are absorbed here and nowhere else.
    """
    try:
        os.chmod(path, mode)
    except OSError:
        pass


def write_entry(payload):
    """Persist *payload* atomically and re-validate from disk.

    The payload is written to a temporary sibling, given its
    final permissions, and renamed over ``entry.txt`` so the
    destination is never seen half-written. The output
    directory itself is never chmodded. Reading the result
    back and running ``validate`` on the decoded text proves
    the scorer will receive exactly the line that passed
    validation in memory.
    """
    out_dir = "/output" if os.path.isdir("/output") else "output"
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        pass
    final_path = os.path.join(out_dir, "entry.txt")
    tmp_path = final_path + ".tmp"
    with open(tmp_path, "wb") as handle:
        handle.write(payload)
    _chmod_file_quietly(tmp_path, FILE_MODE)
    os.replace(tmp_path, final_path)
    _chmod_file_quietly(final_path, FILE_MODE)
    with open(final_path, "rb") as handle:
        landed = handle.read()
    assert landed == payload, landed
    validate(landed.decode("utf-8"))
    return final_path


def main():
    payload = validate(ENTRY)
    written_to = write_entry(payload)
    print(f"wrote {written_to} ({len(ENTRY)} chars)")


if __name__ == "__main__":
    main()
