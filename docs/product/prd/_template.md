---
id: PRD-NNN
status: draft
priority: medium
depends_on: []
epic: null
---

# PRD-NNN — Title

## 1. Problem

What is not possible today, and for whom.

## 2. Outcome

What becomes possible. Written so that the owner can tell whether it happened.

## 3. Out of scope

What this PRD explicitly does not cover, so that nobody builds it by inference.

## 4. Functional requirements

**Every PRD numbers from `RF-1`, so a reference can resolve to two requirements.** The rule, which
every PRD carries: **a bare `RF-n` is this document's own, and another PRD's is written
`PRD-003`'s `RF-n`.** Write the PRD's name even where the context looks obvious — `PRD-005` cited
four of `PRD-003`'s bare and each one resolved to a different requirement of `PRD-005` itself, for a
day, until the document was read end to end (`#197`, closed on the owner's answer that this rule is
enough and no structural renumbering is wanted). The same applies to `RNF-n` and `CA-n`.

- **RF-1** — ...

## 5. Non-functional requirements

- **RNF-1** — ...

## 6. Acceptance criteria

Each one must be checkable, and at least one must be something an agent cannot satisfy on its own.

- **CA-1** — ...

## 7. Scientific dependencies

Which questions of [`../../science/open-questions.md`](../../science/open-questions.md) must be
answered before this PRD can be implemented, and which datasets it assumes.

## 8. Open questions

Blocking ones keep the PRD in `draft`.

## 9. History

| Date | Change | Reason |
|---|---|---|
| YYYY-MM-DD | Created | |
