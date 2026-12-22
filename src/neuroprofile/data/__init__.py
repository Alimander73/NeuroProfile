"""The only layer that touches the filesystem.

Everything that reads a byte from disk lives here: manifests, checksums, dataset readers. The rule
is in `../../../docs/architecture/overview.md` and it is not stylistic — it is what keeps Windows
and macOS from diverging, because every path decision in the project is made in one directory
(ADR-0002, point 3).

`tests/test_layer_boundaries.py` asserts it: a module outside this package that imports `pathlib`,
`os`, `shutil` or `io`, or calls `open`, fails the suite. The test is static and reads the source,
so it costs nothing and cannot be satisfied by a mock.

Nothing here preprocesses. This layer registers, verifies and reports; it never drops an epoch,
repairs an artefact or filters a channel, because that is preprocessing and this layer does none
(`PRD-001`, requirement `RF-9`). `Q-007` — what rejects a recording — closed on 2026-12-22, and its
thresholds belong to the layer that first computes a number, never to this one.
"""

__all__: list[str] = []
