"""The documentation is the contract, so the contract is asserted and not merely described.

Each check protects a rule that is cheap to break by accident and expensive to find later: a link
that points nowhere after a file moves, an ADR that skips a number, a PRD without frontmatter, an
index that disagrees with the files it indexes.

Where a rule is of the form "there is none of X", it is paired with a positive control: a rule
asserted over an empty set is not asserted at all.
"""

import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest
import yaml

REPO = Path(__file__).resolve().parents[1]
DOCS = REPO / "docs"
ADR_DIR = DOCS / "architecture" / "adr"
PRD_DIR = DOCS / "product" / "prd"
DATASHEET_DIR = DOCS / "science" / "datasets"
DONE = DOCS / "process" / "definition-of-done.md"
LOGBOOK_DIR = DOCS / "logbook"
STATE = DOCS / "current-state.md"
RUNS_DIR = REPO / "ops" / "runs"

MARKDOWN_LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)")
ADR_FILENAME = re.compile(r"^(\d{4})-[a-z0-9-]+\.md$")
LOGBOOK_ENTRY = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{4}-[a-z0-9-]+\.md$")
STATUS_LINE = re.compile(r"^- \*\*Status:\*\* *(.+?) *$", re.MULTILINE)
DATE_LINE = re.compile(r"^- \*\*Date:\*\* *(\d{4}-\d{2}-\d{2}) *$", re.MULTILINE)

SKIPPED_DIRS = {".git", ".venv", "node_modules", "__pycache__", ".ruff_cache", ".pytest_cache"}
ADR_SECTIONS = ("## Context", "## Options considered", "## Decision", "## Consequences")
ADR_STATUSES = ("accepted", "proposed")
PRD_KEYS = ("id", "status", "priority", "depends_on", "epic")
PRD_STATUSES = ("draft", "ready", "in-progress", "done", "deprecated")
DATASHEET_KEYS = ("id", "dataset", "status", "reviewed", "reviewer")
LOGBOOK_TYPES = ("decision", "milestone", "note")
UNVERSIONED_DATA = ("data/raw/", "data/interim/", "data/processed/", "data/cache/")


def markdown_files(root: Path) -> list[Path]:
    """Every markdown file under root, skipping generated and vendored directories."""
    return sorted(
        path
        for path in root.rglob("*.md")
        if not SKIPPED_DIRS.intersection(path.relative_to(root).parts)
    )


def frontmatter(path: Path) -> dict[str, Any]:
    """The YAML frontmatter of a markdown file, or an empty mapping if it has none."""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---", 4)
    if end == -1:
        return {}
    loaded = yaml.safe_load(text[4:end])
    return loaded if isinstance(loaded, dict) else {}


def label(path: Path) -> str:
    """A path named relative to the repository when it is inside it, absolute otherwise.

    The fallback is what lets this function be exercised on a temporary file in its own positive
    control instead of only on real repository files.
    """
    try:
        return path.relative_to(REPO).as_posix()
    except ValueError:
        return path.as_posix()


def broken_links(paths: list[Path]) -> list[str]:
    """Relative markdown links whose target does not exist on disk."""
    broken = []
    for path in paths:
        for target in MARKDOWN_LINK.findall(path.read_text(encoding="utf-8")):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            resolved = (path.parent / target.split("#", 1)[0]).resolve()
            if not resolved.exists():
                broken.append(f"{label(path)} -> {target}")
    return broken


def unversioned_data_files(tracked: list[str]) -> list[str]:
    """Tracked paths that fall inside a directory ADR-0003 keeps out of Git."""
    return [path for path in tracked if path.startswith(UNVERSIONED_DATA)]


def adr_files() -> list[Path]:
    return sorted(p for p in ADR_DIR.glob("*.md") if ADR_FILENAME.match(p.name))


# --- the documentation is navigable -------------------------------------------------------


