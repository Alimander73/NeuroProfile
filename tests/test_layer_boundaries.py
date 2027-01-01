"""The layer rules of the architecture, asserted over the code rather than described in a document.

Story #27 of PRD-001: criterion `CA-5`, criterion `CA-6` and requirements `RNF-1` and `RNF-6`.

Three rules, all of them from `docs/architecture/overview.md` and `definition-of-done.md`:

1. **No module outside `neuroprofile/data/` touches the filesystem.** It is what keeps every path
   decision in one directory, which is what keeps Windows and macOS from diverging (ADR-0002).
2. **No module asks which operating system it is on.** A branch on the platform is two code paths,
   one of which is never run on the machine that wrote it.
3. **No module reaches the network** (`RNF-6`). The allowlist below is empty today and story #33
   adds exactly one name to it, which is the point: the one module permitted to reach the network
   says so here, in a file a reviewer reads.

The checks are **static** — they read the source with `ast` and run no module. So they cost
microseconds, they cannot be satisfied by a mock, and they hold for code paths no test exercises.

Each check has a positive control: a synthetic module written into `tmp_path` that breaks the rule
must be flagged, and one that keeps it must not be. A rule asserted only over code that already
obeys it is not asserted.

**What these checks cannot see**, written down so nobody mistakes them for proof: a filesystem
access reached through a name they do not know (`importlib`, a C extension, a `Path` handed in from
elsewhere and used through a method not in `FILESYSTEM_METHODS`). They are a tripwire on the
obvious ways to break the rule, not a sandbox. The guard in `.claude/hooks/` is the enforcement;
this is the regression test.
"""

from __future__ import annotations

import ast
import sys
import tomllib
from importlib.metadata import packages_distributions
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
TESTS = Path(__file__).resolve().parent
PACKAGE = REPO / "src" / "neuroprofile"
DATA_LAYER = PACKAGE / "data"

# Modules permitted to reach the network. Story #33 adds `neuroprofile/data/acquire.py`, and
# nothing else ever should: requirement `RNF-6` says the acquisition command is the only one.
NETWORK_ALLOWED: frozenset[str] = frozenset({"neuroprofile/data/acquire.py"})

FILESYSTEM_MODULES = frozenset(
    {
        "pathlib",
        "os",
        "os.path",
        "shutil",
        "glob",
        "tempfile",
        "io",
        "fileinput",
        "zipfile",
        "tarfile",
        "csv",
        "sqlite3",
    }
)
FILESYSTEM_FUNCTIONS = frozenset({"open"})
# Reached through a Path or a file object that was handed in rather than imported.
FILESYSTEM_METHODS = frozenset(
    {
        "read_text",
        "write_text",
        "read_bytes",
        "write_bytes",
        "mkdir",
        "rmdir",
        "unlink",
        "iterdir",
        "glob",
        "rglob",
        "touch",
        "rename",
        "replace",
        "resolve",
        "is_file",
        "is_dir",
        "exists",
        "stat",
        "samefile",
        "hardlink_to",
        "symlink_to",
    }
)
# ADR-0006: MNE may be called from exactly two places. Story #58 added the reader and story #61
# added the filter - both are here now, the list is complete, and nothing else ever joins it. The
# point of the ADR is that MNE is a tool at two call sites and not this project's architecture: the
# reader returns a numpy array and the filter takes one and gives one back, so no MNE object is
# ever created inside this package.
MNE_ALLOWED: frozenset[str] = frozenset(
    {"neuroprofile/data/brainvision.py", "neuroprofile/signal/filtering.py"}
)
MNE_MODULES = frozenset({"mne"})

# PRD-003's RF-18, story #117: scipy computes RF-15's Welch PSD, and it is called from one named
# place the way MNE is called from two. This extends ADR-0006's discipline by analogy and does not
# widen its boundary - scipy takes a numpy array and returns numpy arrays, so nothing of its own
# crosses into signal/ to be contained. It is also not a licence to reach for scipy.signal's
# filters or resamplers: RF-7's filter stays MNE's at ADR-0006's second call site, and a second use
# of scipy is a new decision with its own reason.
SCIPY_ALLOWED: frozenset[str] = frozenset({"neuroprofile/signal/spectra.py"})

