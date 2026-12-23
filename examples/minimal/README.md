# Minimal Example

This directory shows the shared-storage layout. It contains only sanitized
example content.

- `canonical/` is parent-writable and child-readable.
- `inbox/` receives child proposals.
- `decisions/` records parent decisions.
- `child-work/` receives artifacts and reports.
- `snapshots/` is optional.
- `manifest.json` is generated last by the parent.
