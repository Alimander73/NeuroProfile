"""Signal processing: arrays in, arrays out, and never a file.

`RNF-1` of `PRD-002`: the filesystem boundary of `PRD-001` holds, and only
`src/neuroprofile/data/` touches the disk. `ADR-0006` adds the second boundary — MNE is a tool at
two call sites, not this project's architecture, and no MNE object crosses into this package. Both
are asserted by `tests/test_layer_boundaries.py` over this source rather than described in a
document.

What this package *does* import from `data/` is its frozen value objects: `Samples`, `Trial`,
`BaselineWindow`. They are measurements with their provenance attached, not readers, and taking them
whole is what stops a caller handing an array one rate and a window another.
"""