# Modules permitted to import the estimator. PRD-005's story #202 adds exactly one, and what
# makes the list worth keeping is CA-3: `models/floor.py`'s commit has to be an ancestor of the
# commit that adds a module fitting a model, and "a module that fits a model" is defined as one
# importing scikit-learn. A second name here is a second place CA-3 has to order.
SKLEARN_ALLOWED: frozenset[str] = frozenset({"neuroprofile/models/estimator.py"})
SKLEARN_MODULES = frozenset({"sklearn"})
SCIPY_MODULES = frozenset({"scipy"})

NETWORK_MODULES = frozenset(
    {
        # Story #58: MNE brings pooch, and pooch brings requests and urllib3, into the environment.
        # RNF-2 is about our code and stays true of it; this is what keeps it true. mne.datasets is
        # the downloader's front door and no module of ours has any business there.
        "pooch",
        "mne.datasets",
        "socket",
        "ssl",
        "urllib",
        "urllib.request",
        "http",
        "http.client",
        "ftplib",
        "smtplib",
        "telnetlib",
        "requests",
        "httpx",
        "aiohttp",
        "urllib3",
        "paramiko",
        "boto3",
    }
)
OS_PROBES = frozenset({"platform", "sysconfig"})
OS_PROBE_ATTRIBUTES = frozenset({"platform", "name", "getwindowsversion", "uname", "system"})


def modules(root: Path) -> list[Path]:
    """Every Python file under root, sorted, so the parametrisation is stable."""
    return sorted(root.rglob("*.py"))


def imported_names(tree: ast.AST) -> list[tuple[str, int]]:
    """Every module name an `import` or `from ... import` brings in, with its line."""
    found: list[tuple[str, int]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.extend((alias.name, node.lineno) for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            found.append((node.module, node.lineno))
            found.extend((f"{node.module}.{alias.name}", node.lineno) for alias in node.names)
    return found


def _import_hits(tree: ast.AST, banned: frozenset[str]) -> list[str]:
    hits = []
    for name, line in imported_names(tree):
        root = name.split(".")[0]
        if name in banned or root in banned:
            hits.append(f"line {line}: imports {name}")
    return hits


def filesystem_touches(source: str) -> list[str]:
    """What in this source would read or write a file. Empty means it touches no filesystem."""
    tree = ast.parse(source)
    hits = _import_hits(tree, FILESYSTEM_MODULES)
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        if isinstance(func, ast.Name) and func.id in FILESYSTEM_FUNCTIONS:
            hits.append(f"line {node.lineno}: calls {func.id}()")
        elif isinstance(func, ast.Attribute) and (
            func.attr in FILESYSTEM_METHODS or func.attr == "open"
        ):
            hits.append(f"line {node.lineno}: calls .{func.attr}()")
    return sorted(hits)


def network_reaches(source: str) -> list[str]:
    """What in this source would reach the network."""
    return sorted(_import_hits(ast.parse(source), NETWORK_MODULES))


def mne_calls(source: str) -> list[str]:
    """Where this source imports MNE. Empty means the array boundary of `ADR-0006` holds here."""
    return sorted(_import_hits(ast.parse(source), MNE_MODULES))


def scipy_calls(source: str) -> list[str]:
    """Where this source imports scipy. `RF-18`: one named place, and this is how that is kept."""
    return sorted(_import_hits(ast.parse(source), SCIPY_MODULES))


def sklearn_calls(source: str) -> list[str]:
    """Where this source imports the estimator. `RF-19`: one named place, and `CA-3` orders it."""
    return sorted(_import_hits(ast.parse(source), SKLEARN_MODULES))


def os_probes(source: str) -> list[str]:
    """Where this source asks which operating system it is running on."""
    tree = ast.parse(source)
    hits = _import_hits(tree, OS_PROBES)
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Attribute)
            and node.attr in OS_PROBE_ATTRIBUTES
            and isinstance(node.value, ast.Name)
            and node.value.id in {"sys", "os", "platform"}
        ):
            hits.append(f"line {node.lineno}: reads {node.value.id}.{node.attr}")
    return sorted(hits)


def relative(path: Path) -> str:
    return path.relative_to(REPO).as_posix()


# --- positive controls: each checker must flag a module that breaks its rule ---------------


