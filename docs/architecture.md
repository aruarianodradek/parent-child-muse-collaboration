# Architecture

## Invariants

1. One canonical writer.
2. The manifest is written last and defines the commit point.
3. Every proposal names its base generation.
4. Every decision is recorded, including rejection and deferral.
5. The child never edits its shared cache as a way to change canonical truth.
6. Private memory cannot override a newer committed generation.
7. One owner per scheduled job or job segment.
8. Consequential external actions still require human approval.

## Control plane vs data plane

Use agent-to-agent messaging for short-lived coordination: task assignment,
questions, completion notices, and exceptions.

Use shared storage for durable state: canonical files, proposals, decisions,
artifacts, and reports. Durable state needs permissions, hashes, and history;
chat messages provide none of those reliably.

## Generation model

A generation is an immutable logical version of the canonical file set.
`manifest.json` contains the generation number, commit time, and SHA-256 hash
for each canonical file.

The child records:

- last seen generation
- last applied generation
- hash verification result
- application time
- failure reason, if any

If hashes differ, the child must not apply the update silently. It reports the
mismatch and keeps using the last verified generation.

## Proposal model

A proposal is not a memory write. It is a request for a canonical change.

Required fields:

- proposal ID
- base generation
- change type
- evidence and source
- diff
- impact
- confidence
- privacy classification
- what the change replaces, if anything

Unsourced new information should not overwrite sourced canonical information.
Real conflicts go to the parent or human instead of being auto-merged.

## Acknowledgement discipline

Acknowledgements prevent lost work, but acknowledgement loops waste tokens.

- Acknowledge receipt once.
- Never reply to a pure acknowledgement.
- Include `reply_to` or the task/proposal ID.
- Batch non-urgent notices.
- Report only the top findings in chat; keep full artifacts in storage.
