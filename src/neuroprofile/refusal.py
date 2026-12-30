"""What a refusal means, and what it does not: the two bases the command tells apart.

Issue `#176`, decided by the owner on 2026-12-30 after the measurement in its comments. Until then
`features_command.main` caught **four exception names** — `DatasetError`, `SamplesError`,
`TableError`, `ReportingError` — and the modules its walk calls raise **ten more** families. A list
of names is always one module behind, and it answers the wrong question: not *what kind of problem
is this?* but *which module happened to raise it?*

## The rule

| Base | Means | What the command does |
| --- | --- | --- |
| `RefusalError` | **this input cannot be processed**, and why | the reason, and exit `2` |
| `InvariantError` | **this code contradicts itself** | nothing: it ends in a traceback |

A traceback is the right outcome for the second. A stack trace is what a programming mistake should
produce, because the person who can fix it is reading the stack, and reporting it as *unusable
input* would send them to inspect a file that is fine.

## Why this module has no dependencies and sits in neither layer

`docs/architecture/overview.md` carries the layer rules, and a base class that `data/` and `signal/`
both import is shared by two layers that otherwise only meet in `domain/`. It is declared here and
not inside either: this module imports nothing but `__future__`, knows nothing about recordings or
spectra, and is imported for nothing but these two names. A module that cannot do anything cannot
become the place the layers leak into each other. The owner approved that placement with the rule,
and `overview.md` records it.

## What the measurement found, and why the answer is not "ten doors to close"

Reading the raise sites one by one — the comment on `#176` carries the table — **five of the ten
families are invariants only**: `RejectionError` and `SpectrumError` check that a segment is
two-dimensional and holds a channel and a sample, `AttenuationError` refuses to read a figure off a
curve between measured points, `BandError` refuses a band that is not one of `RF-2`'s five, and
`ProvenanceError` catches an epoch whose length `PRD-002` guarantees. **None of those can be caused
by a file**, and the command tracebacking on them is correct rather than a gap.

So the rule closes fewer doors than `#176` first implied, and that is the finding: counting the
families said ten, reading them said three and two halves. `FeatureError` and `MontageError` are
left for a separate decision, named in the pull request rather than swept in.

## The precedent this follows

`NormalisationError` and `LeakageError` were already `AssertionError` subclasses before this module
existed. The distinction was in the repository, stated in two classes' base and nowhere a reader
would meet it as a rule. They are not reparented here: `LeakageError` is about a leakage assertion
and belongs to `validation.py`'s own argument, and renaming bases nobody asked about is how a rule
turns into a sweep.
"""

from __future__ import annotations

__all__ = ["InvariantError", "RefusalError"]


class RefusalError(ValueError):
    """This input cannot be processed. The command prints the reason and exits `2`.

    A `ValueError` because that is what every family that now inherits it already was, so no caller
    catching `ValueError` changes behaviour on the day this arrives.

    Subclasses keep their own `__init__`: each one already names what it is about and lists every
    problem at once rather than the first, and this base takes nothing away from that.
    """


class InvariantError(AssertionError):
    """This code contradicts itself. Nothing catches it, and that is the point.

    An `AssertionError` and not a `ValueError`, following `NormalisationError`: it is not a value
    that was wrong, it is a guarantee this repository makes to itself that did not hold.
    """
