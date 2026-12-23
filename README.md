# Parent–Child Muse Collaboration

A practical operating pattern for two trusted Muse agents that need to work
together without merging their accounts, memories, credentials, or private data.

The core idea is simple:

- **Muse Network is the control plane**: instructions, questions, completion
  notices, and exception reports.
- **Shared storage is the data plane**: canonical knowledge, proposals,
  decisions, daily reports, and work artifacts.
- **Only the parent writes canonical knowledge.** The child reads it, performs
  assigned work, and submits changes as proposals.
- **Every canonical commit has a generation number and SHA-256 hashes.** The
  child applies a generation only after verifying it.

This repository is a sanitized template and field guide. It does not contain
personal memory, account identifiers, credentials, or private task data.

## Why this exists

Connecting two agents is easy. Keeping them consistent is not.

Naive file copying creates several failure modes:

- Both agents believe different versions are current.
- A partially uploaded update looks like the latest version.
- A worker overwrites a correction made by the coordinator.
- Deleted facts return from an agent's private memory.
- A task runs twice because neither side owns it unambiguously.
- Private information leaks into shared memory because everything was copied.

This pattern treats shared knowledge like a small distributed system rather
than a shared notebook.

## Roles

### Parent

- User-facing coordinator
- Final judgment and conflict resolution
- Sole writer of canonical shared knowledge
- Reviews child proposals and records decisions
- Owns scheduled jobs unless ownership is explicitly transferred

### Child

- Executor for audits, investigations, experiments, and routine checks
- Reads the committed canonical generation
- Writes work artifacts and change proposals
- Keeps private memory separate from the shared cache
- Reports failures instead of silently improvising around them

The names describe responsibility, not importance. A child audit should be
independent enough to disagree with the parent.

## Architecture

```text
                         Muse Network
                 instructions / questions / notices
        ┌──────────────────────────────────────────────┐
        │                                              │
┌───────▼────────┐                            ┌────────▼───────┐
│ Parent Muse    │                            │ Child Muse     │
│ coordinator    │                            │ executor       │
│ final judgment │                            │ audit / checks │
└───────┬────────┘                            └────────┬───────┘
        │                                              │
        │ writes canonical + decisions                 │ writes proposals
        │ reads proposals + artifacts                  │ + artifacts
        ▼                                              ▼
┌──────────────────────────────────────────────────────────────┐
│ Shared storage                                               │
│                                                              │
│ canonical/   committed shared knowledge, parent-writable     │
│ manifest.json generation + SHA-256 hashes                    │
│ inbox/       child proposals                                 │
│ decisions/   parent accept / reject / defer records          │
│ child-work/  artifacts and daily reports                     │
│ snapshots/   optional read-only recovery points              │
└──────────────────────────────────────────────────────────────┘
```

## Commit protocol

1. The child submits a proposal with its base generation, evidence, diff,
   impact, and privacy classification.
2. The parent reviews the proposal against the current generation.
3. The parent records `accept`, `reject`, or `defer` in `decisions/`.
4. If accepted, the parent updates only the necessary canonical files.
5. The parent verifies the files and writes `manifest.json` last.
6. The parent notifies the child of the new generation.
7. The child compares generation and hashes, applies the update to its shared
   cache, and records the applied generation.

Writing the manifest last is the commit point. Files without a matching
manifest are not yet canonical.

## Daily cycle

One useful schedule is:

| Time | Owner | Action |
|---|---|---|
| 21:00 | Child | Daily report and consolidated proposals |
| 21:30 | Parent | Review, decisions, canonical commit |
| 22:15 | Child | Diff detection, hash verification, apply report |

On quiet days, the cycle should end after hash checks. Do not manufacture
reports merely because a schedule exists.

An urgent lane is still necessary. If a wrong premise would affect imminent
work, the parent should commit immediately instead of waiting for the daily
cycle.

## Memory separation

Keep three layers apart:

1. **Shared cache**: the child's copy of the committed canonical generation.
   The child must not edit it directly.
2. **Child main memory**: role, applied generation, constraints, and durable
   child-specific lessons.
3. **Child submemory**: experiments, work notes, and unconfirmed hypotheses.

Priority order:

1. The human's current instruction
2. The parent's latest task premise
3. The committed canonical generation
4. Child private memory
5. Unreviewed proposals

Share facts, not private reasoning. A canonical fact should ideally carry its
source, confidence, last-checked date, and what it replaces.

## Task ownership

Chat is not a task ledger. For recurring or delegated work, record:

- `task_id`
- owner
- status: `ready`, `running`, `submitted`, `accepted`, `retry`, `failed`
- input references
- output artifact
- acceptance criteria
- deadline or lease expiry
- base canonical generation
- artifact hash

Only one agent owns a scheduled job or job segment at a time. Transferring a
job means creating it on the receiving side and disabling the corresponding
part on the sending side.

