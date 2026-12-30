"""The canon is the most expensive text in the project: it is paid for in every session.

Rules and history have opposite life cycles, so the file that is always loaded carries only the
rules, and a ceiling asserted here is the only thing that stops it drifting into a history book.
"""

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CANON = REPO / "CLAUDE.md"
STATE = REPO / "docs" / "current-state.md"

# Chosen as roughly twice the bootstrap size: enough room for real rules, not enough for a
# narrative. Raising it is a decision, and it has to happen here where it is visible.
CEILING_BYTES = 8_000

# The state left the canon on 2026-12-30, after it had grown to 60 % of it and three edits in one
# evening each had to delete a fact to afford another. The global ceiling alone did not prevent
# that: it permits a narrative as long as something else is deleted. This second ceiling is what
# keeps the section a pointer, so the separation does not quietly erode. Lowering CEILING_BYTES to
# match is the owner's, and deliberately not done here.
STATE_SECTION_CEILING_BYTES = 2_000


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


def test_the_state_lives_outside_the_canon() -> None:
    assert STATE.is_file(), (
        "docs/current-state.md must exist: the canon points every session at it, and a reading "
        "order whose second step is missing sends an agent to work not knowing where the work is."
    )
    assert "docs/current-state.md" in CANON.read_text(encoding="utf-8"), (
        "CLAUDE.md must link docs/current-state.md. The state is only safe outside the canon while "
        "the canon says where it went."
    )


def test_the_canons_state_section_stays_a_pointer() -> None:
    """The global ceiling permits a narrative; it only asks that something else be deleted first.

    What went wrong on 2026-12-29 was not the file's total size but that state kept being written
    into the file that is loaded every session, so each new fact was paid for with an old one. This
    asserts the shape of the fix and not only its size.
    """
    text = CANON.read_text(encoding="utf-8")
    heading = "## Current state"
    assert heading in text, (
        "CLAUDE.md must keep the section, as the pointer to docs/current-state.md."
    )
    section = text[text.index(heading) :]
    size = len(section.encode("utf-8"))
    assert size <= STATE_SECTION_CEILING_BYTES, (
        f"CLAUDE.md's Current state section is {size} bytes, over the "
        f"{STATE_SECTION_CEILING_BYTES} ceiling. It is a pointer and the constraints that bind "
        f"without it; the state itself belongs in docs/current-state.md."
    )
