---
date: 2026-12-08
type: decision
refs: [ADR-0004]
---

# The secrets rule acquires a mechanism

## What changed

Secret scanning and push protection are enabled on the repository, and the canon's secrets rule
now names the mechanism instead of describing only an intention.

| Feature | Before | After |
| --- | --- | --- |
| `secret_scanning` | `disabled` | **`enabled`** |
| `secret_scanning_push_protection` | `disabled` | **`enabled`** |
| `secret_scanning_non_provider_patterns` | `disabled` | `disabled` — not authorised |
| `secret_scanning_validity_checks` | `disabled` | `disabled` — not authorised |
| `dependabot_security_updates` | `disabled` | `disabled` — deliberately, see below |

## Why, and why push protection is the half that matters

`CLAUDE.md` has said since 2026-12-07 that `.secrets/` is never committed and that API keys never
travel in a chat message. The 2026-12-07 audit measured what held that up and said so plainly:
*"the rule in `CLAUDE.md` that `.secrets/` is never committed is held up by `.gitignore` and by
discipline alone: nothing on the platform will stop a key that reaches a commit."*

`.gitignore` only covers a path that is already known. It does nothing about a key pasted into a
configuration file, a test fixture, a notebook or a logbook entry, and this repository is about to
start handling dataset credentials and will eventually hold model API keys. **Scanning finds a
secret after it is pushed; push protection refuses the push.** The two are a detector and a gate,
and the gate is the one that changes an outcome.

This is the same reasoning as the two changes before it tonight: a rule that exists in writing and
has nothing behind it is not a guarantee, it is an intention.

## The rule the canon gains, which is the part a mechanism cannot supply

> A push rejected for a secret is never worked around: the key is rotated.

Push protection can be bypassed with a reason — that is deliberate on GitHub's part, because a
false positive must not stop work. The failure mode is therefore not the gate missing a key, it is
somebody clicking through the gate for a real one. The gate cannot decide that; the canon can, and
now does.

## Why the other three stay off

- **Non-provider patterns** and **validity checks** were not authorised. Validity checks in
  particular send candidate secrets to the provider to ask whether they are live, which is an
  outward flow of exactly the material this rule exists to contain, and it is not something to
  switch on in passing.
- **Code scanning** stays off for the reason measured earlier today: `src/` holds two modules, so
  a CodeQL workflow would be a check with nothing to find. The trigger is the first pipeline.
- **Dependabot security updates** stay off on the grounds already recorded in the 2026-12-07
  audit, and they have not changed: `pyproject.toml` declares no runtime dependencies, and *"an
  agent-shaped repository should not acquire an unbudgeted author before the factory that governs
  authorship exists."* The trigger is `numpy` or `mne` entering the dependencies.

## Alternatives discarded

- **Enable everything the API offers.** Rejected. Three of the five features change what the
  platform does with the repository's contents or who may open a pull request against it, and the
  owner authorised two.
- **A `pre-commit` hook scanning for secrets.** Rejected for now, and the reason is ADR-0002: it
  would be a second enforcement mechanism on the development machine only, while the one that
  matters has to hold for an agent pushing from anywhere. It is also not free — it would be the
  first `pre-commit` in the repository. Worth revisiting when the factory pushes unattended.
- **Document it in `docs/process/platforms.md`.** Rejected: that document is about Windows and
  macOS behaviour, not about repository settings. The canon's own secrets bullet is where the rule
  already lives, so that is where the mechanism belongs.

## What was measured

| Claim | Command |
| --- | --- |
| The five features were all `disabled` before | `gh api repos/Alimander73/NeuroProfile --jq '.security_and_analysis'` |
| Two are now `enabled`, the other three untouched | same command after `gh api -X PATCH … --input` |
| Suite and contract pass, **116 passed** | `uv run --frozen pytest -q` |
| Lint and format clean | `uv run --frozen ruff check .`, `uv run --frozen ruff format --check .` |
| The canon is within its ceiling, **4103 of 8000 bytes** | `wc -c CLAUDE.md`, asserted by `tests/test_canon_size.py` |

## What could not be verified

**Push protection has not been seen to refuse anything.** Proving it would mean pushing a real
credential pattern at the repository, and a deliberately planted secret in a public repository's
history is not a test worth running — a bypassed or partially-applied push would leave it there.
So the gate is configured and unexercised, which is stated here rather than implied, because this
repository has twice found a control that looked healthy and was not. If it ever fires, the entry
that records it is the real verification.

## Pending

| Pending | Owner |
| --- | --- |
| Code scanning, on the first pipeline | the owner |
| Dependabot security updates, when a runtime dependency exists | the owner |
| A secret-scanning control that is actually exercised | nobody yet; it is recorded as unexercised |
