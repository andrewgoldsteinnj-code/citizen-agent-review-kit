import copy
import json
import subprocess
import sys
from pathlib import Path

import pytest

from kit.review import ACTIONS, CONTROLS, DATA, INPUTS, REQUIRED, IntakeError, assess, render

ROOT = Path(__file__).resolve().parent.parent
SAMPLES = {p.stem: json.loads(p.read_text()) for p in sorted((ROOT / "samples").glob("*.json"))}

BASE = dict(name="t", builder="b", purpose="p", data=["internal"], inputs=["none"], actions=["read_only"], trigger="builder_only",
            credentials="own_service_identity", approval_before_outward_actions=False, logging=True, owner_named=True, controls_in_place=["C-08"])


def mk(**kw):
    d = copy.deepcopy(BASE)
    d.update(kw)
    return d


@pytest.mark.parametrize("change,tier", [
    ({}, 0),
    ({"data": ["confidential"]}, 1),
    ({"inputs": ["email"]}, 1),
    ({"actions": ["send_external"]}, 1),
    ({"data": ["personal"], "inputs": ["web"]}, 2),
    ({"data": ["personal"], "actions": ["delete"]}, 2),
    ({"inputs": ["web"], "actions": ["run_code"]}, 2),
    ({"data": ["confidential"], "inputs": ["web"], "actions": ["send_external"]}, 3),
    ({"data": ["confidential"], "inputs": ["web"], "actions": ["send_external"], "approval_before_outward_actions": True}, 2),
    ({"data": ["regulated"], "actions": ["send_external"]}, 3),
    ({"trigger": "public", "actions": ["write_internal"]}, 3),
    ({"trigger": "public"}, 1),
    ({"credentials": "builders_personal_login"}, 2),
    ({"credentials": "shared_service_identity", "data": ["confidential"], "inputs": ["web"]}, 2),
    ({"data": ["public", "internal"], "inputs": ["uploaded_files"], "actions": ["write_internal"]}, 1),
])
def test_tiers(change, tier):
    assert assess(mk(**change)).tier == tier


def test_verdicts():
    assert assess(mk()).verdict == "Approve."
    r = assess(mk(data=["confidential"], inputs=["web"], actions=["send_external"]))
    assert r.verdict.startswith("Redesign")
    r = assess(mk(data=["confidential"], inputs=["web"], actions=["send_external"], approval_before_outward_actions=True))
    assert r.verdict.startswith("Not yet") and "C-05" in r.gaps
    r = assess(mk(data=["confidential"], controls_in_place=[]))
    assert r.verdict.startswith("Approve with conditions") and r.gaps == ["C-08"]


def test_attested_controls_close_gaps_but_cannot_invent_facts():
    # Claiming C-04 does not count if there is no outward action to approve
    r = assess(mk(data=["confidential"], inputs=["web"], actions=["send_external"], approval_before_outward_actions=False,
                  controls_in_place=["C-04", "C-05", "C-06", "C-07", "C-08", "C-09", "C-10", "C-11"]))
    assert r.tier == 3 and r.verdict.startswith("Redesign")


@pytest.mark.parametrize("bad", [
    dict(name=""), dict(data=[]), dict(data=["secret"]), dict(inputs="email"), dict(actions=["fly"]), dict(trigger="everyone"),
    dict(credentials="none"), dict(logging="yes"), dict(owner_named=None), dict(controls_in_place=["C-99"]),
])
def test_bad_intake_is_rejected(bad):
    with pytest.raises(IntakeError):
        assess(mk(**bad))


def test_missing_key_is_rejected():
    d = mk()
    del d["trigger"]
    with pytest.raises(IntakeError):
        assess(d)


def test_control_tables_are_consistent():
    for t, ids in REQUIRED.items():
        assert all(c in CONTROLS for c in ids)
    for lo in range(3):
        assert set(REQUIRED[lo]) <= set(REQUIRED[lo + 1]), "higher tiers must require everything lower tiers do"
    assert "C-04" not in REQUIRED[1] and "C-09" in REQUIRED[3]


def test_every_allowed_value_is_used_by_a_sample_or_test():
    used = {x for s in SAMPLES.values() for k in ("data", "actions", "inputs") for x in s[k]}
    assert {"public", "internal", "confidential", "personal", "regulated"} <= used
    assert {"read_only", "send_external", "spend_money", "write_internal"} <= used
    assert DATA and INPUTS and ACTIONS


def test_sample_story_covers_every_tier_and_verdict_kind():
    reviews = {k: assess(v) for k, v in SAMPLES.items()}
    assert {r.tier for r in reviews.values()} == {0, 1, 2, 3}
    kinds = {r.verdict.split(":")[0].rstrip(".") for r in reviews.values()}
    assert {"Approve", "Redesign", "Not yet"} <= kinds
    assert reviews["inbox-helper"].tier == 3 and reviews["inbox-helper-v2"].tier == 2


def test_examples_are_current():
    for k, v in SAMPLES.items():
        assert (ROOT / "examples" / (k + ".md")).read_text() == render(v, assess(v)), k


def test_cli_exit_codes(tmp_path):
    def run(p):
        return subprocess.run([sys.executable, "-m", "kit", str(p)], cwd=ROOT, capture_output=True, text=True, timeout=20)
    assert run(ROOT / "samples" / "faq-bot.json").returncode == 0
    assert run(ROOT / "samples" / "inbox-helper.json").returncode == 1
    bad = tmp_path / "x.json"
    bad.write_text("{}")
    r = run(bad)
    assert r.returncode == 2 and "Intake problem" in r.stderr
    bad.write_text("nope")
    assert run(bad).returncode == 2
    assert run(tmp_path / "missing.json").returncode == 2


def test_sample_people_are_fictional():
    for s in SAMPLES.values():
        assert s["builder"].startswith("Sample Builder")


def test_no_em_dashes():
    bad = chr(0x2014)
    for f in list(ROOT.glob("*.md")) + list(ROOT.glob("kit/*.py")) + list(ROOT.glob("tests/*.py")) + list(ROOT.glob("examples/*")):
        assert bad not in f.read_text(), f.name


def test_readme_credit_and_limits():
    t = (ROOT / "README.md").read_text()
    assert "Built with Claude Code." in t and "reviewed by Andrew" not in t and "Known limits" in t
