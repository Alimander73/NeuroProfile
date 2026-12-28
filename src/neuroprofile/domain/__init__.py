"""Entities and rules, and the services that chain the layers.

`docs/architecture/overview.md` places this layer between `api/` and `signal/`, with one rule
written for it before it existed: *`api/` never imports `signal/` or `models/` directly — it goes
through a service in `domain/`, so that the pipeline can run without a web server.*

Story `#140` of `PRD-004` created the first module here, and the reason is the same rule read for
the other consumer. The reporting command needs the layers chained end to end; `signal/` may not
touch disk and `data/` is the only layer that may, so the chaining belongs to neither. The owner
chose this layer on 2026-12-28 over putting the chain in the entry point.

**Nothing here touches the filesystem**, which `tests/test_layer_boundaries.py` asserts over every
module outside `data/`. A service receives what `data/` has already read and returns objects; the
caller writes them.
"""
