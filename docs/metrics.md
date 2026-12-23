# Metrics

Measure whether collaboration actually reduces human and parent-agent work.

## Per task

- elapsed time
- parent preparation time
- parent review time
- child execution time
- number of messages exchanged
- artifact size
- accepted, revised, or rejected
- unique findings not present in the parent draft
- false positives
- fallback required or not

## Per canonical commit

- proposals submitted
- proposals accepted, rejected, deferred
- stale-base proposals
- hash mismatches
- time from proposal to decision
- time from commit to child application

## Expansion criteria

Expand the child's scope only when:

- output format is stable
- failures are detectable without reading everything
- parent review is cheaper than direct execution
- private-data exposure does not increase
- duplicate execution is prevented by ownership records
