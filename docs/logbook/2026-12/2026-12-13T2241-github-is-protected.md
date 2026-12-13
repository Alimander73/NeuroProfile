---
date: 2026-12-13
type: note
refs: [ADR-0004, issue-80]
---

# An agent cannot rewrite the CI that judges it, and the control that said so was not testing it

Second of the five pieces of factory work cut today. It implements `ADR-0004` point 5 and the
*Recorded, not decided* paragraph of its 2026-12-13 amendment, which says in as many words that
adding `.github/` *"is recommended as part of the orchestrator's work and belongs in an issue, not
in a note."*

## The hole, and what it actually was

```
$ grep -n "github" .claude/hooks/guard_paths.py
$
```

Nothing. `PROTECTED` carried eight prefixes to the reference's five — stricter where it matters for
a scientific project, since an agent here cannot touch `docs/science/` or `tests/` and therefore
cannot change what counts as a correct result — but the configuration that decides **whether the
checks run at all** was in neither list.

It was not an open door: an agent writes only inside its granted `write_paths`, and no agent is
declared. What was missing is the **override that ignores any grant**, which is what `PROTECTED` is
for and the reason the other eight are in it rather than merely left out of every grant.

`.github/` is now the ninth, with the reason in the guard's own voice: *an agent does not rewrite
the CI that judges its own pull request.*

## The finding that cost more than the fix

Writing the test first did not just show a missing prefix. It showed that **the positive control for
all eight existing prefixes was not testing what it claimed to test.**

`test_a_protected_path_is_refused_even_when_the_budget_grants_it` granted `["./"]`, calling itself
*"the point of the protected list: a budget cannot grant its way past it"*. **`["./"]` grants
nothing.** A repository-relative path never starts with `./`, so every case was being refused — the
eight passing because the protected check runs *before* the write-paths check, not because a grant
had been overridden. The test would have passed identically with `PROTECTED` empty and every path
merely ungranted.

`.github/workflows/ci.yml` is what made it visible, because it is the one case where the protected
check does not fire and the write-paths check answers instead:

```
E       assert 'protected path' in "researcher was refused by ADR-0004:
        this agent may write only in ['./']; it tried .github/workflows/ci.yml"
```

Refused, yes — for the wrong reason, and only because nothing had granted it. The grant is now
`[""]`, a prefix of every path, so the budget really does grant everything and the refusal really is
the protected list's. With that correction the failure is unambiguous:

```
E       AssertionError: .github/workflows/ci.yml was allowed
E       assert 0 == 2
```

**Exit code 0.** Granted and allowed, which is precisely the case `PROTECTED` exists to answer.

## A second control, because the two lists were copies

`tests/test_budgets.py` carried `UNGRANTABLE`, a hand-written copy of the guard's prefixes, to catch
a budget declaring what the guard refuses anyway. Nothing held the two together, so a prefix added
to one and forgotten in the other would stop catching exactly the grant nobody thought of — the only
kind that gets written. `test_the_ungrantable_list_is_the_guard_s_own_list` now compares the
declaration against the enforcement by importing it, rather than against a second copy of it. It was
seen to fail too.

## Numbers

`644 passed, 3 skipped` on this branch against the 642 of this morning; `ruff check .`,
`ruff format --check .` and `mypy` clean. No ADR is edited: the addition is recorded here and in the
pull request, citing the amendment that asked for it, and `docs/process/agents.md` carries it in its
*what agents will never be allowed to do* list with its date and its issue.
