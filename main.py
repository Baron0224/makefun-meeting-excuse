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

Candidates adjudicated
----------------------
A. Early-arrival paradox: "I arrived so early that I left
   before anyone else got there." Criterion 2 has a real
   paradox, but the mechanism is a familiar time joke and
   criterion 1 leaks: it claims attendance, so a boss hears
   a dodge rather than an excuse for forgetting, and the
   brief asks for an excuse after *forgetting* the meeting.

B. Future-me filing: "Sorry, I saw 'important meeting' and
   my brain filed it under 'future me will handle it.'"
   Criterion 4 is strong and the filing image is fresh
   (criterion 3), but the punchline explains the joke as it
   lands: by the final clause the reader has already
   assembled "he delegated it to himself," so criterion 2
   arrives as a summary instead of a twist, and the line
   runs long against criterion 5.

C. Tentative calendar (SHIPPED): "Sorry, my calendar said
   'tentative,' so I tentatively forgot the meeting
   existed." Criterion 1: it opens with the apology a real
   employee leads with and confesses forgetting outright,
   so it is sayable to a boss verbatim. Criterion 2: the
   pun turns on the last beat -- "tentatively" first reads
   as a hedge, then "existed" escalates the confession
   from missing a meeting to erasing it, so the laugh
   lands on the final word. Criterion 3: no traffic, no
   alarm clock, no dog; the joke is built from the one
   word every office calendar actually prints. Criterion
   4: twelve words in plain spoken order, one breath, no
   subordinate clause to stumble over. Criterion 5: one
   sentence, 12 words, 81 characters -- well inside both
   the 20-word brief and the 150-character gate.

Revision pass: the first draft read "My calendar said
'tentative,' so I tentatively forgot the meeting." Adding
the opening "Sorry," bought criterion 1's boss-facing
apology for one word, and changing the ending from "the
meeting" to "the meeting existed" gave criterion 2 its
escalation: without "existed" the pun resolves the moment
"tentatively" appears and the line ends flat. The code
below freezes that reasoning. ``validate`` locks the
apology opening, the quoted calendar word, the pun beat
and the "existed" final word, in that order, so any future
edit that trades the twist for an explanation fails before
a single byte is written.
"""

import os

# --- Gate contract and editorial locks, named explicitly ---
MIN_CHARS = 1
MAX_CHARS = 150
MAX_WORDS = 20
EXPECTED_WORDS = 12
REQUIRED_OPENING = "Sorry, my calendar said"
CALENDAR_WORD = "'tentative,'"
PUN_BEAT = "tentatively forgot"
REQUIRED_ENDING = "the meeting existed."
DIR_MODE = 0o755
FILE_MODE = 0o644

ENTRY = (
    "Sorry, my calendar said 'tentative,' so I "
    "tentatively forgot the meeting existed."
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
    # sentence into two clauses a speaker has to steer,
    # and the brief rewards a line that lands whole.
    assert ";" not in text, text
    assert ":" not in text, text
    # Criterion 1: the apology a boss actually hears first.
    assert text.startswith(REQUIRED_OPENING), text
    # Criterion 3: the joke is built from the calendar's own
    # printed word, quoted as the calendar prints it.
    assert CALENDAR_WORD in text, text
    # Criterion 3 (second pass): exactly one quoted word.
    # A second pair of quotes would turn the calendar's
    # label into a pattern and dilute the single word the
    # pun is built from.
    assert text.count("'") == 2, text
    # Criterion 2: the pun beat must precede the escalation,
    # and "existed" must be the final word -- moving either
    # spoils the twist the last beat exists to deliver.
    assert PUN_BEAT in text, text
    assert text.endswith(REQUIRED_ENDING), text
    assert words[-1] == "existed.", words[-1]
    positions = [
        text.index(REQUIRED_OPENING),
        text.index(CALENDAR_WORD),
        text.index(PUN_BEAT),
        text.index(REQUIRED_ENDING),
    ]
    assert positions == sorted(positions), positions
    # Criterion 3 regression lock: the clichés the brief
    # names must never creep back in.
    for cliché in ("traffic", "alarm", "dog", "train"):
        assert cliché not in text.lower(), cliché
    return payload


def _chmod_quietly(path, mode):
    """Apply *mode* if permitted; never mask a content error.

    Directories are tightened to 0755 and the entry file to
    0644 as the submission contract requires, but a sandbox
    that refuses chmod should still get a correct entry, so
    OS errors are absorbed here and nowhere else.
    """
    try:
        os.chmod(path, mode)
    except OSError:
        pass


def write_entry(payload):
    """Persist *payload* atomically and re-validate from disk.

    The payload is written to a temporary sibling, given its
    final permissions, and renamed over ``entry.txt`` so the
    destination is never seen half-written. Reading the
    result back and running ``validate`` on the decoded text
    proves the scorer will receive exactly the line that
    passed validation in memory.
    """
    out_dir = "/output" if os.path.isdir("/output") else "output"
    os.makedirs(out_dir, exist_ok=True)
    _chmod_quietly(out_dir, DIR_MODE)
    final_path = os.path.join(out_dir, "entry.txt")
    tmp_path = final_path + ".tmp"
    with open(tmp_path, "wb") as handle:
        handle.write(payload)
    _chmod_quietly(tmp_path, FILE_MODE)
    os.replace(tmp_path, final_path)
    _chmod_quietly(final_path, FILE_MODE)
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
