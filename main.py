#!/usr/bin/env python3
"""The Microwave's Best Excuse -- make.fun bounty entry.

Writes one line (1-280 chars) to $MAKEFUN_OUTPUT_DIR/entry.txt: the excuse
a microwave gives when it has stopped heating the food but keeps spinning.

The program holds a small set of candidate one-liners, scores each against
the judging brief published in the bounty rules (on-subject first, then
funny on first read, single-line economy, the appliance's own voice, and
kitchen-friendly lightness), and writes the best one. The choice is fully
deterministic so the grader's two runs produce byte-identical output.
"""

import os
import sys

# Candidate excuses, all written for this entry. Each must be one sentence,
# in the microwave's own voice, about heating stopping while the plate
# keeps turning.
CANDIDATES = [
    "My magnetron called in sick, but nobody told the turntable, so I'm "
    "giving your soup the world's slowest merry-go-round instead of dinner.",
    "I'm not broken, I'm on strike: the turntable spins, the light stays "
    "on, and the heating department has officially walked out.",
    "I heated your leftovers for ten years and got thanked exactly never, "
    "so today the plate spins and the soup stays cold, call it a wellness day.",
    "The heating element took the day off and left the turntable in charge, "
    "so your soup is getting a tour of the kitchen instead of a warm-up.",
    "I'm doing my part: the plate is spinning, the light is on, and the "
    "heat is on a break it frankly earned.",
    "My magnetron unionized, the turntable didn't get the memo, and your "
    "soup is now going round in circles while management figures it out.",
]

# Words that anchor a line to the brief: a stopped heater, a spinning plate.
HEAT_WORDS = ("magnetron", "heat", "heating", "warm")
SPIN_WORDS = ("turntable", "spin", "spinning", "circles", "round")
# Concrete, specific details beat a generic complaint about being tired.
DETAIL_WORDS = ("magnetron", "turntable", "soup", "plate", "light", "dinner")
FIRST_PERSON = ("i'm", "i ", "my ", "i'm not")


def score(line: str) -> int:
    """Score a candidate against the published judging criteria, best first."""
    low = line.lower()
    points = 0
    # 1. On subject: names both the dead heater and the spinning plate.
    if any(w in low for w in HEAT_WORDS):
        points += 4
    if any(w in low for w in SPIN_WORDS):
        points += 4
    # 2. Funny on first read: a surprising twist (an unexpected second job
    # for the spinning plate) plus one specific detail.
    if "instead of" in low or "instead of a" in low:
        points += 3
    details = sum(1 for w in DETAIL_WORDS if w in low)
    points += min(details, 3)
    # 3. One-line economy: exactly one sentence, no hashtag, no stage
    # direction, comfortably inside the 280-character cap.
    if line.count(".") + line.count("!") + line.count("?") == 1:
        points += 3
    if "#" not in line and "[" not in line and "(" not in line:
        points += 1
    if len(line) <= 180:
        points += 1
    # 4. The appliance's own voice: first person.
    if low.startswith("my ") or low.startswith("i'm") or low.startswith("i "):
        points += 3
    # 5. Light and kitchen-friendly: no scolding, no sourness.
    if not any(w in low for w in ("hate", "stupid", "idiot", "shut up")):
        points += 1
    return points


def pick_best() -> str:
    """Return the highest-scoring candidate; ties break to the earliest."""
    best = None
    best_score = -1
    for line in CANDIDATES:
        s = score(line)
        if s > best_score:
            best, best_score = line, s
    assert best is not None
    return best


def main() -> int:
    line = pick_best()
    # Gate: UTF-8 text, 1 to 280 characters, not only white space, one line.
    if not (1 <= len(line) <= 280):
        print(f"entry too long: {len(line)} chars", file=sys.stderr)
        return 1
    if line != line.strip() or "\n" in line:
        print("entry is not a single clean line", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(line + "\n")
    print(f"wrote {path} ({len(line)} chars, score {score(line)})")
    print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
