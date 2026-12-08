---
date: 2026-12-08
type: decision
refs: [ADR-0001, ADR-0002, ADR-0004, PR-16]
---

# A trigger fired three hours after it was written, and was honoured the same session

## What changed

`strict: true` on `main`'s branch protection: a pull request may not merge unless its branch
contains the current `main`. `ADR-0001` carries a second dated note with the reason and with the
counter-trigger that would reverse it.

| Setting | Before | After |
| --- | --- | --- |
| `required_status_checks.strict` | `false` | **`true`** |
| `required_status_checks.contexts` | three | unchanged |
| `enforce_admins` | off | unchanged |
| `required_linear_history` | off | unchanged |

## Why now, and this is the whole argument

The amendment written at 22:10 left up-to-date branches unrequired and named what would turn them
on: *"the first pull request that carries source code rather than documentation."* `#16` was that
pull request — `mypy`, a `py.typed` marker, and annotations in the guard, the ledger and three test
modules.

**The trigger fired about three hours after it was written.**

On the day this repository found four conditions that had expired with nobody acting on them —
branch protection's own exception, unenforced for eleven hours after the repository went public;
`mypy`'s deferral, seven hours after its module reached `main`; `ADR-0004`'s false claim about the
guard, seven hours after the incident that disproved it; and a measured fact left stale in four
places for two hours — the cost of not honouring a trigger is not the missed control. It is that
**triggers become decorative**, and this project writes a great many of them.

## What it buys, concretely

A green check now means green on the **merge result** rather than on the branch as it was. That is
the gap the 15:00 entry measured and could not close: four branches passing separately at 43 and 92
tests, never run against each other until all four were on `main` together at 116.

And it replaces a manual step with a mechanism. This evening six pull requests were merged; two
shared `CLAUDE.md` and two shared `pyproject.toml`, in different sections each time. Both
combinations were verified by bringing `main` into the branch, running the four checks locally,
pushing and waiting for CI before merging — which worked, and depended entirely on somebody reading
the diffs and noticing. The 17:00 entry had already named that failure mode in a different context:
*"a manual step nobody will remember, which is how a convention becomes a gap."* Noticing is not a
control.

## Why this was the free moment

`gh pr list --state open` → **`0`**. Nothing was in flight, so nothing needed rebasing. That moment
existed only because the queue had just been emptied, and it will not exist again once work is
continuous — which is the practical reason to take it now rather than the principled one above.

## The cost, stated before it arrives

Each merge invalidates every other open pull request, so a queue of *N* costs *N−1* extra CI
passes. The six of this evening would have cost roughly fifteen runs instead of the two done by
hand. That bites hardest when the factory opens `agent/<agent>/<run_id>` branches in parallel,
which is precisely what concurrency is for.

And it crosses the other live trigger. `ADR-0002`'s second amendment returns `macos-latest` to the
pull-request gate when `numpy`, `scipy`, `torch` or `mne` enters the dependencies —
`grep -c "numpy\|scipy\|torch\|mne" pyproject.toml` → **0** today. When that fires, *N−1* extra
passes meet a runner queue measured at **15 m 02 s**, and merging serialises. Two triggers that are
individually right can be jointly expensive, and whoever lands the first scientific dependency
should read both notes together.

> **Counter-trigger, written into `ADR-0001` rather than left as an intention:** if a queue of
> parallel agent pull requests makes merging serialise, `strict` is revisited **with the
> measurements from `ops/runs/`** — not because it is annoying. `ADR-0004` point 3 already makes
> that the rule for every number in the budget file; this is the same rule applied to a protection
> setting.

## Alternatives discarded

- **Leave it off until the pipeline starts.** Rejected, and it was the live alternative. By then
  there would be pull requests in flight, so the change would cost rebases, and the register would
  carry a fifth fired-and-unattended trigger. The argument for waiting was that the cost is paid
  under concurrency and the benefit is too — true, but it ignores that today the cost is zero and
  the benefit is the mechanism existing before it is needed.
- **Rely on keeping queues short instead.** This is what the 15:00 entry actually concluded —
  *"the standing argument against letting a queue grow four deep"* — and it is good practice that
  does not stop being good. Rejected as a substitute because it is a habit, and the whole subject
  of this evening is rules that had nothing behind them.
- **`required_linear_history: true` as well.** Rejected, unchanged from 22:10: it forbids merge
  commits, and merge commits are what preserve the decision commit before its implementation.
- **Turn on `enforce_admins` at the same time.** Not done and not asked for. With `strict` on, an
  owner who cannot bypass could be blocked by a slow runner on their own repository, and the weak
  point that nothing stops the owner merging red is already on the record.

## What was measured

| Claim | Command |
| --- | --- |
| `strict` was `false`, the other settings as configured at 22:10 | `gh api repos/Alimander73/NeuroProfile/branches/main/protection --jq '{strict, contexts, admins}'` |
| `strict` is `true` now, nothing else changed | same command after the `PUT` |
| Nothing was in flight | `gh pr list --state open --json number --jq 'length'` → `0` |
| No dependency yet fires `ADR-0002`'s macOS trigger | `grep -c "numpy\|scipy\|torch\|mne" pyproject.toml` → `0` |
| Suite and contract pass, **116 passed** | `uv run --frozen pytest -q` |
| Lint, format and types clean | `uv run --frozen ruff check .`, `ruff format --check .`, `mypy` |

**This pull request is its own first test.** It is the first opened under `strict: true`, so if the
setting works it must contain the current `main` to become mergeable — and if the setting were
misconfigured, this is where that would show.

## What was deliberately not done

- **No existing pull request was rebased**, because there were none.
- **`enforce_admins` was left off**, so the owner retains a way through a slow runner.
- **B3 is not in this pull request.** Moving `macos-latest` off pushes to `main` is a workflow
  change and this is a protection setting; they are separate changes with separate evidence, and
  B3 comes next.

## A correction about this entry's own timestamp, and the ones before it

This entry was first written as `2026-12-09T0010`. The clock said **2026-12-08T2230**
(`date "+%Y-%m-%dT%H%M %Z"`), so both the filename and the `date:` field were wrong, and the date
field was wrong by a day.

The cause is worth recording because it is this project's own rule being broken by the agent that
keeps citing it: the timestamps of this evening's entries were **estimated from the order in which
the work happened** rather than read from the clock. `2026-12-08T2320-the-claim-rename-closed.md`
and `2026-12-08T2335-who-may-merge.md` are on `main` carrying times roughly an hour ahead of when
they were written, for the same reason.

Those two are not edited: the logbook is append-only, and a filename minute is not worth rewriting
merged history over. What is worth writing down is the rule, which the canon already implies and
which had no instance until now: **an entry's timestamp is read, not estimated.** It is the
cheapest possible case of *"a number is reported with the command that produced it"*, and it was
the one being got wrong while four entries tonight were about exactly that.

## Pending

| Pending | Owner |
| --- | --- |
| B3: `macos-latest` off `main` pushes and onto a weekly schedule — five runs on `main` were queued on that job while this was written | agreed, next |
| Reading both triggers together when the first scientific dependency lands | whoever lands it |