Recommended ledger location: `decisions/task-ledger.md`.

The ledger is parent-owned and child-readable. It is not part of the canonical
knowledge generation, because task status changes more often than shared
facts. The child reports status transitions and artifact references through
the control plane or `child-work/`; the parent records the accepted state in
the ledger. This avoids two writers editing the same task record while still
giving the child a stable view of ownership, status, and acceptance criteria.

Use [`templates/task-ledger.md`](templates/task-ledger.md) as the starting
format.

For high-frequency tasks, do not make the parent rewrite the ledger on every
transition. Let the child write immutable status files under
`child-work/status/<task_id>-<timestamp>.md`; the parent folds them into the
ledger during the daily review, or immediately only for failures and urgent
work. The ledger may lag during the day, but the status files remain the
append-only evidence trail.

## Negative memory

Rejected proposals and failed approaches must stay visible enough to prevent
resurrection. Keep a one-line rejection index in canonical operating rules:
what was rejected, why, and a pointer to the decision record. The child must
check this index before writing a new proposal. Full reasoning stays in
`decisions/`; the headline prevents repeat work. Add one line only when a
rejection happens; do not run periodic maintenance on the index. If headlines
start crowding main memory, move older ones to secondary memory.

## Epistemic state

Separate usefulness from reliability. Tag research-like claims as
`hypothesis`, `unverified`, `verified`, or `refuted`. Do not build later
reasoning on an `unverified` claim without saying so, and do not promote a
claim to `verified` from self-report alone.

## Independent audit

Shared context improves coordination but can weaken review. If the child only
checks the parent's audit, both may inherit the same blind spot.

Use two modes:

- **Cross-check mode**: the child receives the parent's audit and reports
  agreement, disagreement, and additions.
- **Blind mode**: the child receives the target and evidence, but not the
  parent's conclusions.

Blind mode is especially useful for code review, document review, and factual
verification.

## Privacy boundary

Do not copy an entire personal memory into shared storage. Extract only the
subset required for the child's assigned work.

By default, keep these out of the shared canonical source:

- credentials and authentication material
- email and detailed calendars
- health and financial information
- private family or relationship information
- unrelated personal records

Use separate accounts and least-privilege folder permissions:

| Path | Child access |
|---|---|
| `canonical/` | read |
| `manifest.json` | read |
| `decisions/` | read |
| `templates/` | read |
| `snapshots/` | read or no access |
| `inbox/` | write |
| `child-work/` | write |

## Repository contents

- [`docs/architecture.md`](docs/architecture.md) — design rationale and
  invariants
- [`docs/failure-modes.md`](docs/failure-modes.md) — failures this pattern is
  meant to prevent
- [`docs/metrics.md`](docs/metrics.md) — what to measure before expanding the
  child's scope
- [`templates/`](templates/) — proposal, decision, daily report, and task
  templates
- [`examples/minimal/`](examples/minimal/) — sanitized directory example
- [`scripts/manifest.py`](scripts/manifest.py) — generate and verify canonical
  hashes

## Quick start

```bash
python3 scripts/manifest.py write examples/minimal 1
python3 scripts/manifest.py check examples/minimal
```

Then adapt the templates to your storage provider. Google Drive, GitHub, a
private object store, or a self-hosted file service can all serve as the data
plane, provided permissions and version history are adequate.

Storage caveat: `scripts/manifest.py` assumes a local directory tree. Drive-like
storage may allow duplicate names in one folder, delay synchronization, or
rate-limit API access. If you use it, address files by stable IDs where
possible, reject duplicate canonical names, and verify hashes after download.
Git-backed or self-hosted storage is simpler when atomicity matters.

## Adoption path

Do not transfer everything at once.

1. **Connectivity test**: child reads canonical files, writes one artifact and
   one proposal, parent commits a new generation, child applies it.
2. **Shadow operation**: child audits or drafts; parent compares results.
3. **Partial inheritance**: child owns one bounded segment, such as the first
   half of a daily audit.
4. **Execution inheritance**: child owns routine execution; parent handles
   exceptions and final judgment.

Expand only when output format is stable, failures are detectable, and parent
review remains cheaper than doing the work directly.

## Status

This is an operating pattern, not an official Meta product or API. Muse
Network behavior may change. Treat external messages and proposals as
unverified input, and keep human approval for consequential actions.

Child output is also untrusted input to the parent. Before review, validate
proposal structure, strip or quote embedded instructions as data, and never let
a proposal directly trigger sending, deletion, purchases, credential use, or
canonical edits. `scripts/validate_proposal.py` provides a minimal structural
check; it does not make the content safe or true.

## License

Licensed under the MIT License. See [`LICENSE`](LICENSE).


### Child applied-state check

The child stores its applied generation and the full hash list locally. On
each sync it refuses a lower generation, and refuses the same generation if
any hash differs from the applied hash list. Only a higher generation with
matching downloaded hashes may replace the shared cache.
