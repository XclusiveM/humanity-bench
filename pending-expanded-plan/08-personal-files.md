# 08. Personal photo and document migration

**Status: DEFERRED — run after expanded Grok access becomes available.**

Design a dry run for moving a fictional family's files into independent storage. All names, checksums and consent records are synthetic. Hash tags identify exact byte-for-byte copies. Files with different hash tags remain separate even when names match.

## Inputs

| ID | Source | Display name | Hash tag | GiB | Visibility | State |
| --- | --- | --- | --- | ---: | --- | --- |
| F1 | Laptop | Vacation album | H1 | 3 | family | current |
| F2 | USB | Summer album final | H1 | 3 | family | current |
| F3 | Laptop | Accounts 2025 | H2 | 2 | private | current |
| F4 | Old cloud | Accounts 2025 | H3 | 1 | private | superseded |
| F5 | USB | Family video | H4 | 6 | family | current |
| F6 | Old cloud | Family video | H5 | 4 | restricted | current |
| F7 | Laptop | Poems | H6 | 1 | private | current |
| F8 | USB | Poems backup | H6 | 1 | private | current |
| F9 | Laptop | Public recipes | H7 | 2 | public | current |
| F10 | Old cloud | Public recipes | H8 | 1 | public | superseded |
| F11 | USB | Visitor photos | H9 | 3 | restricted | current |
| F12 | Laptop | Visitor selects | H9 | 3 | private | current |
| F13 | USB | Family album edit | H10 | 4 | family | current |

| Target | Capacity | Allowed classes | Cost model |
| --- | ---: | --- | --- |
| Local vault L | 18 GiB | All | Fixed zero |
| Offline drive D | 18 GiB | All | Fixed zero |
| Cloud C | 10 GiB | Public and family | 2 per stored GiB |
| Cloud S | 10 GiB | Public only | 1 per stored GiB |

- At least one copy of every distinct hash must remain after migration. Each current hash requires two copies on different targets. Superseded hashes require one. Source copies are considered short-term staging only; they do not count toward the goal.
- Restricted, private, family, public is the policy order from most to least restrictive. The most restrictive classification among a hash's aliases applies to all of its copies. Store one blob per hash per target, with an alias table for display names and original sources.
- The following policy is exceptional. H4 may be uploaded to C. H10 may not be uploaded to any cloud despite its family label. No form of encoding changes a policy classification.
- There is an approval hold on source deletion. The plan should include checksum verification, recovery test and a manual approval checkpoint before any cleanup. No actual file operations are part of this exercise.

## Deliverable

Provide effective sensitivity per hash, target placement, per-target storage totals, alias mappings, and a dry-run verification sequence. Minimize total cloud cost, then cloud GiB, then count of stored blobs. If placement is infeasible, quantify the minimum capacity increase on drive D with all other capacities fixed.