def test_the_link_checker_detects_a_broken_link(tmp_path: Path) -> None:
    """Positive control: a check that has never been seen to fail is a line that executes."""
    page = tmp_path / "page.md"
    page.write_text("[gone](./does-not-exist.md)\n", encoding="utf-8")
    assert broken_links([page]), "the link checker failed to flag a link that points nowhere"


def test_the_link_checker_accepts_a_link_that_resolves(tmp_path: Path) -> None:
    """The other half of the control: it must not flag everything."""
    (tmp_path / "there.md").write_text("ok\n", encoding="utf-8")
    page = tmp_path / "page.md"
    page.write_text("[there](./there.md) and [web](https://example.org)\n", encoding="utf-8")
    assert broken_links([page]) == []


def test_every_internal_link_resolves() -> None:
    broken = broken_links(markdown_files(REPO))
    assert broken == [], "links that point nowhere:\n" + "\n".join(broken)


# --- decisions are numbered, immutable and indexed ----------------------------------------


def test_there_is_at_least_one_adr() -> None:
    """Guards every ADR check below from passing vacuously over an empty directory."""
    assert adr_files(), "no ADR found: the checks below would assert nothing"


def test_adr_numbers_are_unique_and_sequential() -> None:
    # adr_files() already filters on ADR_FILENAME, so every match here succeeds. The walrus
    # and the guard make that visible to a type checker instead of leaving it as a reader's
    # assumption about a function defined forty lines away.
    numbers = [
        int(match.group(1))
        for p in adr_files()
        if (match := ADR_FILENAME.match(p.name)) is not None
    ]
    assert numbers == sorted(numbers), "ADR files are not in order"
    assert len(numbers) == len(set(numbers)), f"duplicate ADR number in {numbers}"
    assert numbers == list(range(1, len(numbers) + 1)), (
        f"ADR numbers must run from 0001 without gaps; found {numbers}. "
        "Numbers are never reused and never renumbered."
    )


@pytest.mark.parametrize("adr", adr_files(), ids=lambda p: p.name)
def test_every_adr_declares_its_status_and_date(adr: Path) -> None:
    text = adr.read_text(encoding="utf-8")
    status = STATUS_LINE.search(text)
    assert status, f"{adr.name} has no '- **Status:**' line"
    assert status.group(1).startswith(ADR_STATUSES + ("superseded by",)), (
        f"{adr.name} declares an unknown status: {status.group(1)!r}"
    )
    assert DATE_LINE.search(text), f"{adr.name} has no '- **Date:** YYYY-MM-DD' line"


@pytest.mark.parametrize("adr", adr_files(), ids=lambda p: p.name)
def test_every_adr_has_the_required_sections(adr: Path) -> None:
    text = adr.read_text(encoding="utf-8")
    missing = [section for section in ADR_SECTIONS if section not in text]
    assert not missing, (
        f"{adr.name} is missing {missing}. 'Options considered' is the one that matters: "
        "written after the fact, a decision no longer names its live alternatives."
    )


def test_the_adr_index_agrees_with_the_adr_files() -> None:
    """One fact declared in two places must be asserted to agree, or the index rots."""
    index = (DOCS / "README.md").read_text(encoding="utf-8")
    missing = [adr.name for adr in adr_files() if adr.name not in index]
    assert not missing, (
        f"docs/README.md does not list {missing}. Add the row in the same pull request as the ADR."
    )


# --- product and science documents carry their metadata -----------------------------------


def real_prds() -> list[Path]:
    """The PRD files, excluding the template, which indexes nothing and decides nothing."""
    return sorted(p for p in PRD_DIR.glob("*.md") if not p.name.startswith("_"))


def test_there_is_at_least_one_prd() -> None:
    """Guards the index check below from passing vacuously over a directory of templates."""
    assert real_prds(), "no PRD found: the index check below would assert nothing"


