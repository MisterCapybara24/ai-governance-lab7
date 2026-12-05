"""An allowlisted schema: never accept prompts, responses or identities."""
import json
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path

class Event(str, Enum):
    REQUEST_RECEIVED = 'REQUEST_RECEIVED'
    PII_MASKED = 'PII_MASKED'
    HUMAN_REVIEW_REQUESTED = 'HUMAN_REVIEW_REQUESTED'
    AI_RESPONSE_GENERATED = 'AI_RESPONSE_GENERATED'
    GOVERNANCE_CONTROL_TRIGGERED = 'GOVERNANCE_CONTROL_TRIGGERED'
    MODEL_ERROR = 'MODEL_ERROR'

class AuditLogger:
    def __init__(self, path='logs/audit.jsonl'):
        self.path = Path(path)

    def record(self, event: Event) -> None:
        if not isinstance(event, Event):
            raise ValueError('Only enumerated events are accepted')
        record = {'timestamp': datetime.now(timezone.utc).isoformat(), 'event': event.value}
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open('a', encoding='utf-8') as stream:
            stream.write(json.dumps(record) + '\n')
