# ADR-0003 — EEG data outside Git, manifests inside

- **Status:** accepted
- **Date:** 2026-12-07
- **Amended 2026-12-10:** point 1 enumerates what a manifest records and names the source URL, not
  a DOI. `PRD-001`'s requirement `RF-1` names a `DatasetDOI`, `data/manifests/_template.yaml` had
  no field for it, and the loader refuses unknown keys — so the two documents would have
  contradicted each other the moment anyone wrote a real manifest. The owner decided to add the
  field. **`source.doi` is part of the shape**: the key is required, an empty value means the
  provider mints none, and a value that is not a DOI is refused rather than stored. This also
  answers, in part, something this ADR left open under *Bad or to watch* — it names "a provider
  snapshot identifier" as an unsettled mitigation for a dataset that is withdrawn or re-released,
  and a DOI is that identifier. It does not recover withdrawn bytes, so that risk is reduced and
  not closed.

## Context

The MVP starts from public scientific datasets rather than its own acquisition campaign. The three
candidates named in the specification are, by its own figures:

| Candidate | Participants | Channels | Approx. size | Licence stated |
|---|---|---|---|---|
| Cognitive Overload and Rest (NEMAR / OpenNeuro) | 124 | 64 | 202 GB | CC0 |
| Neuroergonomic 2021 (NEMAR) | 15 | 62 | 1.22 GB | CC-BY-SA-4.0 |
| Cognitive Workload 8-Level Arithmetic (NEMAR) | 18 | 19 | 1.92 GB | CC0 |

Git stores whole copies of binary files, so a 202 GB dataset cannot live in a Git repository at
all, and even the 1.9 GB one would make every clone unusable. Git LFS moves the problem to a quota
rather than removing it.

At the same time, a scientific result is worthless if nobody can tell which bytes produced it, and
the reference practice is blunt about it: if the source is not in the repository, the claim is not
checkable. Both things have to hold at once.

## Options considered

**1. Commit the data.** Rejected on size, and on licence: not every candidate permits
redistribution, and `CC-BY-SA-4.0` would impose share-alike obligations on this repository.

**2. Git LFS.** Rejected. It keeps the files conceptually in the repository but turns size into a
storage and bandwidth quota that 202 GB exhausts immediately, and it adds a required client on
both platforms.

**3. DVC or a similar data-versioning tool.** Not rejected on merit, deferred. It would give
content-addressed storage and a cache, but it needs a remote to be decided and paid for, and the
datasets are already hosted, immutable and publicly addressable by their providers. Revisit with a
superseding ADR when the project produces derived data worth sharing.

**4. Manifests in Git, bytes outside (chosen).**

## Decision

**EEG data never enters Git. What is versioned is a manifest per dataset, and the raw directories
are ignored.**

1. **One manifest per dataset**, `data/manifests/DS-NNN-<slug>.yaml`, versioned. It records the
   identity and version of the dataset, its source URL, its licence and where that licence was
   read, who may use it for what, and for every file included: the relative path, the size and its
   **`sha256`**. The shape is fixed by `data/manifests/_template.yaml`.
2. **`data/raw/`, `data/interim/`, `data/processed/` and `data/cache/` are in `.gitignore`.** A
   result is reproduced by fetching the files named in the manifest and verifying their checksums,
   not by cloning them.
3. **Selective download.** The 202 GB candidate is never fetched whole: the manifest lists the
   subset actually used, which is what makes the dataset usable at all and what makes "the subset"
   a stated, reviewable decision rather than an accident of whoever ran the download.
4. **Verification is a precondition, not a courtesy.** A pipeline refuses to run on a file whose
   checksum does not match its manifest. A mismatch is an error, never a warning.
5. **A dataset is entered only after its datasheet exists** in `docs/science/datasets/`, reviewed
   against its publication, labels, acquisition conditions and licence. Downloading data is a
   decision for the owner, not a routine agent task.
6. **No personal data.** Only de-identified public datasets. If a future dataset carries anything
   identifying, that is a separate decision with its own ADR, not an extension of this one.

## Consequences

**Good**

- The repository stays small enough to clone on either platform.
- Any number in the project can be traced to a dataset version and a set of checksums.
- The licence of each dataset is recorded where it is used, with the date it was read.
- The downloaded subset is explicit, which is itself a scientific decision worth reviewing.

**Bad or to watch**

- **Reproduction needs the network and needs the provider to still be serving the files.** If a
  dataset is withdrawn or re-released, the manifest proves what was used but cannot recover it.
  A mitigation (an archival copy, or a provider snapshot identifier) is an open question, not
  something this ADR settles.
- Computing `sha256` over 202 GB is slow. Only the selected subset is hashed, and the cost is
  stated in the manifest's own metadata rather than hidden.
- A manifest can drift from what is on disk if someone edits files by hand. The checksum check is
  what detects it, which is why it must fail the run rather than warn.
- Derived artifacts (preprocessed epochs, feature matrices) are not versioned at all today. They
  are reproducible from the manifest plus the pipeline commit; if that turns out to be too slow to
  be practical, that is the trigger to revisit option 3.
