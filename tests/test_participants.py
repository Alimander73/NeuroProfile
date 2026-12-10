"""18 and not 20, and every route back to 20 closed.

Story #29 of PRD-001: requirement `RF-7`, part of `RF-6`, criterion `CA-3`.

The trap, from `DS-003`'s datasheet: `sub-002` and `sub-017` were excluded by the providers and
**remain in `participants.tsv`** with `analysis_included=false`. A reader that does not filter on
that column returns twenty participants, nothing fails, and every number computed afterwards is
wrong by two.

Most fixtures here use identifiers that are **not** `sub-002`/`sub-017`, so that the rule is
asserted as a rule rather than as two hardcoded exceptions. One fixture reproduces the real pair,
because criterion `CA-3` is written about those two identifiers.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from neuroprofile.data.participants import Cohort, CohortError, read_participants

COLUMNS = "participant_id\tage\tsex\thandedness\tanalysis_included\n"


def table(*rows: str) -> str:
    return COLUMNS + "".join(f"{row}\n" for row in rows)


def cohort(text: str, tmp_path: Path) -> Cohort:
    path = tmp_path / "participants.tsv"
    path.write_text(text, encoding="utf-8")
    return read_participants(path)


def refused(text: str, tmp_path: Path) -> tuple[str, ...]:
    path = tmp_path / "participants.tsv"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(CohortError) as raised:
        read_participants(path)
    return raised.value.problems


def mentioning(problems: tuple[str, ...], needle: str) -> bool:
    return any(needle in problem for problem in problems)


# --- requirement RF-7: the excluded are not "the participants" -----------------------------


def test_an_excluded_participant_is_not_in_the_participant_set(tmp_path: Path) -> None:
    found = cohort(
        table(
            "sub-101\t24\tM\tR\ttrue",
            "sub-102\t31\tF\tR\tfalse",
            "sub-103\t27\tF\tL\ttrue",
        ),
        tmp_path,
    )
    assert found.identifiers == ("sub-101", "sub-103")
    assert len(found) == 3, "every row is kept; only the participant set is filtered"


def test_the_excluded_are_still_reachable_by_asking_for_them(tmp_path: Path) -> None:
    """The providers' exclusions are documented and reversible, so they are not discarded."""
    found = cohort(table("sub-101\t24\tM\tR\ttrue", "sub-102\t31\tF\tR\tfalse"), tmp_path)
    assert [p.id for p in found.excluded] == ["sub-102"]
    assert [p.id for p in found.included] == ["sub-101"]


def test_criterion_ca_3_the_two_real_excluded_identifiers_never_appear(tmp_path: Path) -> None:
    """Criterion `CA-3`, written about the pair `DS-003` actually carries."""
    found = cohort(
        table(
            "sub-001\t24\tM\tR\ttrue",
            "sub-002\t31\tF\tR\tfalse",
            "sub-017\t27\tF\tL\tfalse",
            "sub-018\t22\tM\tR\ttrue",
        ),
        tmp_path,
    )
    assert "sub-002" not in found.identifiers
    assert "sub-017" not in found.identifiers
    assert found.identifiers == ("sub-001", "sub-018")


@pytest.mark.parametrize("spelling", ["false", "False", "FALSE", "no", "0"])
def test_every_accepted_spelling_of_false_excludes(spelling: str, tmp_path: Path) -> None:
    found = cohort(table("sub-101\t24\tM\tR\ttrue", f"sub-102\t31\tF\tR\t{spelling}"), tmp_path)
    assert found.identifiers == ("sub-101",)


@pytest.mark.parametrize("spelling", ["true", "True", "TRUE", "yes", "1"])
def test_every_accepted_spelling_of_true_includes(spelling: str, tmp_path: Path) -> None:
    found = cohort(table(f"sub-101\t24\tM\tR\t{spelling}"), tmp_path)
    assert found.identifiers == ("sub-101",)


# --- the three refusals, each of which would otherwise recreate the trap -------------------


def test_a_table_without_the_inclusion_column_is_refused(tmp_path: Path) -> None:
    """Not read as "everybody is included": that is the trap's own wrong answer."""
    text = "participant_id\tage\nsub-101\t24\n"
    problems = refused(text, tmp_path)
    assert mentioning(problems, "analysis_included")
    assert mentioning(problems, "everybody is included")


