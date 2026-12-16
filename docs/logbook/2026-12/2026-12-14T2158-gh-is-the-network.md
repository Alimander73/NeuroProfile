---
date: 2026-12-14
type: decision
refs: [ADR-0004, issue-89]
---

# `network: false` now withholds the network, because the guard knows that `gh` is a network client

A gap found on 2026-12-13 while the first agent was declared, recorded then rather than exploited,
and closed today. The guard's `NETWORK` pattern — consulted only when a budget withholds the
network — named `curl`, `wget`, `nc`, `ncat`, `telnet`, `ssh`, `scp`, `sftp`, `rsync` and git's
remote verbs, and **did not name `gh`**. So `network: false` was a closed door beside an open one.

## What was observed, before anything was changed

```
grep -n "NETWORK" .claude/hooks/guard_paths.py
31:``FACTORY_NETWORK``
93:NETWORK = re.compile(
167:    if os.environ.get("FACTORY_NETWORK", "").casefold() != "true" and NETWORK.search(command):
```

The hook was then fed its own payload on stdin with `FACTORY_AGENT` set and `FACTORY_NETWORK`
unset, which is exactly the state of an agent whose budget withholds the network:

| Command | Guard |
| --- | --- |
| `gh api repos/Alimander73/NeuroProfile/issues` | `exit=0` — allowed |
| `gh repo clone Alimander73/NeuroProfile` | `exit=0` — allowed |
| `gh release download v1` | `exit=0` — allowed |
| `curl https://example.com` | `exit=2`, *"this agent's budget does not grant it the network"* |

Nothing in the repository depended on the gap, and that is the part worth keeping: the
`QA & Validation Engineer` declares `network: true`, which is the truth, because its job is
`gh pr view` and `gh pr comment`. **The gap was found by declaring the truth rather than by
exploiting it**, which is why it was findable at all — a `false` written for appearances would have
looked tighter and would have hidden it.

## The decision, and the two shapes that were refused

`gh` is not one command but many, and most of its subcommands are harmless reads of a pull request,
so the shape of the refusal was the owner's. Three were put to him today with their trade-offs and
a recommendation; he chose **A**, the recommended one.

- **A — `gh` joins the pattern whole.** Chosen. Every `gh` subcommand that does anything talks to
  api.github.com, `gh pr view` included, so refusing all of it is the truthful reading of
  `network: false` rather than an over-reach. It is one word in one regular expression: no new key,
  no new environment variable, no new concept. And a subcommand GitHub invents tomorrow is born
  refused.
- **B — only the subcommands that transfer data** (`gh api`, `gh repo clone`, `gh release
  download`, `gh run download`, `gh gist`). Refused for two reasons, the second the graver: a narrow
  list is a list the next subcommand escapes, and the escape is silent; and it would leave
  `network: false` granting network reads, which quietly redefines the key as "no downloads" —
  a different thing that nobody decided.
- **C — the list inverted**: every `gh` refused except a declared short list that does not leave the
  machine (`gh --version`, `gh config get`). Refused as A with an exception list that serves nobody
  today, since an agent without the network has no use for `gh --version` either.

A fourth shape was named in order to be refused on the record: splitting the key into
`network: false` plus a separate `github: read` grant. It answers A's one real cost — an agent that
wants only `gh pr view` must declare `network: true`, which also grants it `curl`, so the grant is
coarse — but it adds a key to `budgets.yaml`, an environment variable and a reader in the
orchestrator, for an agent that does not exist. It is revisited when a real agent asks for it, and
not before.

## The test was seen to fail, which for the factory is the whole point

`workflow.md`'s third track does not waive the test that must be seen to fail, because *a guard with
no proof that it refuses is decoration* (`ADR-0004`, Consequences). The twelve commands of
`NETWORK_COMMANDS` were written against the unchanged guard first:

```
8 failed, 63 passed in 4.95s
```

Eight failures, all eight of them the `gh` entries, each reading `was allowed` — and the four
non-`gh` entries passing, which is what says the new list did not simply break the gate. The fix is
one name added to one alternation. After it: `71 passed`.

Both directions are asserted over the same twelve commands, because a gate that refuses `gh pr view`
to the agent whose whole job is `gh pr view` would be a brick and not a gate. A third control stayed
in `ALLOWED_COMMANDS`: `uv run pytest tests/test_guard_paths.py -k gh`, which is `gh` as a word that
is not the command. Without it, widening the pattern to a bare `\bgh\b` would pass the suite while
refusing a legitimate test selection.

## What is still not covered, written down so that silence is not read as safety

The names are anchored to command position, so `FOO=1 gh api` and `xargs gh api` are not matched —
exactly as they are not for `curl`. This guard does not parse the shell and never claimed to; the
limit is the one its own docstring already states. The interpreter escape that would make the gate
trivial to walk around, `python -c`, is banned outright, and a script in a file is not. The gate is
a declaration with teeth, not a sandbox. `factory/README.md`'s *What it does not cover* now says
this, and `budgets.yaml`'s comment on the `network` key no longer states the gap as an open fact: it
records that the declaration was true before the fix and is enforced after it.

## What was not touched

No accepted ADR. `ADR-0004`'s 2026-12-13 amendment handled the analogous `.github/` gap by saying it
*"is a tightening of a security control and belongs in an issue, not in a note"*, so this followed
the same path: issue `#89` citing point 6, this entry, and the pull request. Point 5 is untouched,
because nothing here changes a path. Point 6's outright refusals — `gh pr merge`, `review`, `close`
and `ready`, whatever the network grant — are unchanged and are not what this was about.

The guard has still never refused anything in a real run: `ops/runs/` is empty, because the `claude`
CLI is not installed on the declared launching machine. What is proved today is proved in tests, and
that distinction is the reason this entry says it.

## Numbers, with the commands that produced them

| Check | Command | Result |
| --- | --- | --- |
| Suite | `uv run pytest -q` | `765 passed, 3 skipped in 19.62s` |
| Lint | `uv run ruff check .` | `All checks passed!` |
| Format | `uv run ruff format --check .` | `155 files already formatted` |
| Types | `uv run mypy` | `Success: no issues found in 46 source files` |

`main` carries **744 passed, 3 skipped** at `a502284`, measured here today with the same command —
**not the 740 this task was briefed with**, which was four stale. The difference of 21 is accounted
for exactly: the network section went from 2 tests to 24 (twelve commands asserted in both
directions), and `ALLOWED_COMMANDS` lost its two `gh` entries and gained one control, so
`744 − 2 + 24 − 1 = 765`.
