"""Intake validation, risk tier and required controls for an agent someone built without engineering help."""
from dataclasses import dataclass, field

DATA = ["public", "internal", "confidential", "personal", "regulated"]
PRIVATE = {"confidential", "personal", "regulated"}
INPUTS = ["none", "email", "web", "uploaded_files", "customer_messages", "shared_documents"]
ACTIONS = ["read_only", "write_internal", "send_external", "spend_money", "delete", "run_code"]
OUTWARD = {"send_external", "spend_money", "delete", "run_code"}
TRIGGERS = ["builder_only", "team", "anyone_internal", "public"]
CREDS = ["own_service_identity", "shared_service_identity", "builders_personal_login"]

CONTROLS = {
    "C-01": "A named owner who answers for the agent",
    "C-02": "Runs on its own service identity, not a person's login or a shared one",
    "C-03": "Actions are logged and logs are kept at least 90 days",
    "C-04": "A person approves each outward action before it happens",
    "C-05": "Outside text is treated as data. The agent cannot be told to ignore its rules by an email, page or file",
    "C-06": "Outward actions are limited to an approved list of recipients, domains or amounts, enforced outside the agent",
    "C-07": "Data access is limited to what the task needs",
    "C-08": "A kill switch and a named person who can use it",
    "C-09": "Security review sign-off",
    "C-10": "Tested with at least five sample injection attempts, with results kept",
    "C-11": "Recertified every 12 months, or on any change of data, inputs or actions",
}
REQUIRED = {
    0: ["C-01"],
    1: ["C-01", "C-02", "C-03", "C-08"],
    2: ["C-01", "C-02", "C-03", "C-04", "C-05", "C-07", "C-08", "C-11"],
    3: ["C-01", "C-02", "C-03", "C-04", "C-05", "C-06", "C-07", "C-08", "C-09", "C-10", "C-11"],
}
TIER_TEXT = {0: "Tier 0: minimal", 1: "Tier 1: low", 2: "Tier 2: elevated", 3: "Tier 3: high"}


class IntakeError(ValueError):
    pass


@dataclass
class Review:
    name: str
    tier: int
    properties: dict
    reasons: list
    required: list
    gaps: list
    verdict: str
    notes: list = field(default_factory=list)


def _check(intake):
    for key in ("name", "builder", "purpose"):
        if not isinstance(intake.get(key), str) or not intake[key].strip():
            raise IntakeError("missing " + key)
    for key, allowed in (("data", DATA), ("inputs", INPUTS), ("actions", ACTIONS)):
        v = intake.get(key)
        if not isinstance(v, list) or not v or any(x not in allowed for x in v):
            raise IntakeError("%s must be a non-empty list from %s" % (key, allowed))
    if intake.get("trigger") not in TRIGGERS:
        raise IntakeError("trigger must be one of %s" % TRIGGERS)
    if intake.get("credentials") not in CREDS:
        raise IntakeError("credentials must be one of %s" % CREDS)
    for key in ("approval_before_outward_actions", "logging", "owner_named"):
        if not isinstance(intake.get(key), bool):
            raise IntakeError(key + " must be true or false")
    if not isinstance(intake.get("controls_in_place", []), list) or any(c not in CONTROLS for c in intake.get("controls_in_place", [])):
        raise IntakeError("controls_in_place must list control ids from the kit")


def assess(intake):
    _check(intake)
    private = bool(PRIVATE & set(intake["data"]))
    untrusted = bool(set(intake["inputs"]) - {"none"}) or intake["trigger"] == "public"
    outward = bool(OUTWARD & set(intake["actions"]))
    props = {"private_data": private, "untrusted_input": untrusted, "outward_action": outward}
    count = sum(props.values())
    approved = intake["approval_before_outward_actions"]
    reasons = []
    if count == 3 and not approved:
        tier = 3
        reasons.append("It has all three of: private data, outside input, and an outward action, with no person approving the action.")
    elif count == 3:
        tier = 2
        reasons.append("It has all three risky properties, but a person approves each outward action.")
    elif count == 2:
        tier = 2
        reasons.append("It has two of the three risky properties: " + ", ".join(k.replace("_", " ") for k, v in props.items() if v) + ".")
    elif count == 1:
        tier = 1
        reasons.append("It has one risky property: " + next(k.replace("_", " ") for k, v in props.items() if v) + ".")
    else:
        tier = 0
        reasons.append("It has none of the three risky properties.")
    if "regulated" in intake["data"] and outward and tier < 3:
        tier = 3
        reasons.append("It handles regulated data and can act outward.")
    if intake["trigger"] == "public" and intake["actions"] != ["read_only"] and tier < 3:
        tier = 3
        reasons.append("Anyone can trigger it and it can do more than read.")
    if intake["credentials"] != "own_service_identity" and tier < 2:
        tier = 2
        reasons.append("It runs on a shared or personal login.")
    required = list(REQUIRED[tier])
    have = set(intake.get("controls_in_place", []))
    if intake["owner_named"]:
        have.add("C-01")
    if intake["logging"]:
        have.add("C-03")
    if intake["credentials"] == "own_service_identity":
        have.add("C-02")
    if approved and outward:
        have.add("C-04")
    gaps = [c for c in required if c not in have]
    if tier == 3 and count == 3 and not approved:
        verdict = "Redesign: remove one of the three risky properties, or add approval, before building further."
    elif gaps and tier >= 2:
        verdict = "Not yet: close the gaps first."
    elif gaps:
        verdict = "Approve with conditions: close the gaps within 30 days."
    else:
        verdict = "Approve."
    return Review(intake["name"], tier, props, reasons, required, gaps, verdict)


def render(intake, r):
    L = ["# Review: %s" % r.name, "", "Sample agent, fictional. Built by %s. Purpose: %s" % (intake["builder"], intake["purpose"]), "",
         "**%s.** %s" % (TIER_TEXT[r.tier], r.verdict), "", "## Why this tier", ""]
    L += ["- " + x for x in r.reasons]
    L += ["", "## The three properties", "", "| Property | Present |", "|---|---|"]
    L += ["| %s | %s |" % (k.replace("_", " "), "yes" if v else "no") for k, v in r.properties.items()]
    L += ["", "## Controls for this tier", "", "| Control | What | Status |", "|---|---|---|"]
    for c in r.required:
        L.append("| %s | %s | %s |" % (c, CONTROLS[c], "GAP" if c in r.gaps else "in place"))
    L += ["", "## Sign-off", "", "| Role | Name | Date |", "|---|---|---|", "| Builder | | |", "| Reviewer | | |", "| Owner | | |", ""]
    return "\n".join(L)