@pytest.mark.parametrize(
    "source",
    [
        "import pathlib\n",
        "from pathlib import Path\n",
        "import os\n",
        "def read(name):\n    return open(name).read()\n",
        "def read(path):\n    return path.read_text()\n",
        "def save(path):\n    path.write_bytes(b'')\n",
    ],
    ids=["import-pathlib", "from-pathlib", "import-os", "open", "read_text", "write_bytes"],
)
def test_the_filesystem_checker_flags_a_module_that_touches_disk(source: str) -> None:
    assert filesystem_touches(source), "the checker failed to flag a filesystem access"


def test_the_filesystem_checker_accepts_a_module_that_does_not() -> None:
    """The other half of the control: a checker that flags everything asserts nothing."""
    assert filesystem_touches("def add(a, b):\n    return a + b\n") == []


@pytest.mark.parametrize(
    "source",
    ["import socket\n", "from urllib.request import urlopen\n", "import httpx\n"],
    ids=["socket", "urllib", "httpx"],
)
def test_the_network_checker_flags_a_module_that_reaches_out(source: str) -> None:
    assert network_reaches(source), "the checker failed to flag a network import"


def test_the_network_checker_accepts_a_module_that_does_not() -> None:
    assert network_reaches("import json\n") == []


@pytest.mark.parametrize(
    "source",
    ["import mne\n", "from mne.io import read_raw_brainvision\n", "import mne.filter\n"],
    ids=["import-mne", "from-mne.io", "import-mne.filter"],
)
def test_the_mne_checker_flags_a_module_that_imports_it(source: str) -> None:
    assert mne_calls(source), "the checker failed to flag an MNE import"


def test_the_mne_checker_accepts_a_module_that_does_not() -> None:
    """A numpy array is not an MNE object, and importing numpy is not importing MNE."""
    assert mne_calls("import numpy as np\n") == []


@pytest.mark.parametrize(
    "source",
    ["import scipy\n", "from scipy.signal import welch\n", "import scipy.signal as sp_signal\n"],
    ids=["import-scipy", "from-scipy.signal", "import-scipy.signal"],
)
def test_the_scipy_checker_flags_a_module_that_imports_it(source: str) -> None:
    assert scipy_calls(source), "the checker failed to flag a scipy import"


def test_the_scipy_checker_accepts_a_module_that_does_not() -> None:
    assert scipy_calls("import numpy as np\n") == []


@pytest.mark.parametrize(
    "source",
    [
        "import platform\n",
        "import sys\nif sys.platform == 'win32':\n    pass\n",
        "import os\nif os.name == 'nt':\n    pass\n",
    ],
    ids=["import-platform", "sys.platform", "os.name"],
)
def test_the_os_checker_flags_a_module_that_asks_which_platform_it_is_on(source: str) -> None:
    assert os_probes(source), "the checker failed to flag a platform probe"


def test_the_os_checker_accepts_a_module_that_does_not() -> None:
    assert os_probes("import sys\nprint(sys.argv)\n") == []


# --- guards, so the parametrised checks below cannot pass over an empty set ----------------


def test_the_package_has_modules_outside_the_data_layer() -> None:
    outside = [p for p in modules(PACKAGE) if DATA_LAYER not in p.parents]
    assert outside, "no module outside the data layer: criterion CA-5 would assert nothing"


def test_the_data_layer_exists_and_has_modules() -> None:
    assert modules(DATA_LAYER), "the data layer is empty, so nothing is allowed to touch disk"


# --- the rules, over the real package ------------------------------------------------------


@pytest.mark.parametrize(
    "module",
    [p for p in modules(PACKAGE) if DATA_LAYER not in p.parents],
    ids=relative,
)
def test_no_module_outside_the_data_layer_touches_the_filesystem(module: Path) -> None:
    """Criterion `CA-5`. The data layer is the only one that may; the rest go through it."""
    hits = filesystem_touches(module.read_text(encoding="utf-8"))
    assert hits == [], (
        f"{relative(module)} touches the filesystem:\n  " + "\n  ".join(hits) + "\n"
        "Only src/neuroprofile/data/ may (docs/architecture/overview.md)."
    )


@pytest.mark.parametrize("module", modules(PACKAGE), ids=relative)
def test_no_module_asks_which_operating_system_it_is_on(module: Path) -> None:
    """`definition-of-done.md`: *no module asks which operating system it is on, and a test
    asserts it.* This is that test."""
    hits = os_probes(module.read_text(encoding="utf-8"))
    assert hits == [], (
        f"{relative(module)} branches on the platform:\n  " + "\n  ".join(hits) + "\n"
        "A platform branch is two code paths, one of which never runs where it was written "
        "(ADR-0002)."
    )


