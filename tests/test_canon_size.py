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
#
# Lowered from 8_000 to 5_000 by the owner on 2026-12-30, after the state moved to
# docs/current-state.md and left the canon at 4,637 bytes. 8_000 had stopped being a ceiling and
# become permission: it allowed the narrative back in, as long as a rule was deleted to pay for it.
# The number is now about what it was always for - the rules - and rules grow slowly.
CEILING_BYTES = 5_000

# The state left the canon on 2026-12-30, after it had grown to 60 % of it and three edits in one
# evening each had to delete a fact to afford another. The global ceiling alone did not prevent
# that: it permits a narrative as long as something else is deleted. This second ceiling is what
# keeps the section a pointer, so the separation does not quietly erode.
#
# Lowered from 2_000 to 1_500 on 2026-12-30, in the same change that brought CEILING_BYTES to 5_000.
# At 2_000 it had become unreachable - the rules outside the section are 3,317 bytes, so the global
# ceiling would fail first and this test's more specific message would never be the one anybody
# read. A test that cannot fail is worse than no test, because it reads like a guarantee.
STATE_SECTION_CEILING_BYTES = 1_500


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


def test_the_two_ceilings_still_agree() -> None:
    """A section ceiling the global one pre-empts is a guarantee that cannot be honoured.

    This is the defect the 2026-12-30 change found in its own predecessor: lowering CEILING_BYTES
    silently stranded STATE_SECTION_CEILING_BYTES above what the file could ever hold. The two
    numbers are set by hand, so what keeps them honest has to be asserted and not remembered.
    """
    text = CANON.read_text(encoding="utf-8")
    rules = len(text[: text.index("## Current state")].encode("utf-8"))
    assert rules + STATE_SECTION_CEILING_BYTES <= CEILING_BYTES, (
        f"The canon's rules are {rules} bytes and the state section is allowed "
        f"{STATE_SECTION_CEILING_BYTES}, which is {rules + STATE_SECTION_CEILING_BYTES} against a "
        f"{CEILING_BYTES} ceiling. Either the rules grew past what these two numbers assumed, or "
        f"one of them was changed without the other. Both are decisions; neither is a typo to fix."
    )
