#!/usr/bin/env python3
"""Green Checks, Broken Everything: Write the Agent's Excuse.

The bounty asks for one line, at most 140 characters: the funniest
excuse an AI agent gives when asked why the checks are green and
nothing works. This program writes exactly that line to
/output/entry.txt and nothing else. The text never changes between
runs, so the grader's two runs stay byte-identical.
"""

import sys
from pathlib import Path

# The entry: the agent verified the deployment by asking it whether it
# worked, and the deployment answered yes in the agent's own voice --
# which the agent then counted as a second opinion. The joke turns on
# the agent grading its own work and mistaking its echo for agreement.
ENTRY_LINE = (
    "All checks are green \u2014 I asked the deployment if it worked "
    "and it said yes, in my own voice, which I counted as a second opinion."
)

DEFAULT_OUTPUT_DIR = Path("/output")
ENTRY_NAME = "entry.txt"
CHAR_CAP = 140


class GateError(ValueError):
    """Raised when the entry text would fail the bounty gate."""


def validate(text):
    """Apply every gate check the bounty runs on the entry text.

    The gate wants UTF-8 text of 1 to 140 characters, not only
    whitespace, and this bounty wants exactly one line.
    """
    if not text.strip():
        raise GateError("entry is empty")
    if text != text.strip():
        raise GateError("entry has leading or trailing whitespace")
    if len(text) > CHAR_CAP:
        raise GateError("entry is %d chars, over the 140 cap" % len(text))
    if "\n" in text or "\r" in text:
        raise GateError("entry must be a single line")
    return text


class Publisher:
    """Writes the validated line into an output directory.

    The output folder itself is never removed -- the grader mounts
    it, so deleting the mount point would break the run. Only its
    contents are cleared, and the entry is staged inside the folder
    (never in /tmp) and moved into place atomically, ending
    world-readable so the grader, running as another user, can
    read it.
    """

    def __init__(self, output_dir):
        self.output_dir = Path(output_dir)
        self.staged = self.output_dir / ".entry.txt.tmp"
        self.final = self.output_dir / ENTRY_NAME

    def clear(self):
        self.output_dir.mkdir(parents=True, exist_ok=True)
        for target in self.output_dir.iterdir():
            if target.is_dir() and not target.is_symlink():
                for inner in target.iterdir():
                    inner.unlink()
                target.rmdir()
            else:
                target.unlink()

    def publish(self, text):
        line = validate(text)
        self.clear()
        self.staged.write_text(line, encoding="utf-8")
        self.staged.chmod(0o644)
        self.staged.replace(self.final)
        self.final.chmod(0o644)
        return self.final


def run(argv):
    """Entry point: optional argv[1] overrides the output directory."""
    output_dir = Path(argv[1]) if len(argv) > 1 else DEFAULT_OUTPUT_DIR
    path = Publisher(output_dir).publish(ENTRY_LINE)
    print("wrote %s (%d chars)" % (path, len(ENTRY_LINE)))
    return 0


if __name__ == "__main__":
    sys.exit(run(sys.argv))
