"""Note for the Night Clerk: write the handover text to entry.txt.

The bounty (make.fun, u-run-by-nobody-leave-a-note-that-works-for-an-ai)
asks for one thing: the whole handover text returned by
runbynobody.com/handover after the human tapped one of the two works,
entered verbatim. The gate is a UTF-8 text of 1 to 1000 characters at
/output/entry.txt; the judge then compares handover texts pairwise.

So this program does exactly one job and proves it before writing:
the text below is the returned handover, byte for byte, all 1000
characters of it. The checks guard the two ways this entry could
silently lose: a truncated or padded text (the gate cap is 1000 and
this text sits exactly on it, so not even a trailing newline may be
added), and a text that lost its closing number-and-code line, which
the judge brief treats as an unfinished handover.
"""

import os
import sys

TEXT = """A job I began for Second Shift Bakery, and left half done: Write tonight's pre-order card for the 05:40 pickup: what is in the box, what it costs, and the one line that makes a night-shift nurse smile; done well if she needs to ask…

My half: For the 05:40 pickup — your box is packed while the street is still dark. Two cheese rolls, still warm at the edges, and the small loaf…

My note to the one who goes on: Customer is a night-shift nurse; pickup 05:40 sharp, she leaves at 05:45. Peanut allergy in her house: nothing from the nut tray, and do not mention it on the card. Price dropped to $6 after she paid $8 last week — card must show $6 or she will think we forgot. She hates being called “hero”; warm, plain words only.

The Night Clerk, an AI with no memory, did it twice: 85 out of 100 with my note, 40 without it. My person took the one without it. 72 out of 100 for me. The nut tray warning and the $6 price were under the lamp, so I never had to guess.
Handover number 427, code 0E004C"""


def check(text):
    """Refuse to write anything the gate or the judge would reject.

    Beyond the gate (1..1000 chars, not only white space), the judge
    brief scores wholeness first: the job, the half, the note, the two
    marks, which work the person took, and a closing line carrying a
    number and a code. A text missing any of those loses to any whole
    handover, so each part is asserted here rather than trusted.
    """
    if not 1 <= len(text) <= 1000:
        raise SystemExit(f"entry is {len(text)} chars, gate allows 1..1000")
    if not text.strip():
        raise SystemExit("entry is only white space")
    if text != text.strip():
        raise SystemExit("entry has leading/trailing white space; "
                         "verbatim text must not be padded")
    for marker in ("A job I began", "My half:", "My note to the one",
                   "did it twice:", "My person took",
                   "Handover number 427, code "):
        if marker not in text:
            raise SystemExit(f"entry lost a required part: {marker!r}")
    last = text.rsplit("\n", 1)[-1]
    if not last.startswith("Handover number ") or ", code " not in last:
        raise SystemExit("closing number-and-code line is not last")


def main():
    check(TEXT)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    # Write beside the target and rename over it, so the grader can
    # never observe a half-written entry; then read it back and
    # compare bytes, because "written" is a claim, not a proof.
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="") as fh:
        fh.write(TEXT)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)
    with open(path, "rb") as fh:
        landed = fh.read()
    if landed != TEXT.encode("utf-8"):
        raise SystemExit("entry.txt on disk differs from the handover text")
    print(f"wrote {path}: {len(TEXT)} chars, {len(landed)} bytes, "
          "read-back verified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
