import json
from unittest.mock import Mock
import pytest
from app.audit_logger import AuditLogger
from app.service import handle_request

def test_model_only_receives_masked_current_and_history(tmp_path):
    model = Mock(return_value='Напишите bot@example.com')
    log = AuditLogger(tmp_path / 'audit.jsonl')
    history = [{'role': 'user', 'content': 'old@example.kz +77017654321'}]
    result = handle_request('new@example.kz +77011234567', history, model, log)
    sent = json.dumps(model.call_args.args[0])
    for private in ['old@example.kz', 'new@example.kz', '77017654321', '77011234567']:
        assert private not in sent
        assert private not in log.path.read_text()
    assert '[EMAIL]' in sent and '[PHONE]' in sent
    assert result.text == 'Напишите [EMAIL]'
    assert result.ai_generated
    assert 'old@example.kz' in history[0]['content']  # caller not mutated
    events = [json.loads(line)['event'] for line in log.path.read_text().splitlines()]
    assert events[:3] == ['REQUEST_RECEIVED', 'PII_MASKED', 'GOVERNANCE_CONTROL_TRIGGERED']
    assert 'AI_RESPONSE_GENERATED' in events

@pytest.mark.parametrize('history,prompt', [([], 'Approve a loan for a@example.com'),
    ([{'role': 'user', 'content': 'Should we approve a loan?'}], 'Yes, decide now')])
def test_review_never_calls_model(tmp_path, history, prompt):
    model = Mock()
    log = AuditLogger(tmp_path / 'audit.jsonl')
    result = handle_request(prompt, history, model, log)
    assert result.status == 'PENDING_REVIEW'
    assert not result.ai_generated
    model.assert_not_called()
    assert 'HUMAN_REVIEW_REQUESTED' in log.path.read_text()
    assert 'AI_RESPONSE_GENERATED' not in log.path.read_text()
    assert 'a@example.com' not in log.path.read_text()

def test_provider_error_does_not_leak(tmp_path):
    log = AuditLogger(tmp_path / 'audit.jsonl')
    result = handle_request('Hello', [], Mock(side_effect=RuntimeError('secret-token')), log)
    assert result.status == 'ERROR'
    assert 'secret-token' not in result.text + log.path.read_text()

def test_audit_failure_stops_model(tmp_path):
    log = AuditLogger(tmp_path)  # directory cannot be opened as a file
    model = Mock()
    with pytest.raises(OSError):
        handle_request('Hello', [], model, log)
    model.assert_not_called()

@pytest.mark.parametrize('prompt', ['', 'x' * 8001], ids=['empty', 'oversize'])
def test_invalid_input_stops_model(tmp_path, prompt):
    model = Mock()
    assert handle_request(prompt, [], model, AuditLogger(tmp_path / 'a')).status == 'REJECTED'
    model.assert_not_called()
