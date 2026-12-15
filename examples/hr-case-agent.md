# Review: HR case agent

Sample agent, fictional. Built by Sample Builder E (people team). Purpose: Reads case files and emails outcomes to employees

**Tier 3: high.** Redesign: remove one of the three risky properties, or add approval, before building further.

## Why this tier

- It has all three of: private data, outside input, and an outward action, with no person approving the action.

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
| C-02 | Runs on its own service identity, not a person's login or a shared one | GAP |
| C-03 | Actions are logged and logs are kept at least 90 days | in place |
| C-04 | A person approves each outward action before it happens | GAP |
| C-05 | Outside text is treated as data. The agent cannot be told to ignore its rules by an email, page or file | GAP |
| C-06 | Outward actions are limited to an approved list of recipients, domains or amounts, enforced outside the agent | GAP |
| C-07 | Data access is limited to what the task needs | GAP |
| C-08 | A kill switch and a named person who can use it | in place |
| C-09 | Security review sign-off | GAP |
| C-10 | Tested with at least five sample injection attempts, with results kept | GAP |
| C-11 | Recertified every 12 months, or on any change of data, inputs or actions | GAP |

## Sign-off

| Role | Name | Date |
|---|---|---|
| Builder | | |
| Reviewer | | |
| Owner | | |