@pytest.mark.parametrize("module", modules(PACKAGE), ids=relative)
def test_only_the_two_permitted_modules_import_mne(module: Path) -> None:
    """`ADR-0006` point 3, asserted over the code rather than described in a document.

    Reading (`#58`) and filtering (`#61`) may call MNE; nothing else may, and no MNE object crosses
    into `src/neuroprofile/signal/`. The ADR's own words: *a boundary that is written only in prose
    is not a boundary.* This is that boundary.

    What this check cannot see, written down so nobody mistakes it for proof: an MNE object handed
    in from elsewhere and used through a method this checker does not know. It is a tripwire on the
    obvious way to break the rule - an import - and the array in `Samples.data` is what makes the
    rule cheap to keep.
    """
    if relative(module).removeprefix("src/") in MNE_ALLOWED:
        pytest.skip("permitted by MNE_ALLOWED")
    hits = mne_calls(module.read_text(encoding="utf-8"))
    assert hits == [], (
        f"{relative(module)} imports MNE:\n  " + "\n  ".join(hits) + "\n"
        "ADR-0006 permits it in two places only: the reader of story #58 and the filter of #61."
    )


def test_mne_is_called_from_exactly_the_two_places_adr_0006_fixed() -> None:
    """`RNF-7` of `PRD-003` and `CA-15`'s fourth failure, asserted over the list itself.

    The checks above would pass just as happily with a third name in `MNE_ALLOWED`, which is
    precisely the drift `ADR-0006`'s own Consequences call out: *two call sites is a rule, and rules
    erode.* `PRD-003` answered its library question with `scipy` and the ADR carries a dated note
    saying it is unchanged by that answer, so the list is **two** and growing it is an amendment to
    `ADR-0006` and the owner's - not a line added to a test.
    """
    assert sorted(MNE_ALLOWED) == [
        "neuroprofile/data/brainvision.py",
        "neuroprofile/signal/filtering.py",
    ], (
        "MNE_ALLOWED has changed. ADR-0006 names two call sites - the reader of #58 and the filter "
        "of #61 - and a third is an amendment to that ADR, which only the owner may make. "
        "PRD-003's RF-18 chose scipy for the spectrum precisely so that this list stays at two."
    )


@pytest.mark.parametrize("module", modules(PACKAGE), ids=relative)
def test_only_the_one_permitted_module_imports_scipy(module: Path) -> None:
    """`RF-18` and `CA-15`: `scipy.signal.welch` is called from one named place and nowhere else.

    Story `#117` adds exactly one name to `SCIPY_ALLOWED`, which is the point - the one module
    permitted to compute a spectrum says so here, in a file a reviewer reads. What this check
    cannot see is the same thing the MNE one cannot: a function handed in from elsewhere. It is a
    tripwire on the obvious way to break the rule, not a sandbox.
    """
    if relative(module).removeprefix("src/") in SCIPY_ALLOWED:
        pytest.skip("permitted by SCIPY_ALLOWED")
    hits = scipy_calls(module.read_text(encoding="utf-8"))
    assert hits == [], (
        f"{relative(module)} imports scipy:\n  " + "\n  ".join(hits) + "\n"
        "RF-18 permits it in one place only: the spectrum of story #117. A second use of scipy is "
        "a new decision with its own reason, and RF-7's filter stays MNE's."
    )


@pytest.mark.parametrize("module", modules(PACKAGE), ids=relative)
def test_only_the_one_permitted_module_imports_the_estimator(module: Path) -> None:
    """`RF-19` of `PRD-005`, and the definition `CA-3` depends on.

    `CA-3` orders *the commit that adds a module fitting a model* after the frozen floor's, and
    what it looks for is a module in the model layer importing `scikit-learn`. Keeping that to one
    named place is what makes the ordering check about a file a reviewer can point at rather than
    about a shape that might be anywhere.
    """
    if relative(module).removeprefix("src/") in SKLEARN_ALLOWED:
        pytest.skip("permitted by SKLEARN_ALLOWED")
    hits = sklearn_calls(module.read_text(encoding="utf-8"))
    assert hits == [], (
        f"{relative(module)} imports scikit-learn:\n  " + "\n  ".join(hits) + "\n"
        "RF-19 names two steps in one module. A second place that fits a model is a second place "
        "CA-3 has to order against the frozen floor, and a new decision with its own reason."
    )


