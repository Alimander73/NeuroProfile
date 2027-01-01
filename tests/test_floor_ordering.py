"""`RF-1` of `PRD-005`: the frozen floor is committed before anything that fits a model.

`CA-3`. This is the requirement `PRD-005` exists to carry, and the only one in it that a story
order can destroy and no later work can repair: a floor chosen after a score is read is `C-1`'s own
definition of leakage applied to the one number whose job is to make the result interpretable, and
**it is undetectable from the artefact**. A floor of 0.18 looks the same whether it was named in
advance or picked from four candidates after the model scored 0.24.

So the check reads **the repository's own history** instead of trusting a sentence about it, which
is possible only because `ADR-0001` already chose the merge commit - *the merge method is the merge
commit, which is what preserves the decision commit before the implementation commit*.

It lives in the test suite and not in `src/` for the reason `RNF-2` gives: reading history means
running `git`, which is the filesystem and a subprocess, and no module outside `data/` may do
either. `test_docs_contract.py` reads `git ls-files` from a test for the same reason.

**What this cannot do**, and `RF-1` says so in the requirement rather than leaving it here: none of
it proves that nobody ran a model locally, read a score, and only then committed the floor first.
Ordering in the record is not ordering in anybody's head. What it buys is that choosing
retrospectively stops being something a person can do by convenience and becomes something that
requires rewriting a merged history.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

from neuroprofile.models.floor import FLOOR, FloorFeature
from neuroprofile.refusal import InvariantError
from neuroprofile.signal.bands import Scope

REPO = Path(__file__).resolve().parents[1]

#: The module `RF-1` part 1 puts the declaration in.
FLOOR_MODULE = "src/neuroprofile/models/floor.py"

#: What counts as *the module that fits a model*: one in the model layer that imports the
#: estimator. Naming a specific filename would let the rule be evaded by choosing another name,
#: which is the failure `MNE_ALLOWED`'s own guard test names in `test_layer_boundaries.py`.
MODEL_LAYER = REPO / "src" / "neuroprofile" / "models"
ESTIMATOR_IMPORTS = ("import sklearn", "from sklearn")


def _git(*arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *arguments],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=True,
    )


def _needs_git() -> None:
    if shutil.which("git") is None or not (REPO / ".git").exists():
        pytest.skip("not a git checkout: nothing to inspect")


def first_commit_adding(repository: Path, path: str) -> str | None:
    """The commit that **added** `path`, or `None` if no commit in this history adds it.

    `--diff-filter=A` and the last line, because a file added, deleted and added again has two
    such commits and the earliest is the one the ordering is about.
    """
    result = subprocess.run(
        ["git", "log", "--diff-filter=A", "--format=%H", "--", path],
        cwd=repository,
        capture_output=True,
        text=True,
        check=True,
    )
    commits = result.stdout.split()
    return commits[-1] if commits else None


def is_ancestor(repository: Path, earlier: str, later: str) -> bool:
    """Whether `earlier` is an ancestor of `later` in `repository`'s history."""
    result = subprocess.run(
        ["git", "merge-base", "--is-ancestor", earlier, later],
        cwd=repository,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode not in (0, 1):
        raise AssertionError(f"git merge-base failed: {result.stderr.strip()}")
    return result.returncode == 0


def modules_that_fit_a_model() -> list[Path]:
    """Every module in the model layer that imports the estimator."""
    if not MODEL_LAYER.exists():
        return []
    return sorted(
        path
        for path in MODEL_LAYER.rglob("*.py")
        if any(marker in path.read_text(encoding="utf-8") for marker in ESTIMATOR_IMPORTS)
    )


# --- the requirement, over this repository ----------------------------------------------------


def test_the_floor_module_is_in_this_history_at_all() -> None:
    """Without this, the check below would pass by having nothing to compare."""
    _needs_git()
    assert first_commit_adding(REPO, FLOOR_MODULE) is not None, (
        f"{FLOOR_MODULE} is not in this history. RF-1's ordering cannot be checked against a "
        "declaration that was never committed, and a check with nothing to compare passes for the "
        "wrong reason."
    )


def test_the_floor_is_committed_before_anything_that_fits_a_model() -> None:
    """`CA-3` over the real repository."""
    _needs_git()
    fitting = modules_that_fit_a_model()
    if not fitting:
        pytest.skip(
            "no module in the model layer imports the estimator yet, so there is nothing for the "
            "floor to precede. This skip is the expected state until PRD-005's story #202 lands, "
            "and it is why the two constructed-repository tests below exist: they are what keeps "
            "this check honest while its subject does not exist."
        )
    floor_commit = first_commit_adding(REPO, FLOOR_MODULE)
    assert floor_commit is not None
    for module in fitting:
        relative = module.relative_to(REPO).as_posix()
        model_commit = first_commit_adding(REPO, relative)
        assert model_commit is not None, f"{relative} exists but no commit adds it"
        assert is_ancestor(REPO, floor_commit, model_commit), (
            f"RF-1 is broken: the commit adding {relative}, which fits a model, is not a "
            f"descendant of {floor_commit[:12]}, which added the frozen floor. Q-004 requires the "
            "floor to be named before any score is read, and a floor named afterwards is "
            "indistinguishable from one named in advance by looking at the result. This cannot be "
            "repaired by committing the floor now."
        )


# --- the check itself, both directions, against a constructed repository -----------------------


def _repository_with(tmp_path: Path, order: tuple[str, ...]) -> Path:
    """A repository with one commit per path, added in the given order."""
    repository = tmp_path / "repo"
    repository.mkdir()
    for argument in (
        ("init", "--quiet"),
        ("config", "user.name", "T"),
        ("config", "user.email", "t@e"),
    ):
        subprocess.run(["git", *argument], cwd=repository, check=True, capture_output=True)
    for path in order:
        target = repository / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("x\n", encoding="utf-8")
        subprocess.run(["git", "add", path], cwd=repository, check=True, capture_output=True)
        subprocess.run(
            ["git", "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", f"add {path}"],
            cwd=repository,
            check=True,
            capture_output=True,
        )
    return repository


MODEL_MODULE = "src/neuroprofile/models/baseline.py"


def test_the_ordering_check_accepts_the_floor_first(tmp_path: Path) -> None:
    _needs_git()
    repository = _repository_with(tmp_path, (FLOOR_MODULE, MODEL_MODULE))
    floor_commit = first_commit_adding(repository, FLOOR_MODULE)
    model_commit = first_commit_adding(repository, MODEL_MODULE)
    assert floor_commit is not None and model_commit is not None
    assert is_ancestor(repository, floor_commit, model_commit)


def test_the_ordering_check_refuses_the_model_first(tmp_path: Path) -> None:
    """The direction that matters: a checker that accepts everything is not a check."""
    _needs_git()
    repository = _repository_with(tmp_path, (MODEL_MODULE, FLOOR_MODULE))
    floor_commit = first_commit_adding(repository, FLOOR_MODULE)
    model_commit = first_commit_adding(repository, MODEL_MODULE)
    assert floor_commit is not None and model_commit is not None
    assert not is_ancestor(repository, floor_commit, model_commit), (
        "the ordering check accepted a repository where the module that fits a model was "
        "committed before the frozen floor, which is exactly what CA-3 exists to refuse."
    )


def test_a_file_no_commit_adds_has_no_adding_commit(tmp_path: Path) -> None:
    """So the real check cannot pass by silently comparing `None` to `None`."""
    _needs_git()
    repository = _repository_with(tmp_path, (FLOOR_MODULE,))
    assert first_commit_adding(repository, MODEL_MODULE) is None


# --- the declaration is a constant and not an argument -----------------------------------------


def test_the_floor_module_offers_no_way_to_choose_a_floor() -> None:
    """`RF-1` part 1: *not an argument any caller passes*.

    `FloorFeature` is constructible - the refusal tests below need it - but the module exposes no
    factory, no getter taking a band and no mutable default. What a pipeline can reach is `FLOOR`.
    """
    import neuroprofile.models.floor as module

    assert sorted(module.__all__) == ["FLOOR", "FloorFeature"]
    public = {
        name
        for name, value in vars(module).items()
        if not name.startswith("_")
        and callable(value)
        and getattr(value, "__module__", None) == module.__name__
        and name not in module.__all__
    }
    assert public == set(), (
        f"neuroprofile.models.floor exposes callables beyond its declaration: {sorted(public)}. A "
        "floor feature that can be produced by a call is a floor feature that can be chosen at run "
        "time, after a score."
    )


def test_the_frozen_floor_is_the_owners_answer() -> None:
    """The value, and that its own source says when it was decided."""
    assert (FLOOR.band, FLOOR.scope, FLOOR.site) == ("theta", Scope.CHANNEL, "Fz")
    assert "2027-01-01" in FLOOR.source
    assert "D1" in FLOOR.source
    assert "before anything in this repository had computed a score" in FLOOR.source


def test_the_floor_resolves_its_own_band_edges() -> None:
    assert (FLOOR.frequency_band.low_hz, FLOOR.frequency_band.high_hz) == (4.0, 8.0)
    assert FLOOR.declared()["floor_feature_band_edges"] == "[4, 8) Hz"


# --- declarations the layers below would not emit ----------------------------------------------


@pytest.mark.parametrize("band", ["delta", "highbeta"])
def test_a_floor_on_a_band_q_014_permits_no_claim_about_is_refused(band: str) -> None:
    with pytest.raises(InvariantError, match="Q-014 permits no claim about"):
        FloorFeature(band=band, scope=Scope.CHANNEL, site="Fz", source="test")


def test_a_floor_on_a_band_that_does_not_exist_is_refused() -> None:
    with pytest.raises(InvariantError, match="not one of RF-2's five frequency bands"):
        FloorFeature(band="gamma", scope=Scope.CHANNEL, site="Fz", source="test")


def test_a_region_floor_is_refused() -> None:
    with pytest.raises(InvariantError, match="RF-20 put the model's feature set"):
        FloorFeature(band="theta", scope=Scope.REGION, site="frontal", source="test")


def test_a_floor_on_a_channel_the_montage_does_not_cover_is_refused() -> None:
    with pytest.raises(InvariantError, match="REGIONS does not cover"):
        FloorFeature(band="theta", scope=Scope.CHANNEL, site="Cz9", source="test")
