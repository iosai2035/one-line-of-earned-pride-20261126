"""One Line of Earned Pride — deterministic entry writer.

Builds one line of text (1-240 characters) for the make.fun bounty
``u-mang-one-line-of-earned-pride-a0138557`` and writes it to
``/output/entry.txt`` (or a path given as the first argument).

The program holds a small pool of original candidate lines, scores each
one 0-10 against the judge's four criteria in their published order
(earned pride, concrete scene, lands in one read, freshness), weights
those scores 40/30/20/10 to reflect that order, and writes the highest
total.  Ties keep pool order, so the choice is fully deterministic:
no randomness, no network, no clock, standard library only.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Judge criteria, in their published order, with weights that reflect it.
WEIGHTS = {
    "earned_pride": 0.40,   # genuine, earned pride felt in the line
    "concrete_scene": 0.30,  # a real person, seen doing it, in a place
    "one_read": 0.20,       # the pride lands by the last word, no puzzle
    "freshness": 0.10,      # an image or turn not seen a hundred times
}

MAX_CHARS = 240
MIN_CHARS = 1


class Candidate:
    """One original draft line plus its auditable scores."""

    def __init__(self, subject, text, scores, rationale):
        self.subject = subject
        self.text = text
        self.scores = scores
        self.rationale = rationale

    def total(self):
        """Weighted total, rounded to two decimals."""
        return round(
            sum(self.scores[key] * WEIGHTS[key] for key in WEIGHTS), 2
        )


# Every line below was drafted for this entry: one single pivotal moment,
# rendered with a concrete sensory detail, the years of effort implied by
# one telling detail rather than narrated, ending on a physical image.
CANDIDATES = [
    Candidate(
        "The librarian",
        "After eleven years of mopping the night-shift floors, Rosa "
        "stamped the first book of the new library — with her own name "
        "on the borrower's card.",
        {"earned_pride": 8, "concrete_scene": 9, "one_read": 8,
         "freshness": 8},
        "Eleven years of night shifts earn the stamp; the borrower's "
        "card is a small concrete object that says she belongs now.",
    ),
    Candidate(
        "The dovetail",
        "Elias, seventy-four, ran his thumb along the dovetail he had cut "
        "wrong for forty years, and this time it closed without a gap.",
        {"earned_pride": 9, "concrete_scene": 9, "one_read": 9,
         "freshness": 8},
        "Forty years of failure live in one thumb and one joint; the "
        "closing gap is the whole payoff, felt, never announced.",
    ),
    Candidate(
        "The pianist",
        "Mara, nine, pressed her forehead to the piano lid and played her "
        "recital piece through by feel, because the notes had never once "
        "reached her ears.",
        {"earned_pride": 9, "concrete_scene": 9, "one_read": 7,
         "freshness": 8},
        "A real child, a physical way of hearing; the final clause asks "
        "the reader to assemble the deafness, so it lands a beat late.",
    ),
    Candidate(
        "The net",
        "At dawn Leila pulled the last knot tight on the net her father "
        "had torn for three winters, and the tide took it without tearing.",
        {"earned_pride": 8, "concrete_scene": 9, "one_read": 9,
         "freshness": 8},
        "Three winters and one tide as the judge; the net holding is "
        "proved by the sea itself, not by a watching crowd.",
    ),
    Candidate(
        "The loaf",
        "Yusuf slid the first loaf from his own oven at 4 a.m., tapped "
        "its crust, and heard the hollow sound his grandfather had spent "
        "a lifetime chasing.",
        {"earned_pride": 8, "concrete_scene": 9, "one_read": 8,
         "freshness": 7},
        "The hollow tap is a lovely sensory test, but the pride belongs "
        "partly to the grandfather, not to Yusuf.",
    ),
    Candidate(
        "The bus stop",
        "At sixty-eight, Amira read the bus stop sign aloud on her first "
        "try, and her granddaughter squeezed her hand and did not let go.",
        {"earned_pride": 8, "concrete_scene": 8, "one_read": 9,
         "freshness": 7},
        "Learning to read at sixty-eight is earned in one line; the "
        "squeezed hand is warm but a well-worn image.",
    ),
    Candidate(
        "The tomato",
        "After thirty springs of frost killing his seedlings, Tomas set "
        "the first tomato from his own soil on his wife's plate and said "
        "nothing at all.",
        {"earned_pride": 8, "concrete_scene": 8, "one_read": 8,
         "freshness": 8},
        "Thirty springs of failure, one silent tomato; quiet and fresh, "
        "but the pride stays a little too quiet to feel.",
    ),
    Candidate(
        "The night nurse",
        "Salma, the night nurse nobody thanked, watched the premature "
        "baby she had rocked for ninety nights breathe without the tube.",
        {"earned_pride": 9, "concrete_scene": 8, "one_read": 8,
         "freshness": 7},
        "Ninety nights of rocking earn the breath; 'nobody thanked' "
        "explains the pride instead of letting the scene carry it.",
    ),
]


def validate_gate(text):
    """Check the competition gate: 1-240 chars, single line, not blank."""
    if not isinstance(text, str):
        return False
    stripped = text.strip()
    if not (MIN_CHARS <= len(stripped) <= MAX_CHARS):
        return False
    if not stripped:
        return False
    if "\n" in stripped or "\r" in stripped:
        return False
    text.encode("utf-8")  # raises if not valid UTF-8-encodable text
    return True


def pick_winner(candidates):
    """Highest weighted total; ties keep pool order (stable max)."""
    best = None
    best_total = -1.0
    for candidate in candidates:
        total = candidate.total()
        if total > best_total:
            best = candidate
            best_total = total
    return best


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    out_path = Path(argv[0]) if argv else Path("/output/entry.txt")

    for candidate in CANDIDATES:
        if not validate_gate(candidate.text):
            raise SystemExit(
                f"candidate failed the gate: {candidate.subject!r}"
            )

    winner = pick_winner(CANDIDATES)
    if not validate_gate(winner.text):
        raise SystemExit("winner failed the gate")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(winner.text + "\n", encoding="utf-8")

    print(f"winner: {winner.subject}")
    print(f"chars: {len(winner.text)}")
    print(f"score: {winner.total():.2f} / 10")
    print(winner.text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