def test_an_unrecognised_inclusion_value_is_refused(tmp_path: Path) -> None:
    problems = refused(table("sub-101\t24\tM\tR\tmaybe"), tmp_path)
    assert mentioning(problems, "does not recognise")


def test_an_n_a_inclusion_is_refused(tmp_path: Path) -> None:
    problems = refused(table("sub-101\t24\tM\tR\tn/a"), tmp_path)
    assert mentioning(problems, "Unknown inclusion is not inclusion")


def test_a_table_that_releases_nobody_is_refused(tmp_path: Path) -> None:
    problems = refused(table("sub-101\t24\tM\tR\tfalse"), tmp_path)
    assert mentioning(problems, "releases nobody")


# --- the structure ------------------------------------------------------------------------


def test_a_table_without_a_participant_column_is_refused(tmp_path: Path) -> None:
    problems = refused("age\tanalysis_included\n24\ttrue\n", tmp_path)
    assert mentioning(problems, "not a participants table")


def test_a_label_without_the_bids_prefix_is_refused(tmp_path: Path) -> None:
    problems = refused(table("101\t24\tM\tR\ttrue"), tmp_path)
    assert mentioning(problems, "not a BIDS participant label")


def test_a_repeated_participant_is_refused(tmp_path: Path) -> None:
    problems = refused(table("sub-101\t24\tM\tR\ttrue", "sub-101\t31\tF\tR\ttrue"), tmp_path)
    assert mentioning(problems, "appears more than once")


def test_an_n_a_participant_id_is_refused(tmp_path: Path) -> None:
    problems = refused(table("n/a\t24\tM\tR\ttrue"), tmp_path)
    assert mentioning(problems, "identifies the row")


def test_a_malformed_table_is_reported_as_a_cohort_problem(tmp_path: Path) -> None:
    """A ragged row is a table problem, and the caller asked for a cohort; one error type."""
    problems = refused(COLUMNS + "sub-101\t24\n", tmp_path)
    assert mentioning(problems, "field(s) against")


def test_every_problem_is_reported_not_only_the_first(tmp_path: Path) -> None:
    problems = refused(table("101\t24\tM\tR\ttrue", "sub-102\t31\tF\tR\tmaybe"), tmp_path)
    assert len(problems) >= 2, problems


# --- demographics are reported, never coerced and never a reason to refuse -----------------


def test_demographics_come_back_as_the_file_holds_them(tmp_path: Path) -> None:
    found = cohort(table("sub-101\t24\tM\tR\ttrue"), tmp_path)
    person = found.included[0]
    assert (person.age, person.sex, person.handedness) == ("24", "M", "R")
    assert person.age_years == 24


def test_an_age_that_is_a_range_is_kept_and_not_parsed(tmp_path: Path) -> None:
    """Refusing would lose a cohort over a covariate; coercing would invent a number."""
    found = cohort(table("sub-101\t20-25\tM\tR\ttrue"), tmp_path)
    assert found.included[0].age == "20-25"
    assert found.included[0].age_years is None


def test_an_absent_age_is_none_both_ways(tmp_path: Path) -> None:
    found = cohort(table("sub-101\tn/a\tM\tR\ttrue"), tmp_path)
    assert found.included[0].age is None
    assert found.included[0].age_years is None


def test_a_column_this_reader_does_not_name_is_kept_in_extra(tmp_path: Path) -> None:
    text = "participant_id\tanalysis_included\tgroup\nsub-101\ttrue\tcontrol\n"
    found = cohort(text, tmp_path)
    assert found.included[0].extra == {"group": "control"}


def test_a_table_with_only_the_two_required_columns_is_enough(tmp_path: Path) -> None:
    found = cohort("participant_id\tanalysis_included\nsub-101\ttrue\n", tmp_path)
    assert found.identifiers == ("sub-101",)
    assert found.included[0].age is None


# --- nothing is taken from the datasheet --------------------------------------------------


def test_the_cohort_size_is_whatever_the_file_says(tmp_path: Path) -> None:
    """Not 18. The code must be able to contradict the datasheet, or neither can be checked."""
    rows = [f"sub-{index:03d}\t24\tM\tR\ttrue" for index in range(1, 6)]
    assert len(cohort(table(*rows), tmp_path).identifiers) == 5
