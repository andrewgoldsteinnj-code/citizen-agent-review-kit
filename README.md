# Citizen agent review kit

A short way to review an AI agent that someone built without engineering help, such as on a low-code platform. The builder fills in a one-page intake as a JSON file. The kit sorts the agent into a risk tier, lists the controls that tier needs, shows which are missing, and prints a review page with a sign-off block.

```
python -m kit samples/inbox-helper.json     # prints the review, exit 0 if approved, 1 if not, 2 if the intake is wrong
```
Reviews for five fictional agents and one fix are in [examples/](examples/).

## How the tier works
Three properties make an agent risky together, a common way to reason about prompt-injection risk (this is a rule of thumb, not a standard):
1. It can reach private data (confidential, personal or regulated).
2. It reads text from outside (email, web pages, uploaded files, customer messages, or anyone can trigger it).
3. It can act outward (send, spend, delete or run code).

- None of the three: tier 0. One: tier 1. Two: tier 2.
- All three with no person approving each outward action: tier 3, and the verdict is **redesign**. Remove one property or add approval.
- All three with approval: tier 2.
- Extra bumps: regulated data plus an outward action is tier 3. A public trigger plus anything more than reading is tier 3. A shared or personal login is at least tier 2.

Each tier requires a set of controls (owner, own service identity, logging, approval, outside text treated as data, an approved recipient list, data limits, a kill switch, security sign-off, injection tests, yearly recertification). Higher tiers require everything the lower ones do. The builder lists the controls already in place. Some come from the intake answers: a named owner, logging, an own service identity, and approval before outward actions. The kit does not let a builder claim approval that the intake says is absent.

## The sample story
The inbox helper reads customer email and sends replies from the builder's own login: tier 3, redesign. In v2 a person reviews and sends each reply, it has its own identity and logging: tier 2, **not yet**, with gaps for outside-text handling, data limits and recertification. The other samples cover approve (tiers 0, 1 and 2) and redesign. The "approve with conditions" verdict is covered by a unit test, not a sample.

## Known limits
- **It reads what the builder says.** Nobody checks the intake against the real agent. A builder who understates the inputs or actions gets a wrong tier. Review should include looking at the agent.
- **Controls are attested, not tested.** "In place" means the builder said so, except for the four the intake answers imply.
- **The tiers are my judgment.** The thresholds and bumps are not from a standard or a regulator. NIST, ISO and the EU AI Act were not consulted for this and none is cited.
- **Coarse categories.** "Personal data" does not distinguish a name from health records. Regulated data is a single label.
- **Three properties is a simplification.** It does not model chains of agents, memory, or agents calling other agents.
- **Samples are fictional.** Builders, teams and agents are made up. No real review process was copied.

Built with Claude Code, reviewed by Andrew Goldstein.
