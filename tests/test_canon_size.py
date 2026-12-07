"""The canon is the most expensive text in the project: it is paid for in every session.

Rules and history have opposite life cycles, so the file that is always loaded carries only the
rules, and a ceiling asserted here is the only thing that stops it drifting into a history book.
"""

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CANON = REPO / "CLAUDE.md"

# Chosen as roughly twice the bootstrap size: enough room for real rules, not enough for a
# narrative. Raising it is a decision, and it has to happen here where it is visible.
CEILING_BYTES = 8_000


def test_the_canon_exists_at_the_path_that_loads() -> None:
    assert CANON.is_file(), (
        "CLAUDE.md must sit at the repository root: a canon on a path the tool does not load "
        "silently leaves every session without rules."
    )


def test_the_canon_stays_under_its_ceiling() -> None:
    size = CANON.stat().st_size
    assert size <= CEILING_BYTES, (
        f"CLAUDE.md is {size} bytes, over the {CEILING_BYTES} ceiling. Move the narrative to "
        f"docs/logbook/ instead of raising this number without a reason."
    )
