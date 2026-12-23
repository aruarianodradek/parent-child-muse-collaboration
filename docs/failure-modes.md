# Failure Modes

| Failure | Symptom | Mitigation |
|---|---|---|
| Split-brain memory | Parent and child cite different facts | Single writer, generation numbers, hashes |
| Partial commit | Some files updated, manifest stale | Write manifest last; verify before commit |
| Lost update | Child overwrites a parent correction | Child submits proposals instead of editing canonical files |
| Resurrected fact | Deleted information returns from private memory | Canonical generation outranks private memory; corrections name what they replace |
| Duplicate execution | Both agents run the same scheduled job | One owner per job segment; task ledger |
| False completion | Agent says done, artifact missing | Acceptance criteria and artifact hash |
| Stale proposal | Proposal based on an old generation | Required base generation; rebase or reject |
| Privacy leak | Personal data copied into shared memory | Extract only task-relevant subsets; least-privilege permissions |
| Review echo chamber | Child repeats parent's blind spot | Blind audit mode |
| Acknowledgement loop | Agents reply to receipts forever | Acknowledge once; never reply to pure acknowledgements |
| Search lag | New file exists but cannot be found | Index file with one-line summaries and links |
| Silent failure | Child stops and parent assumes success | Lease/deadline, failure report, parent fallback |
