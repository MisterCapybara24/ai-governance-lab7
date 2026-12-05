import json
from datetime import datetime
import pytest
from app.audit_logger import AuditLogger, Event

def test_all_required_events_and_utc(tmp_path):
    path = tmp_path / 'audit.jsonl'
    logger = AuditLogger(path)
    for event in Event:
        logger.record(event)
    records = [json.loads(line) for line in path.read_text().splitlines()]
    assert [r['event'] for r in records] == [e.value for e in Event]
    assert all(set(r) == {'timestamp', 'event'} for r in records)
    assert all(datetime.fromisoformat(r['timestamp']).utcoffset().total_seconds() == 0 for r in records)

def test_no_free_form_payload(tmp_path):
    logger = AuditLogger(tmp_path / 'audit.jsonl')
    with pytest.raises(ValueError):
        logger.record('person@example.com secret-token')
    with pytest.raises(TypeError):
        logger.record(Event.REQUEST_RECEIVED, prompt='secret')
    assert not logger.path.exists()

def test_append_not_overwrite(tmp_path):
    logger = AuditLogger(tmp_path / 'audit.jsonl')
    logger.record(Event.REQUEST_RECEIVED)
    logger.record(Event.HUMAN_REVIEW_REQUESTED)
    assert len(logger.path.read_text().splitlines()) == 2
