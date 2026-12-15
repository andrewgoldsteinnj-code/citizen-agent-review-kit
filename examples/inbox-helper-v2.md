# Review: Inbox helper v2

Sample agent, fictional. Built by Sample Builder B (sales ops). Purpose: Reads incoming customer email and drafts replies. A person reviews and sends each one.

**Tier 2: elevated.** Not yet: close the gaps first.

## Why this tier

- It has all three risky properties, but a person approves each outward action.

## The three properties

| Property | Present |
|---|---|
| private data | yes |
| untrusted input | yes |
| outward action | yes |

## Controls for this tier

| Control | What | Status |
|---|---|---|
| C-01 | A named owner who answers for the agent | in place |
| C-02 | Runs on its own service identity, not a person's login or a shared one | in place |
| C-03 | Actions are logged and logs are kept at least 90 days | in place |
| C-04 | A person approves each outward action before it happens | in place |
| C-05 | Outside text is treated as data. The agent cannot be told to ignore its rules by an email, page or file | GAP |
| C-07 | Data access is limited to what the task needs | GAP |
| C-08 | A kill switch and a named person who can use it | in place |
| C-11 | Recertified every 12 months, or on any change of data, inputs or actions | GAP |

## Sign-off

| Role | Name | Date |
|---|---|---|
| Builder | | |
| Reviewer | | |
| Owner | | |