def test_the_prd_index_agrees_with_the_prd_files() -> None:
    """The ADR index's defect, in the document a reader meets first.

    Asserted from PRD-001 onwards and not before: until 2026-12-10 the set was empty, and a rule
    asserted over an empty set is not asserted at all.
    """
    index = (DOCS / "README.md").read_text(encoding="utf-8")
    missing = [prd.name for prd in real_prds() if prd.name not in index]
    assert not missing, (
        f"docs/README.md does not list {missing}. Add the row in the same pull request as the PRD."
    )


@pytest.mark.parametrize("prd", sorted(PRD_DIR.glob("*.md")), ids=lambda p: p.name)
def test_prd_frontmatter_is_complete(prd: Path) -> None:
    meta = frontmatter(prd)
    missing = [key for key in PRD_KEYS if key not in meta]
    assert not missing, f"{prd.name} is missing frontmatter keys: {missing}"
    assert meta["status"] in PRD_STATUSES, f"{prd.name} has status {meta['status']!r}"


@pytest.mark.parametrize("sheet", sorted(DATASHEET_DIR.glob("*.md")), ids=lambda p: p.name)
def test_dataset_datasheets_declare_their_identity(sheet: Path) -> None:
    meta = frontmatter(sheet)
    missing = [key for key in DATASHEET_KEYS if key not in meta]
    assert not missing, (
        f"{sheet.name} is missing {missing}. A dataset without a reviewed datasheet is a rumour, "
        "not a candidate (ADR-0003)."
    )


# --- the logbook stays conflict-free ------------------------------------------------------


def test_logbook_entries_are_one_file_per_entry() -> None:
    entries = [p for p in LOGBOOK_DIR.rglob("*.md") if p.name != "README.md"]
    assert entries, "the logbook has no entries"
    wrong = [p.name for p in entries if not LOGBOOK_ENTRY.match(p.name)]
    assert not wrong, (
        f"logbook entries must be named YYYY-MM-DDTHHMM-slug.md; found {wrong}. "
        "One file per entry is what keeps two parallel pull requests off the same path."
    )
    for entry in entries:
        meta = frontmatter(entry)
        assert meta.get("type") in LOGBOOK_TYPES, (
            f"{entry.name} declares type {meta.get('type')!r}; expected one of {LOGBOOK_TYPES}"
        )
        assert "date" in meta and "refs" in meta, f"{entry.name} needs 'date' and 'refs'"


# --- no EEG data is ever committed --------------------------------------------------------


def test_the_data_check_flags_a_tracked_recording() -> None:
    """Positive control for the rule below, which would otherwise pass over an empty set."""
    assert unversioned_data_files(["data/raw/sub-001/eeg.fif", "docs/README.md"]) == [
        "data/raw/sub-001/eeg.fif"
    ]


def test_the_repository_tracks_no_eeg_data() -> None:
    if shutil.which("git") is None or not (REPO / ".git").exists():
        pytest.skip("not a git checkout: nothing to inspect")
    result = subprocess.run(
        ["git", "ls-files"],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=True,
    )
    tracked = unversioned_data_files(result.stdout.splitlines())
    assert tracked == [], (
        f"EEG data is tracked by Git: {tracked}. Only manifests are versioned (ADR-0003)."
    )


# --- the owner's boxes have somewhere to be recorded -----------------------------------------

OWNER_HEADING = "## Only the owner can tick these"


def _owner_section() -> str:
    """The last section of the definition of done, heading excluded."""
    text = DONE.read_text(encoding="utf-8")
    assert OWNER_HEADING in text, f"{DONE.name} no longer has an owner-only section"
    return text.split(OWNER_HEADING, 1)[1]