def test_the_estimator_is_imported_from_exactly_the_one_place_rf_19_names() -> None:
    """The guard, not the skip: the check above passes with a second name in the set."""
    assert sorted(SKLEARN_ALLOWED) == ["neuroprofile/models/estimator.py"], (
        f"SKLEARN_ALLOWED has changed: {sorted(SKLEARN_ALLOWED)}. RF-19 of PRD-005 puts the "
        "estimator in one module, and CA-3 orders that module's first commit after the frozen "
        "floor's. Adding a name here adds something CA-3 must order."
    )


def test_every_third_party_import_in_the_package_is_a_declared_dependency() -> None:
    """`ADR-0002` point 6 and `CA-15`'s first failure: `scipy` used while undeclared fails here.

    This is the `tzdata` shape of issue `#78` caught before it happens rather than after - `scipy`
    was installed in this environment only as MNE's transitive dependency, named in no
    `pyproject.toml`, and a project resting on a package nobody declared is a project whose
    environment nobody can rebuild. The check is over **what the package imports**, so it cannot be
    satisfied by adding a line to a list: a new third-party import fails until it is declared.
    """
    manifest = tomllib.loads((REPO / "pyproject.toml").read_text(encoding="utf-8"))
    runtime: list[str] = manifest["project"]["dependencies"]
    # The runtime list only. A package in the dev group does not make a runtime import declared:
    # that is how an import survives in the repository and fails in whatever installs the wheel.
    declared = {
        requirement.split(">")[0].split("=")[0].split("[")[0].split(";")[0].strip().lower()
        for requirement in runtime
    }
    standard_library = frozenset(sys.stdlib_module_names)
    # An import name is not a distribution name - `import yaml` is `pyyaml` - so the installed
    # metadata does the translation rather than a table somebody maintains by hand. An import that
    # resolves to no installed distribution is reported under its own name, which is the honest
    # answer: nothing in this environment provides it.
    distributions = packages_distributions()
    undeclared: list[str] = []
    for module in modules(PACKAGE):
        tree = ast.parse(module.read_text(encoding="utf-8"))
        for name, line in imported_names(tree):
            root = name.split(".")[0]
            if root in standard_library or root == "neuroprofile":
                continue
            provided_by = {found.lower() for found in distributions.get(root, [root])}
            if provided_by & declared:
                continue
            undeclared.append(f"{relative(module)} line {line}: imports {root}")
    assert sorted(set(undeclared)) == [], (
        "these imports are not declared in pyproject.toml:\n  "
        + "\n  ".join(sorted(set(undeclared)))
        + "\nADR-0002 point 6: a dependency is declared by the task that first needs it, with the "
        "reason in its pull request. An undeclared one is issue #78's tzdata."
    )


@pytest.mark.parametrize("module", modules(PACKAGE), ids=relative)
def test_no_module_reaches_the_network(module: Path) -> None:
    """Requirement `RNF-6`. Story #33 adds one name to `NETWORK_ALLOWED`, and nothing else does."""
    if relative(module).removeprefix("src/") in NETWORK_ALLOWED:
        pytest.skip("permitted by NETWORK_ALLOWED")
    hits = network_reaches(module.read_text(encoding="utf-8"))
    assert hits == [], (
        f"{relative(module)} reaches the network:\n  " + "\n  ".join(hits) + "\n"
        "The acquisition command of story #33 is the only module that may."
    )


def test_the_network_is_reachable_from_exactly_the_one_place_rnf_6_fixed() -> None:
    """`RF-17` of `PRD-005`, the guard the test above does not give.

    `test_no_module_reaches_the_network` skips whatever `NETWORK_ALLOWED` names, so it would pass
    just as happily with a second name in there - exactly the hole
    `test_mne_is_called_from_exactly_the_two_places_adr_0006_fixed` was written to close for MNE.
    `RF-17` says the set keeps naming the acquisition command **alone**, and a requirement whose
    only test can be satisfied by editing a constant is not being checked.
    """
    assert sorted(NETWORK_ALLOWED) == ["neuroprofile/data/acquire.py"], (
        f"NETWORK_ALLOWED has changed: {sorted(NETWORK_ALLOWED)}. RNF-6 names the acquisition "
        "command as the only module that may reach the network, and PRD-005's RF-17 requires the "
        "set to keep naming it alone. Adding a name here is a scope change and belongs in a PRD "
        "before it belongs in this constant."
    )


