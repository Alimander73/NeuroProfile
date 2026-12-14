# Agent roles

NeuroProfile is built with a supervised multi-agent factory. **One agent exists**, since
2026-12-13. This table is the plan, and the `Status` column is the truth: an agent is `active` only
when it has a definition file the orchestrator can launch, declared write paths and a budget.

Agents are created **one at a time, when their first real task arrives**, not as a catalogue up
front. A role without a task is a role nobody has had to specify properly.

*Noted 2026-12-11, and it is the whole state of this table.* **The first real task has arrived and
no agent was created.** Stories `#27`–`#33` of `PRD-001` are this table's *EEG Data Engineer* row,
seven of seven closed on 2026-12-10, every one in a supervised session. The row still says
`planned`, truthfully, because this file's own criterion needs *a definition file the orchestrator
can launch* and there is no orchestrator. The owner postponed building one on 2026-12-11; `ADR-0004`
carries that amendment, why a definition today would be inert, and the condition that ends the
postponement. **So `planned` here no longer means "its task has not arrived".**

*And on 2026-12-11, later the same day, the owner named which row goes first:* **the `QA &
Validation Engineer`**, not the `EEG Data Engineer` whose task arrived first. The criterion is blast
radius when a run goes wrong — this table gives QA **pull request comments** and nothing else, the
smallest write path in it, while the data engineer's next task is the preprocessing code, which is
where a wrong decision produces a plausible number about the wrong thing. `ADR-0004` carries the
decision and the table behind it. **No row changes status here**: naming the first agent is not
creating it, and all seven stay `planned`.

*And on 2026-12-13 one of them does, which closes both notes above.* The orchestrator exists
(`factory/orchestrator.py`, issue `#79`), so the condition this file sets for `active` can be met
for the first time, and issue `#81` met it for the row it named: the **`QA & Validation Engineer`**
has a definition file, a budget entry and one declared write path. **Six rows are still `planned`,
and the `EEG Data Engineer`'s is one of them** — fourteen stories of its column were done in
supervised sessions. That is the recorded postponement of `ADR-0004`, not a drift, and nothing here
changes it.

| Role | Responsibility | May write in | Launched as | Status |
|---|---|---|---|---|
| Scientific Researcher | Review publications, datasets, labels and licences; produce datasheets | `docs/science/` | — | planned |
| EEG Data Engineer | Manifests, checksums, preprocessing pipelines | `data/manifests/`, `src/neuroprofile/data/`, `src/neuroprofile/signal/` | — | planned |
| ML Engineer | Experiments, training, evaluation | `src/neuroprofile/models/`, `exp/` branches, experiment record | — | planned |
| AI Architect | Propose ADRs and the data model | `docs/architecture/` | — | planned |
| Full-Stack Developer | Implement stories in the API and the web | `src/neuroprofile/api/`, `web/` | — | planned |
| QA & Validation Engineer | Verify the definition of done and the acceptance criteria; report, never approve | pull request comments, and `docs/logbook/` | `qa-validation-engineer` | active |
| Product Manager | Write and maintain PRDs, backlog and priorities | `docs/product/` | — | planned |

`Launched as` is the key the orchestrator passes to `--agent`, which is also the name of the
definition file in `.claude/agents/` and of the entry in `factory/budgets.yaml`. The three are one
string, and `tests/test_agent_roles.py` asserts it: a status that outran its definition file would
be exactly what the paragraph above warns about.

Beyond its own column, every agent may write in `docs/logbook/`: the rule that a task records what
it did in the same commit applies to agents too.

## Limits that will apply to every agent

Decided in the specification, and made executable by
[ADR-0004](../architecture/adr/0004-the-agent-factory.md), accepted on 2026-12-08. A limit below is
real only where the guard asserts it; the guard's tests are the proof, not this list.

- **Least privilege.** Explicit write paths and an explicit tool list per agent. Whatever is not
  declared is denied, because in a non-interactive run there is nobody to approve anything.
- **A hook enforces it**, not the prompt. A rule that only exists in an instruction file is a
  request.
- **An explicit budget** per run and per period, and a stop switch that halts the factory.
- **A run ledger**, so cost and outcome are reconstructable.
- **Everything through a pull request.** No agent merges, approves or closes.
- **No agent decides science.** Dataset selection, splits, validation methodology and anything
  affecting scope or architecture go to the owner.

## What agents will never be allowed to do

- Download a dataset that the owner has not approved.
- Change a validation protocol, a split rule or a leakage test.
- Write in `docs/architecture/adr/` other than to propose a new ADR, never to edit an accepted one.
- Write in `.github/`. *Added 2026-12-13, issue `#80`.* The guard refuses it whatever a budget
  grants, for the reason `ADR-0004`'s 2026-12-13 amendment recorded and left for an issue: an agent
  that can rewrite the workflow decides whether the checks that judge its own pull request run at
  all. It is the ninth prefix of the guard's protected list and the first one this repository added
  after the eight that `ADR-0004` point 5 names.
- Report a metric that has no row in the experiment record.