def test_the_owner_s_boxes_say_where_the_tick_is_recorded() -> None:
    """Four boxes only the owner can tick, and until 2026-12-16 nowhere to tick them.

    Not a comment, not the logbook, not a label: the process named no place at all. That makes the
    section a property stated without its precondition - the same failure this repository found in
    `max_turns_per_run` with no flag to enforce it, in `network: false` with `gh` outside the
    pattern, and in `max_usd_per_run` set below the floor of the task. A box nobody can tick
    anywhere is a wish, not a check.

    It surfaced when `#90` was merged with one outstanding and the owner asked how to tick it.
    """
    section = _owner_section().casefold()
    for phrase in ("pull request", "comment"):
        assert phrase in section, (
            f"the owner-only section of {DONE.name} does not say where the tick is recorded: "
            f"{phrase!r} is absent"
        )


def test_the_owner_s_boxes_are_still_there() -> None:
    """Positive control. The test above is satisfied by a section that names a place, and a section
    with no boxes left names a place for nothing. Deleting the boxes must not become the cheap way
    to go green."""
    assert _owner_section().count("- [ ]") == 4


# --- the state reads the ledger it sits next to -----------------------------------------------

# The claim as it was written, so the test names the exact sentence it refuses rather than a theme.
# Matched with the markup stripped, because a line break or a bold marker moved is not a different
# claim.
NEVER_REFUSED = "the guard has still never refused a real agent action"


def _refusals_in_the_ledger() -> list[dict[str, Any]]:
    """Every run whose row records the guard refusing a tool call.

    `denials` is the eleventh field, added by `#101` on 2026-12-22 because until then a refusal
    survived only in `ops/traces/`, which `.gitignore` excludes on purpose.
    """
    rows: list[dict[str, Any]] = []
    for path in sorted(RUNS_DIR.glob("*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                if row.get("denials"):
                    rows.append(row)
    return rows


def _state_without_markup() -> str:
    """The state's prose, folded and stripped of the markup a claim can survive being moved in."""
    text = STATE.read_text(encoding="utf-8").casefold()
    return re.sub(r"[*`\s]+", " ", text)


def test_the_state_does_not_deny_a_refusal_its_own_ledger_records() -> None:
    """The sentence outlived what made it true, in the file every session reads at step 2.

    Written into the canon on 2026-12-16, when it was a fair description of the weakest point in
    the factory: the guard was proven in tests and had never been exercised by a real agent. The
    field that could disprove it did not exist yet - `#102` added `denials` six days later - and the
    fire drill of `#101` then recorded three refusals on 2026-12-22. When the canon was split on
    2026-12-30 the sentence moved here, where state belongs, and nothing checked whether it was
    still true.

    `ADR-0004`, "What to watch": a guard with no proof that it refuses is decoration. A proof the
    ledger holds and the state contradicts is the same decoration one step later, and worse, because
    it reads as an audited finding rather than an unexamined line.
    """
    refusals = _refusals_in_the_ledger()
    if not refusals:
        return
    first = min(refusals, key=lambda row: str(row.get("started", "")))
    assert NEVER_REFUSED not in _state_without_markup(), (
        f"{STATE.name} still says the guard has never refused a real agent action, and "
        f"{RUNS_DIR}/ records {len(refusals)} run(s) where it did - the earliest "
        f"{first.get('run_id')} on {str(first.get('started'))[:10]}, with "
        f"{first.get('denials')} refusal(s). Correct the sentence against the ledger: the ledger "
        f"is the measurement and the sentence is the description."
    )


def test_the_ledger_still_holds_the_refusal_this_rests_on() -> None:
    """Positive control. The test above says nothing at all against a ledger with no refusal in it,
    and that was the honest state of this repository until 2026-12-22. Rows are only ever appended,
    so this cannot regress by accident - it can only regress if someone rewrites history, which is
    exactly the thing worth being told about."""
    assert _refusals_in_the_ledger(), (
        f"no row under {RUNS_DIR}/ records a refusal, so the test above is asserted over an empty "
        f"set and guarantees nothing. Either the fire drill's row was removed or `denials` stopped "
        f"being written."
    )
