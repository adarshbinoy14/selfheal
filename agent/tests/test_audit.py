import json
from datetime import UTC, datetime

from selfheal_agent.audit import audit_record, write_record
from selfheal_agent.decide import RESTART_POD, Decision, Outcome
from selfheal_agent.diagnosis import Diagnosis
from selfheal_agent.evidence import Evidence
from selfheal_agent.executor import ActionResult
from selfheal_agent.logic import Incident

NOW = datetime(2026, 12, 30, 16, 0, tzinfo=UTC)


def make_record(seconds=12.5):
    return audit_record(
        NOW,
        Incident("selfheal", "app-1", "not ready", NOW, {}),
        Evidence(
            "app-1", "Running", {}, 0, None, ["SECRET_EVENT"], ["SECRET_LOG"], 1.0, 0.0
        ),
        Diagnosis("broken", "high", RESTART_POD, "not ready"),
        Decision(Outcome.ALLOW, "low risk"),
        False,
        False,
        ActionResult(RESTART_POD, "done", "deleted pod app-1"),
        seconds,
        "fake-model",
    )


def test_record_is_json_without_raw_text():
    record = make_record()
    text = json.dumps(record)
    assert "SECRET" not in text
    assert record["evidence"]["warning_event_count"] == 1
    assert record["decision"]["outcome"] == Outcome.ALLOW.value
    assert record["recovery"] == {"recovered": True, "seconds": 12.5}
    assert make_record(None)["recovery"]["recovered"] is False


def test_writer_appends_one_line_per_record(tmp_path):
    path = tmp_path / "audit" / "audit.jsonl"
    write_record(make_record(), path)
    write_record(make_record(None), path)
    lines = path.read_text().splitlines()
    assert len(lines) == 2
    assert json.loads(lines[0])["model"] == "fake-model"
