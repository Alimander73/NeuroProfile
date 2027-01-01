"""The model layer: what fits, what scores, and the floor that was named before either existed.

`RNF-2` of `PRD-005`: **this layer touches no files.** Reading `PRD-004`'s table is `data/`'s job
and this package receives rows. `tests/test_layer_boundaries.py` asserts it, and that is why the
ordering check of `RF-1` lives in the test suite rather than here - reading the repository's own
history means running `git`, which is the filesystem and a subprocess, and no module outside
`data/` may do either.
"""