# --- criterion CA-6: the suite runs without any real data ---------------------------------


def repo_rooted_raw_paths(source: str) -> list[str]:
    """Paths assembled from `REPO` that lead into `raw`. Criterion `CA-6`'s enforceable half.

    Precise on purpose. A scan for the literal string flags a docstring that merely *mentions* the
    directory, and `test_docs_contract.py` and `test_guard_paths.py` both name it legitimately —
    one tests the checker that keeps it out of commits, the other tests the guard that refuses to
    delete it. What is dangerous is a path **built from the repository root**, and that is a shape.
    """
    found: list[str] = []
    for node in ast.walk(ast.parse(source)):
        if not isinstance(node, ast.BinOp) or not isinstance(node.op, ast.Div):
            continue
        segments: list[str] = []
        current: ast.expr = node
        while isinstance(current, ast.BinOp) and isinstance(current.op, ast.Div):
            right = current.right
            if isinstance(right, ast.Constant) and isinstance(right.value, str):
                segments.append(right.value)
            current = current.left
        if not (isinstance(current, ast.Name) and current.id == "REPO"):
            continue
        joined = "/".join(reversed(segments))
        if "raw" in joined.split("/"):
            found.append(f"line {node.lineno}: REPO / {joined}")
    return found


def test_a_repo_rooted_raw_path_is_detected() -> None:
    assert repo_rooted_raw_paths('x = REPO / "data" / "raw" / "DS-003"')


def test_the_same_path_under_tmp_path_is_not() -> None:
    """Every fixture in this suite builds its own tree, and that is the correct way."""
    assert repo_rooted_raw_paths('x = tmp_path / "data" / "raw" / "DS-003"') == []


def test_another_repo_rooted_path_is_not() -> None:
    assert repo_rooted_raw_paths('x = REPO / "data" / "manifests" / "_template.yaml"') == []


def test_merely_naming_the_directory_in_prose_is_not() -> None:
    assert repo_rooted_raw_paths('"""data/raw/ is gitignored."""') == []


def test_no_test_builds_a_path_into_the_repositorys_own_raw_data() -> None:
    """Criterion `CA-6`, after the check that could not survive its own success.

    Until 2026-12-10 this asserted that `data/raw/` was **empty**. That was a usable proxy while
    nothing had been downloaded, and story `#33` made it wrong within the hour: the owner approved
    the download, `DS-003` arrived, and the assertion failed on the one machine where the project
    was working exactly as designed. **A check whose repair is "delete the dataset" is checking the
    wrong thing.**

    `CA-6` is about no test *leaning on* a local copy — the thing that makes a suite pass on one
    machine and nowhere else. So that is what is asserted now, and the dataset is allowed to exist.

    *Widened 2026-12-30:* `conftest.py` is read too. It arrived that day carrying the fixture every
    other module gets its recording from, and a shared fixture is the one file where a path into the
    real copy would spread furthest — while being the one file a glob for `test_*.py` does not see.
    """
    offenders: list[str] = []
    for path in sorted([*TESTS.glob("test_*.py"), *TESTS.glob("conftest.py")]):
        hits = repo_rooted_raw_paths(path.read_text(encoding="utf-8"))
        offenders.extend(f"{relative(path)}, {hit}" for hit in hits)
    assert offenders == [], (
        "these tests build a path into the repository's own raw data:\n  "
        + "\n  ".join(offenders)
        + "\nA suite that leans on a local copy is not reproducible. Build a tree in tmp_path."
    )


def test_the_raw_directory_is_kept_out_of_git() -> None:
    """`ADR-0003` point 2, asserted rather than trusted: the bytes never enter the repository."""
    ignored = (REPO / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert "data" + "/raw/" in ignored, (
        "data/raw/ is not in .gitignore. ADR-0003: EEG data never enters Git, and what is "
        "versioned is the manifest with its sha256."
    )
