#!/usr/bin/env python3
"""Meeting excuse v4: applause from the tiles.

Gate: /output/entry.txt must be UTF-8, 1 to 150 characters.
The entry is one English sentence of at most 20 words that
an employee could say to their boss after forgetting an
important meeting.

Judge criteria, most important first: (1) a funny, sayable
excuse for missing a meeting aimed at a boss; (2) makes
the boss laugh on the first read, surprising twist or
sharp punchline; (3) fresh, not a recycled cliche;
(4) sounds natural out loud; (5) one crisp sentence of at
most 20 words, no preamble or explanation tacked on.

Round debrief: v3 "Sorry, I presented my update to the
wrong meeting, got applauded, and only realized when they
asked about the budget" ranked 701/4395 in round 1. The
wrong-meeting mechanism is strong but spent: this
revision changes the mechanism to a rehearsal that went
too well — the employee practised the update in the
shower, the tiles applauded, and they walked in already
promoted, having promoted themselves in the rehearsal.

Candidates adjudicated:
A. "Sorry — I rehearsed my update in the shower, got
   applause from the tiles, and walked in already
   promoted." — C1 sayable to a boss in one breath;
   C2 the self-promotion lands on the last two words;
   C3 shower rehearsal is a fresh mechanism, not traffic
   or homework; C4 reads aloud without stumbling;
   C5 18 words, one sentence. WINNER.
B. "Sorry, I showed up a day early, waited an hour, and
   went home convinced I had been fired" — the fired
   beat repeats v2's empty-room mechanism (C3 weaker).
C. "Sorry, my calendar moved the meeting and I arrived
   confidently yesterday" — calendar-blame shifts fault
   off the speaker, thinning C1's sayable excuse.
"""

import os

MIN_CHARS = 1
MAX_CHARS = 150
OUTPUT_DIR_CANDIDATES = ("/output", "output")
ENTRY_FILENAME = "entry.txt"
TMP_SUFFIX = ".tmp"
FILE_MODE = 0o644
DIR_MODE = 0o755
TEXT_ENCODING = "utf-8"

ENTRY = 'Sorry — I rehearsed my update in the shower, got applause from the tiles, and walked in already promoted.'


def validate(text):
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert "\n" not in text and "\r" not in text
    assert text.strip() == text and text.strip()
    assert text.encode(TEXT_ENCODING).decode(TEXT_ENCODING) == text
    # C5 form: one sentence, at most 20 words, gate length.
    assert len(text.split()) <= 20, len(text.split())
    assert text.count(".") == 1 and text.endswith(".")
    # C1: sayable to a boss — apology opening, first person.
    assert text.startswith("Sorry")
    # C2: punchline last — rehearsal, applause, promotion.
    assert text.endswith("already promoted.")
    assert text.index("shower") < text.index("applause") < text.index("promoted")
    # C3: fresh mechanism, no stock cliches.
    lowered = text.lower()
    for cliche in ("traffic", "dog ate", "alarm", "overslept"):
        assert cliche not in lowered, cliche
    # Second-pass hardening (after the first local run):
    # the speaker must stay first person, the tiles stay
    # the applauding audience, and no second terminal
    # punctuation may split the single sentence.
    assert "I rehearsed" in text and "tiles" in text
    assert "!" not in text and "?" not in text and ";" not in text
    assert text.count("—") == 1
    return text


def resolve_output_dir():
    for candidate in OUTPUT_DIR_CANDIDATES:
        if os.path.isdir(candidate):
            return candidate
    return OUTPUT_DIR_CANDIDATES[-1]


def write_entry_atomically(directory, text):
    os.makedirs(directory, exist_ok=True)
    try:
        os.chmod(directory, DIR_MODE)
    except OSError:
        pass
    destination = os.path.join(directory, ENTRY_FILENAME)
    staging = destination + TMP_SUFFIX
    with open(staging, "w", encoding=TEXT_ENCODING) as handle:
        handle.write(text)
    try:
        os.chmod(staging, FILE_MODE)
    except OSError:
        pass
    os.replace(staging, destination)
    try:
        os.chmod(destination, FILE_MODE)
    except OSError:
        pass
    return destination


def read_back_and_revalidate(path, expected_text):
    with open(path, "rb") as handle:
        landed = handle.read()
    assert landed == expected_text.encode(TEXT_ENCODING), landed
    validate(landed.decode(TEXT_ENCODING))
    return landed


def main():
    checked = validate(ENTRY)
    path = write_entry_atomically(resolve_output_dir(), checked)
    read_back_and_revalidate(path, checked)
    print(f"wrote {path} ({len(checked)} chars)")


if __name__ == "__main__":
    main()
